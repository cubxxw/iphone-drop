import unittest
from unittest.mock import Mock, patch

from examples import pick


class RehearsalTests(unittest.TestCase):
    def test_offline(self):
        with patch.object(pick.subprocess, 'run', side_effect=AssertionError), patch('builtins.print'):
            reply = pick.rehearsal()
        self.assertEqual(reply['selected'], ['0007.png', '0002.png', '0011.png'])

    def test_no_retry_on_other_request_or_unavailable(self):
        timeout = (1, dict(state='uncertain', batch='A', request='1'))
        for reply in [(0,dict(batch='B',request='1')),(0,dict(batch='A',request='2')),timeout]:
            call = Mock(side_effect=[timeout,reply])
            with patch('builtins.print'), self.assertRaises(RuntimeError):
                pick.checked(call, 'show','7','--batch','A')
            self.assertEqual(call.call_count,2)
            call.assert_called_with('status','--batch','A','--request','1')

    def test_wrong_order_fails(self):
        ready = dict(state='ready', batch='A', total=12, bytes=[2]*12,
                     selected=[f'{i:04d}.png' for i in range(1,13)])
        wrong = dict(state='presented', batch='A', total=12, bytes=[2]*3,
                     selected=['0002.png','0007.png','0011.png'])
        call = Mock(side_effect=[(0,ready),(0,wrong)])
        with patch('builtins.print'), self.assertRaises(RuntimeError):
            pick.pick(call, [])
