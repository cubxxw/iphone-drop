#!/usr/bin/env python3
"""默认离线演练，--live 只发送临时生成的测试卡。"""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
import uuid

ROOT = Path(__file__).resolve().parents[1]
ORDER = '7,2,11'
EXPECTED = ['0007.png', '0002.png', '0011.png']


def cli(*args):
    proc = subprocess.run([ROOT/'bin/iphone-drop', '--json', *args], capture_output=True, text=True)
    return proc.returncode, json.loads(proc.stdout)


def checked(call, *args):
    code, reply = call(*args)
    if code and reply.get('state') == 'uncertain':
        batch, rid = reply['batch'], reply['request']
        print(f'原请求待确认，只读查询 {batch} / {rid}')
        code, reply = call('status', '--batch', batch, '--request', rid)
        if (reply.get('batch'), reply.get('request')) != (batch, rid):
            raise RuntimeError('读到了其他请求的结果，停止')
    if code:
        raise RuntimeError(reply.get('error', '尚未确认，请检查手机'))
    return reply


def pick(call, paths):
    ready = checked(call, 'send', '--show', 'list', *paths)
    names = [f'{n:04d}.png' for n in range(1, 13)]
    if ready['state'] != 'ready' or ready['total'] != 12 or ready['selected'] != names:
        raise RuntimeError('手机没有收到预期的 12 张测试卡')
    batch = ready['batch']
    print('保留本次批次', batch, flush=True)
    result = checked(call, 'show', ORDER, '--batch', batch)
    if (result['state'] != 'presented' or result['batch'] != batch or
            result['selected'] != EXPECTED or result['total'] != 12 or
            result['bytes'] != [ready['bytes'][i-1] for i in (7, 2, 11)]):
        raise RuntimeError('请检查批次、顺序和文件大小')
    return result


def rehearsal():
    """模拟另一批成为最新记录，随后本次 show 超时。"""
    batch, rid = str(uuid.uuid4()), str(uuid.uuid4())
    calls = []

    def fake(*args):
        calls.append(args[0])
        if args[0] == 'send':
            return 0, dict(state='ready', batch=batch, total=12, bytes=list(range(1,13)),
                           selected=[f'{n:04d}.png' for n in range(1,13)])
        if args == ('show', ORDER, '--batch', batch):
            print('另一批刚送达。本次 show 超时。')
            return 1, dict(state='uncertain', batch=batch, request=rid)
        if args == ('status', '--batch', batch, '--request', rid):
            return 0, dict(state='presented',batch=batch,request=rid,total=12,
                           selected=['0007.png','0002.png','0011.png'],bytes=[7,2,11])
        raise RuntimeError('未明确指定自己的批次或请求')

    result = pick(fake, [f'{n:02d}.png' for n in range(1,13)])
    if calls != ['send', 'show', 'status']:
        raise RuntimeError('出现了重复操作')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--live', action='store_true', help='使用已安装直送的测试机，在分享面板停下')
    args = parser.parse_args()
    if args.live:
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)/'cards'
            subprocess.run(['swift', ROOT/'demo/cards.swift', folder], check=True)
            result = pick(cli, sorted(folder.glob('*.png')))
        print('系统面板已打开，尚未选择接收应用。')
    else:
        print('离线演练，以下回执均为模拟数据。')
        result = rehearsal()
    print(' → '.join(result['selected']))
    print('请求', result['request'])


if __name__ == '__main__':
    try:
        main()
    except (ValueError, KeyError, OSError, RuntimeError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error)) from error
