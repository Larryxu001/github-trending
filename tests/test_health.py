import unittest
from unittest.mock import patch
import health_check

class HealthTest(unittest.TestCase):
    def test_unchanged_failure_does_not_repeat_alert(self):
        with patch.object(health_check,'problems',return_value=['same failure']), patch.object(health_check,'load',return_value={'errors':['same failure']}), patch.object(health_check,'write',side_effect=AssertionError('unexpected write')):
            health_check.run()
    def test_changed_failure_persists_before_alert(self):
        events=[]
        with patch.object(health_check,'problems',return_value=['Worker PAT invalid']), patch.object(health_check,'load',return_value={}), patch.object(health_check,'write',side_effect=lambda *a:events.append(('write',a[1]['notification']))), patch('report_jobs.checkpoint',side_effect=lambda *a:events.append(('persist',None))), patch('report_jobs.send_once',side_effect=lambda *a:events.append(('send',a[0]))):
            health_check.run()
        sent = next(event for event in events if event[0] == 'send')
        self.assertLess(events.index(('persist',None)),events.index(sent))
        self.assertEqual(sent[1]['msg_type'], 'text')
        self.assertIn('Worker PAT invalid', sent[1]['content']['text'])
        self.assertIn(('write','sent'),events)

    def test_explicit_rejection_is_recorded_and_retried(self):
        from report_jobs import DeliveryRejected
        snapshots = []
        with patch.object(health_check, 'problems', return_value=['stalled']), \
             patch.object(health_check, 'load', side_effect=lambda *args: snapshots[-1] if snapshots else {}), \
             patch.object(health_check, 'write', side_effect=lambda path, data: snapshots.append(data)), \
             patch('report_jobs.checkpoint'), \
             patch('report_jobs.send_once', side_effect=[DeliveryRejected('rejected'), {}]) as send:
            with self.assertRaises(DeliveryRejected):
                health_check.run()
            self.assertEqual(snapshots[-1]['notification'], 'rejected')
            health_check.run()
        self.assertEqual(send.call_count, 2)
        self.assertEqual(snapshots[-1]['notification'], 'sent')
