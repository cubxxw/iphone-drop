import importlib.util
from importlib.machinery import SourceFileLoader
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import uuid

loader = SourceFileLoader('drop', str(Path(__file__).resolve().parents[1] / 'bin/iphone-drop'))
drop = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
loader.exec_module(drop)


class Tests(unittest.TestCase):
    def setUp(self):
        ctx = tempfile.TemporaryDirectory()
        self.addCleanup(ctx.cleanup)
        self.base = Path(ctx.name)
        self.files = [self.base / '图 片.PNG', self.base / 'a.mp4']
        for i, path in enumerate(self.files):
            path.write_bytes(bytes(range(100+i)))

    def test_explicit_device(self):
        self.assertEqual(drop.choose([], 'phone'), 'phone')

    def test_no_guess(self):
        device = dict(identifier='test', hardwareProperties=dict(deviceType='iPhone'),
                      connectionProperties=dict(transportType='wired', pairingState='paired'))
        self.assertEqual(drop.choose([device], None), 'test')
        for choices in ([], [device,device]):
            with self.assertRaises(drop.DropError):
                drop.choose(choices,None)
        device['connectionProperties']['transportType'] = 'localNetwork'
        with self.assertRaises(drop.DropError):
            drop.choose([device],None)

    def test_stage_order_and_duplicates(self):
        folder = self.base/'out'
        drop.stage(self.files + self.files[:1], folder)
        for i, name in enumerate(('0001.png','0002.mp4','0003.png')):
            self.assertEqual(drop.digest(folder/name), drop.digest(self.files[i%2]))

    def test_bad_index(self):
        for i in ['0','-1','3','01','../','discard','']:
            with self.assertRaises(drop.DropError):
                drop.validate(self.files, i)

    def test_bad_file(self):
        for name in ['test.exe','empty.png']:
            p = self.base/name
            p.touch()
            if name.endswith('exe'):
                p.write_text('test')
            with self.assertRaises(drop.DropError):
                drop.validate([p],'all')

    def test_receipts(self):
        record = dict(batch='a', request='b')
        self.assertTrue(drop.matches(record,'a','b'))
        self.assertFalse(drop.matches(record,'a','c'))
        self.assertFalse(drop.matches(record,'d','b'))

    def test_cli_roundtrip(self):
        with patch.object(drop,'HOME',self.base), patch.dict(drop.os.environ,
                IPHONE_DROP_DEVICE='lab', IPHONE_DROP_BUNDLE='org.example.test'), \
                patch.object(drop.Phone,'copy') as copy, patch.object(drop.Phone,'present') as present:
            def run(*args):
                with patch.object(drop.sys, 'argv', ['iphone-drop',*map(str,args)]):
                    return drop.execute(drop.parse())
            present.return_value = dict(state='ready',total=2,bytes=[100,101],selected=['0001.png','0002.mp4'])
            run('send','--show','list',*self.files)
            batch = present.call_args.args[0]
            self.assertEqual(batch,str(uuid.UUID(batch)))
            present.return_value = dict(state='presented',total=2,selected=['0002.mp4'])
            run('show','2')
            self.assertEqual(present.call_args.args[:2],(batch,'2'))
            copy.assert_called_once()
            present.return_value = dict(state='discarded')
            run('discard',batch)
            with self.assertRaises(drop.DropError):
                run('show','2')

    def test_corrupt_readback_prevents_presentation(self):
        def transfer(direction, src, dst):
            if direction == 'from':
                dst.mkdir()
                (dst/'0001.png').write_bytes(b'changed')
        with patch.object(drop,'HOME',self.base), patch.dict(drop.os.environ,
                IPHONE_DROP_DEVICE='lab', IPHONE_DROP_BUNDLE='org.example.test'), \
                patch.object(drop.Phone,'copy',side_effect=transfer), \
                patch.object(drop.Phone,'present') as present, \
                patch.object(drop.sys,'argv',['iphone-drop','--json','send','--verify',str(self.files[0])]):
            with self.assertRaises(drop.DropError):
                drop.execute(drop.parse())
            present.assert_not_called()

    def test_plan_is_local_and_preserves_repeats(self):
        files = self.files + self.files[:1]
        with patch.object(drop, 'xcode', side_effect=AssertionError):
            result = drop.plan(files)
        self.assertEqual([f['index'] for f in result['files']], [1,2,3])
        self.assertEqual([f['name'] for f in result['files']], [p.name for p in files])
        self.assertNotIn(str(self.base), json.dumps(result))

    def test_diagnostics_redact_identifiers(self):
        device = dict(identifier='private-phone', hardwareProperties=dict(deviceType='iPhone'),
                      connectionProperties=dict(transportType='wired', pairingState='paired'),
                      deviceProperties=dict(developerModeStatus='enabled'))
        with patch.dict(drop.os.environ, {}, clear=True), patch.object(drop.shutil,'which',return_value=True), \
             patch.object(drop.subprocess,'run') as proc, patch.object(drop,'xcode') as xc:
            proc.return_value.returncode=0
            for n in [0,1,2]:
                xc.return_value = dict(devices=[device]*n)
                result = drop.doctor()
                self.assertEqual(result['ok'], n==1)
                self.assertNotIn('private-phone', json.dumps(result))


    def test_selection_order_and_invalid_inputs(self):
        self.assertEqual(drop.plan(self.files,'2,1')['order'], [2,1])
        for bad in ('2,1,2','2,','0,1','1,3',',2','1 2','١','01,2','1,,2'):
            with self.subTest(bad=bad), self.assertRaises(drop.DropError):
                drop.validate(self.files, bad)

    def test_interleaved_batches(self):
        with patch.object(drop, 'HOME', self.base), patch.dict(drop.os.environ,
                IPHONE_DROP_DEVICE='lab', IPHONE_DROP_BUNDLE='org.example.test'), \
                patch.object(drop.Phone, 'copy') as copy, patch.object(drop.Phone, 'present') as present:
            def run(*args):
                with patch.object(drop.sys, 'argv', ['iphone-drop','--json',*map(str,args)]):
                    return drop.execute(drop.parse())
            present.return_value = dict(state='presented',total=2,bytes=[101,100],selected=['0002.mp4','0001.png'])
            run('send','--show','2,1',*self.files)
            a = present.call_args.args[0]
            run('send','--show','2,1',*self.files)
            b = present.call_args.args[0]
            self.assertNotEqual(a, b)
            run('show','2,1','--batch',a)
            self.assertEqual(present.call_args.args[:2],(a,'2,1'))
            self.assertEqual(copy.call_count,2)
            with self.assertRaises(drop.DropError):
                run('show','1,2','--batch',a)
            present.return_value['bytes'] = [100,101]
            with self.assertRaises(drop.DropError):
                run('send','--show','2,1',*self.files)

    def test_exact_receipt_refuses_stale_and_does_not_launch(self):
        batch, rid = map(str,(uuid.uuid4(),uuid.uuid4()))
        receipt = dict(batch=batch, request=rid, state='presented')
        def read(direction,src,dest):
            self.assertEqual((direction,src),('from', f'Documents/{batch}/{rid}.json'))
            dest.write_text(json.dumps(receipt))
        with patch.object(drop, 'HOME', self.base), patch.dict(drop.os.environ,
                IPHONE_DROP_DEVICE='lab', IPHONE_DROP_BUNDLE='org.example.test'), \
                patch.object(drop.Phone, 'copy', side_effect=read), patch.object(drop.Phone, 'present') as launch, \
                patch.object(drop.sys,'argv',['iphone-drop','status','--batch',batch,'--request',rid]):
            self.assertEqual(drop.execute(drop.parse()),receipt)
            for field in ('request','batch'):
                with patch.dict(receipt,{field:str(uuid.uuid4())}), self.assertRaises(drop.DropError) as err:
                    drop.execute(drop.parse())
                self.assertEqual(err.exception.details,dict(state='uncertain',batch=batch,request=rid))
            launch.assert_not_called()

    def test_timeout_has_both_keys_no_retry(self):
        batch = str(uuid.uuid4())
        with patch.object(drop, 'HOME', self.base), patch.dict(drop.os.environ,
                IPHONE_DROP_DEVICE='lab', IPHONE_DROP_BUNDLE='org.example.test'), \
                patch.object(drop.Phone, 'present', side_effect=drop.DropError('丢失')) as launch, \
                patch.object(drop.sys,'argv',['iphone-drop','--json','show','2,1','--batch',batch]):
            with self.assertRaises(drop.DropError) as err:
                drop.execute(drop.parse())
            launch.assert_called_once()
            self.assertEqual(err.exception.details, dict(state='uncertain',batch=batch,request=launch.call_args.args[2]))

    def test_invalid_args_are_json_and_private(self):
        for args in (['plan','/private-example/no.png'],['show','1','--batch','private-example'],
                     ['status','--request',str(uuid.uuid4())]):
            p = subprocess.run([drop.__file__,'--json',*args], capture_output=True,text=True)
            self.assertNotEqual(p.returncode,0)
            self.assertEqual(json.loads(p.stdout)['state'],'error')
            self.assertNotIn('private-example',p.stdout+p.stderr)

    def test_placeholder_rejected_before_build(self):
        p = subprocess.run([str(Path(drop.__file__).resolve().parents[1]/'install.sh')],
                           env={'TEAM_ID':'YOURTEAMID'},capture_output=True,text=True)
        self.assertNotEqual(p.returncode,0)
        self.assertIn('团队编号',p.stdout)
