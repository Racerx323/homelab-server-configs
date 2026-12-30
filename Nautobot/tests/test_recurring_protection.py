#!/usr/bin/env python3
"""Neutral schedule/recovery boundary regressions; no production access."""
from datetime import datetime
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from zoneinfo import ZoneInfo

SCRIPTS = Path(__file__).resolve().parents[1]/'ansible/scripts'
sys.path.insert(0, str(SCRIPTS))
import recurring_protection as module
spec = importlib.util.spec_from_file_location('renderer', SCRIPTS/'render-recurring-protection.py')
renderer = importlib.util.module_from_spec(spec); spec.loader.exec_module(renderer)


def configuration(root, prefix='nautobot-protection-test'):
    return dict(schema_version=1, execution_authorized=True, state_directory=str(root), unit_prefix=prefix,
                timezone='America/Chicago', start_hour=3, end_hour=4, capture_seconds=180,
                recovery_seconds=90, run_seconds=3000, prepare_argv=['/bin/true'],
                ansible_argv=['/bin/true'], resume_commands=[['/bin/true'], ['/bin/true']], health_argv=['/bin/true'])


class ProtectionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='nautobot-recurring.')
        self.root = Path(self.tmp.name); self.root.chmod(0o700)
        self.config = configuration(self.root)
        self.path = self.root/'configuration.json'; module.atomic(self.path, self.config)
        self.supervisor = module.Supervisor(self.path)

    def tearDown(self): self.tmp.cleanup()

    def test_replacement_restores_only_terminal_run(self):
        import test_cycle_readback
        with patch.dict(sys.modules, {'cycle_reader': test_cycle_readback.reader}):
            import replacement_backup as replacement
        prior = self.root/'staging'/'nautobot-recurring.previous'
        prior.mkdir(mode=0o700,parents=True)
        previous = dict(root=str(prior),phase='failed',reason='preflight_failed')
        with patch.object(replacement,'BASE',self.root), patch.object(replacement,'metadata'):
            replacement.check_previous(previous)
            for phase in ('manual_intervention','armed','recovering'):
                with self.assertRaisesRegex(ValueError,'prior_preflight'):
                    replacement.check_previous(dict(previous,phase=phase))
            (prior/'unexpected').touch()
            with self.assertRaisesRegex(ValueError,'prior_preflight'):
                replacement.check_previous(previous)
        self.config.update(run_seconds=1800, recovery_seconds=240)
        window = replacement.window(self.config, '2026-12-24', 9)
        start = datetime(2026,12,24,9,40,tzinfo=ZoneInfo('America/Chicago'))
        self.assertTrue(module.in_window(window,start))
        self.assertFalse(module.in_window(window,start.replace(day=25)))
        self.assertFalse(module.in_window(window,start.replace(minute=51)))
        node = self.root/'node'
        original = self.path.read_bytes()
        node.write_bytes(b'old')
        state = self.root/'state.json'
        boot = self.root/'boot'
        boot.write_text('same')

        def start_service(*args, **kwargs):
            self.assertEqual((node.read_bytes(), self.path.read_bytes()), (b'new', b'dated'))
            return subprocess.CompletedProcess([], 1)

        with patch.object(replacement,'STATE',state), patch.object(replacement,'idle',return_value=True), \
             patch.object(replacement,'quarantine'), patch.object(replacement,'metadata'), patch.object(subprocess,'run',side_effect=start_service):
            def launch():
                return replacement.launch(node,self.path,b'new',b'dated',b'old',original,boot,'same',{})
            for phase in ('complete','recovered_failure'):
                module.atomic(state,dict(phase=phase))
                self.assertEqual(launch().returncode,1)
                self.assertEqual((node.read_bytes(),self.path.read_bytes()),(b'old',original))
            module.atomic(state,dict(phase='complete'))
            with patch.object(subprocess,'run',return_value=subprocess.CompletedProcess([],0)):
                with patch.object(replacement,'quarantine',side_effect=AssertionError('unexpected quarantine')):
                    self.assertEqual(replacement.capture(self.path,b'dated',original,boot,'same').returncode,0)
                    self.assertEqual((node.read_bytes(),self.path.read_bytes()),(b'old',original))
                self.assertEqual(launch().returncode,0)
                self.assertEqual((node.read_bytes(),self.path.read_bytes()),(b'new',original))
                node.write_bytes(b'old')
            module.atomic(state,dict(phase='recovering'))
            with self.assertRaisesRegex(ValueError,'manual_reconciliation'):
                launch()
            self.assertEqual((node.read_bytes(),self.path.read_bytes()),(b'new',b'dated'))

    def armed(self):
        import hashlib
        import time
        state = dict(phase='armed', root=str(self.root), deadline=time.monotonic()+100,
                     configuration_sha256=hashlib.sha256(self.path.read_bytes()).hexdigest())
        self.supervisor.write(state)
        return state

    def test_staging_binding_rejects_other_root(self):
        self.config.update(staging_directory=str(self.root),staging_filesystem='ext4')
        module.atomic(self.path,self.config)
        self.supervisor=module.Supervisor(self.path)
        state=self.armed()
        with self.assertRaisesRegex(module.Blocked,'run_root'): self.supervisor.check_binding(state)
        child=self.root/'nautobot-recurring.test'; child.mkdir(mode=0o700)
        state['root']=str(child)
        self.assertEqual(self.supervisor.check_binding(state),child)
        self.config['staging_filesystem']='tmpfs'
        with self.assertRaisesRegex(module.Blocked,'staging_contract'): module.validate(self.config)

    def test_disposal_runs_under_exclusive_lock_after_resume(self):
        self.config['dispose_successful_payload']=True
        module.atomic(self.path,self.config); self.supervisor=module.Supervisor(self.path)
        created=[]
        def command(argv,timeout):
            state=self.supervisor.state(); root=Path(state['root'])
            if state['phase']=='preflight':
                created.append(root);module.atomic(root/'inputs.json',{})
            elif len(argv)>1:  # the Ansible invocation completes verified resume
                state['phase']='resumed';self.supervisor.write(state)
            return 0
        def dispose(root,*helpers):
            self.assertEqual(self.supervisor.state()['phase'],'resumed')
            with self.assertRaises(BlockingIOError):
                with module.lock(self.root/'run.lock',blocking=False): pass
        try:
            with patch.object(module,'in_window',return_value=True),patch.object(self.supervisor,'command',side_effect=command),patch.object(self.supervisor,'check'),patch.object(self.supervisor,'control',return_value=subprocess.CompletedProcess([],0)),patch('recurring_disposal.dispose',side_effect=dispose) as disposal:
                self.assertEqual(self.supervisor.run(),0)
                disposal.assert_called_once()
                self.assertEqual(self.supervisor.state()['phase'],'complete')
        finally:
            import shutil
            for root in created: shutil.rmtree(root)

    def test_dst_windows_and_remaining_recovery_budget(self):
        zone = ZoneInfo('America/Chicago')
        for date in ('2026-03-08', '2026-11-01'):
            self.assertTrue(module.in_window(self.config, datetime.fromisoformat(date+'T03:20:00').replace(tzinfo=zone)))
            for hour in ('02:59:00', '03:59:00', '04:00:00'):
                self.assertFalse(module.in_window(self.config, datetime.fromisoformat(date+'T'+hour).replace(tzinfo=zone)))

    def test_attended_date_minute_window_and_budget(self):
        self.config.update(window_date='2026-11-03', start_hour=9, start_minute=30,
                           end_hour=10, end_minute=30, capture_seconds=450, recovery_seconds=240)
        module.validate(self.config)
        zone = ZoneInfo('America/Chicago')
        for stamp, expected in (
                ('2026-11-03T09:29:59', False), ('2026-11-03T09:30:00', True),
                ('2026-11-03T10:18:30', True), ('2026-11-03T10:18:31', False),
                ('2026-11-03T10:30:00', False), ('2026-11-04T09:30:00', False),
                ('2026-11-02T09:30:00', False)):
            with self.subTest(stamp=stamp):
                self.assertEqual(module.in_window(self.config,
                    datetime.fromisoformat(stamp).replace(tzinfo=zone)), expected)
        for change in ({'start_minute': 60}, {'end_minute': -1},
                       {'start_minute': True}, {'window_date': '2026-11-31'},
                       {'end_hour': 24}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                module.validate({**self.config, **change})

    def test_overlap_does_not_prepare(self):
        with module.lock(self.root/'run.lock'):
            self.assertEqual(self.supervisor.run(), 3)
        self.assertEqual(json.loads((self.root/'last-skip.json').read_text())['reason'], 'overlap')

    def test_latest_start_reserves_complete_service_budget(self):
        cfg = {**self.config, 'run_seconds': 1800, 'recovery_seconds': 240, 'latest_start_minute': 202}
        module.validate(cfg)
        for day in ('2026-03-08', '2026-11-01', '2026-11-05'):
            for stamp, expected in (('03:20:00', True), ('03:22:00', True),
                                    ('03:22:00.000001', False), ('03:48:30', False)):
                self.assertEqual(module.in_window(cfg, datetime.fromisoformat(day+'T'+stamp)
                    .replace(tzinfo=ZoneInfo('America/Chicago'))), expected)
        for latest in (True, 179, 203, 240):
            with self.assertRaisesRegex(ValueError, 'latest_start_budget'):
                module.validate({**cfg, 'latest_start_minute': latest})

    def test_pending_recovery_blocks_new_run(self):
        self.armed()
        with self.assertRaisesRegex(module.Blocked, 'unresolved_recovery'): self.supervisor.run()

    def test_bad_health_cannot_disarm(self):
        self.armed()
        with patch.object(self.supervisor, 'command', return_value=1):
            with self.assertRaisesRegex(module.Blocked, 'health_failed'): self.supervisor.recovered()
        self.assertEqual(self.supervisor.state()['phase'], 'armed')

    def test_recovery_attempts_every_resume_after_quiescence(self):
        self.armed()
        control = subprocess.CompletedProcess([], 0, stdout=b'inactive\n')
        with patch.object(self.supervisor, 'control', return_value=control) as ctl, patch.object(
                self.supervisor, 'command', side_effect=[1,0,0]) as command:
            self.assertEqual(self.supervisor.recover(), 1)
            self.assertEqual(command.call_count, 3)
            self.assertEqual(ctl.call_args_list[0].args, ('stop','--no-block','nautobot-protection-test.service'))
        self.assertEqual(self.supervisor.state()['phase'], 'manual_intervention')

    def test_duplicate_recovery_trigger_does_not_race(self):
        self.armed()
        with module.lock(self.root/'recovery.lock'), patch.object(self.supervisor,'control') as control:
            self.assertEqual(self.supervisor.recover(),0)
            control.assert_not_called()
        self.assertEqual(self.supervisor.state()['phase'],'armed')

    def test_late_health_success_cannot_disarm_capture_guard(self):
        state=self.armed();clock=[state['deadline']-1]
        def command(argv,timeout):
            clock[0]+=2
            return 0
        with patch.object(module.time,'monotonic',side_effect=lambda:clock[0]), \
                patch.object(self.supervisor,'command',side_effect=command), \
                patch.object(self.supervisor,'control') as control:
            with self.assertRaisesRegex(module.Blocked,'guard_already_due'):self.supervisor.recovered()
            control.assert_not_called()
        self.assertEqual(self.supervisor.state()['phase'],'armed')

    def test_readiness_cannot_extend_total_recovery_budget(self):
        self.armed()
        self.supervisor.config['recovery_seconds']=240
        self.supervisor.config['resume_commands']=[['/bin/true']]*3
        clock=[0.0];timeouts=[]
        def control(*args):
            if args[:2]==('stop','--no-block'):clock[0]+=100
            return subprocess.CompletedProcess([],0,stdout=b'inactive\n')
        def command(argv,timeout):
            timeouts.append(timeout);clock[0]+=timeout
            return 124 if len(timeouts)==4 else 0
        with patch.object(module.time,'monotonic',side_effect=lambda:clock[0]), \
                patch.object(self.supervisor,'control',side_effect=control), \
                patch.object(self.supervisor,'command',side_effect=command):
            self.assertEqual(self.supervisor.recover(),1)
        self.assertEqual(timeouts,[30,30,30,50])
        self.assertEqual(clock[0],240)
        self.assertEqual(self.supervisor.state()['phase'],'manual_intervention')

    def test_late_timer_does_not_interrupt_upload(self):
        state = self.armed(); state['phase'] = 'resumed'; self.supervisor.write(state)
        with patch.object(self.supervisor, 'control') as control:
            self.assertEqual(self.supervisor.guard(), 0)
            control.assert_not_called()
        self.assertEqual(self.supervisor.state()['phase'], 'resumed')

    def test_cleanup_continues_after_bad_metadata(self):
        (self.root/'password').symlink_to('/does-not-exist')
        module.atomic(self.root/'credentials.json', {'test':True})
        with self.assertRaises(module.Blocked): self.supervisor.cleanup(self.root)
        self.assertFalse((self.root/'credentials.json').exists())

    def test_yesterday_success_is_missed_after_window(self):
        now = datetime(2026,9,28,4,5,tzinfo=ZoneInfo('America/Chicago'))
        old = datetime(2026,9,27,3,50,tzinfo=now.tzinfo).timestamp()
        self.supervisor.write(dict(phase='complete',last_success=old))
        with patch.object(module, 'datetime') as dt, patch.object(module.time, 'time', return_value=now.timestamp()):
            dt.now.return_value=now; dt.fromtimestamp.side_effect=datetime.fromtimestamp
            self.assertEqual(self.supervisor.missed(), 1)
            self.supervisor.write(dict(phase='complete',last_success=now.timestamp()-60))
            self.assertEqual(self.supervisor.missed(), 0)

    def test_units_use_oneshot_deadlines_no_catchup(self):
        units = renderer.render(self.path, SCRIPTS/'recurring_protection.py')
        self.assertIn('TimeoutStartSec=', units['nautobot-protection-test.service'])
        self.assertIn('KillMode=control-group', units['nautobot-protection-test.service'])
        self.assertIn('Persistent=false', units['nautobot-protection-test.timer'])
        self.assertIn('03:20:00 America/Chicago', units['nautobot-protection-test.timer'])
        for text in units.values(): self.assertNotIn('RuntimeMaxSec', text)


if __name__ == '__main__': unittest.main()
