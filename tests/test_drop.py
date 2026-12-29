import importlib.util
from importlib.machinery import SourceFileLoader
import json
from pathlib import Path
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
            present.return_value = dict(state='ready',total=2,bytes=[100,101])
            run('send','--show','list',*self.files)
            batch = present.call_args.args[0]
            self.assertEqual(batch,str(uuid.UUID(batch)))
            present.return_value = dict(state='presented',selected=['0002.mp4'])
            run('show','2')
            present.assert_called_with(batch,'2')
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
