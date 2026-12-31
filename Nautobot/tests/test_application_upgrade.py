"""Test release drift and native admission without starting a service."""
from pathlib import Path
import json
import runpy
import tempfile
import unittest
from unittest.mock import patch

import yaml

ROOT = Path(__file__).resolve().parents[1]
candidate = json.loads((ROOT/'proposals/application-upgrade.json').read_text())
upgrade = runpy.run_path(str(ROOT/'ansible/scripts/prepare-upgrade.py'))


class ApplicationUpgrade(unittest.TestCase):
    def test_serving_metadata_and_successor(self):
        import sys
        scripts = ROOT/'ansible/scripts'
        validate = runpy.run_path(str(scripts/'validate-contracts.py'))['validate_release']
        desired = yaml.safe_load((ROOT/'manifests/desired-state.yaml').read_text())
        accepted = yaml.safe_load((ROOT/'manifests/accepted-live-state.yaml').read_text())
        validate(desired, accepted)
        hashes = accepted['recurring_logical_promotion']['runtime_sha256']
        with patch.dict(hashes, {'metadata/desired-state.yaml': '0'*64}):
            with self.assertRaisesRegex(ValueError, 'metadata drift'):
                validate(desired, accepted)
        with self.assertRaisesRegex(ValueError, 'image metadata drift'):
            validate(desired, accepted, b'{}')
        with patch.object(sys, 'path', [str(scripts), *sys.path]):
            check = runpy.run_path(str(scripts/'run-release.py'))['check_successor']
        base = desired['images']['nautobot_base']
        wheel, = desired['custom_image']['python_artifacts']
        current = {'nautobot': base['accepted_version'], 'base': {'arm64': base['manifest_digest']},
                   'nautobot-dns-models': wheel['version'], 'wheel_sha256': wheel['sha256']}
        with self.assertRaisesRegex(ValueError, 'already installed'):
            check(desired, current)
        check(desired, dict(current, base={'arm64': 'sha256:'+'1'*64}))

    def test_checkpoint_input_matches_reviewed_custom_dump(self):
        import hashlib
        import io
        import sys
        with patch.object(sys, 'path', [str(ROOT/'ansible/scripts'), *sys.path]):
            verify = runpy.run_path(str(ROOT/'tests/release_local.py'))['checkpoint_input']
        data = b'PGDMPdisposable'
        expected = hashlib.sha256(data).hexdigest()
        with patch('builtins.print'):
            self.assertEqual(verify(io.BytesIO(data), expected), data)
            for invalid, digest in [(data[:-1], expected), (data+b'x', expected),
                                    (b'plain', hashlib.sha256(b'plain').hexdigest())]:
                with self.assertRaisesRegex(ValueError, 'unverified checkpoint'):
                    verify(io.BytesIO(invalid), digest)

    def test_disposable_upgrade_failure_boundaries(self):
        from unittest.mock import Mock
        rehearse = runpy.run_path(str(ROOT/'tests/qualify-workload-local.py'))['rehearse_upgrade']
        for fault in ('capture', 'migration', 'changed', 'restore', 'recovery'):
            with self.subTest(fault=fault), tempfile.TemporaryDirectory() as tmp:
                output = Path(tmp)
                app = Mock(side_effect=['ok', 'ok' if fault != 'migration' else 'drift',
                                        'drift' if fault == 'recovery' else 'ok'])
                call = Mock(side_effect=[RuntimeError('capture')] if fault == 'capture' else
                            ['', '', 'a'*64, 'b'*64 if fault == 'changed' else 'a'*64,
                             RuntimeError('restore') if fault == 'restore' else ''])
                with patch.dict(rehearse.__globals__, command=call), self.assertRaises(RuntimeError):
                    rehearse(['pg'], app, 'old', 'new', output)
                phases = [json.loads(line)['phase'] for line in
                          (output/'transition.jsonl').read_text().splitlines()]
                if fault == 'capture':
                    self.assertEqual(phases, ['checkpoint_failed','predecessor_verified'])
                    self.assertEqual(app.call_args.args, ('old','recovery'))
                elif fault == 'migration':
                    self.assertEqual(phases[-2:], ['migration_failed','predecessor_verified'])
                    self.assertEqual(call.call_args.args[0][-1], '/var/lib/postgresql/data/checkpoint.dump')
                else:
                    self.assertEqual(phases[-1], 'recovery_failed')
                    if fault == 'changed':
                        self.assertEqual(call.call_count, 4)

    def test_admission(self):
        tasks = yaml.safe_load((ROOT/'ansible/playbooks/qualify-image.yaml').read_text())[0]['tasks']
        self.assertNotIn('build_spec.boot_id', str(tasks))
        binds = [t['ansible.builtin.copy'] for t in tasks
                 if t.get('ansible.builtin.copy', {}).get('dest', '').endswith('/admitted-boot.json')]
        self.assertEqual(len(binds), 1)
        self.assertIn('build_identity.results[1].stdout', binds[0]['content'])
        self.assertEqual(binds[0]['mode'], '0600')
        self.assertEqual(sum(t.get('failed_when') ==
            'current_build_boot.stdout != build_identity.results[1].stdout' for t in tasks), 2)

    def test_immutable_pair(self):
        for fault in ('none', 'amd64', 'arm64', 'wheel', 'yanked', 'cache'):
            with self.subTest(fault=fault), tempfile.TemporaryDirectory() as temp:
                dest = Path(temp)/'candidate'
                images = [{'os':'linux', 'architecture':a, 'digest':d if fault != a else 'sha256:'+'0'*64}
                          for a, d in candidate['base'].items()]
                wheel = {'filename':'nautobot_dns_models-'+candidate['nautobot-dns-models']+'-py3-none-any.whl',
                         'digests':{'sha256':'0'*64 if fault == 'wheel' else candidate['wheel_sha256']},
                         'yanked':fault == 'yanked'}
                def fetch(url):
                    return {'urls':[wheel]} if 'pypi.org' in url else {'images':images}
                cache = Path(temp)/'wheel'
                cache.write_bytes(b'changed')
                with patch.object(runpy, 'run_path', return_value={'upstream':fetch, 'wheel_metadata':lambda *a: None}):
                    if fault == 'none':
                        upgrade['prepare'](dest, 'arm64')
                        self.assertIn(candidate['base']['arm64'], (dest/'Containerfile').read_text())
                        self.assertIn(candidate['wheel_sha256'], (dest/'requirements.lock').read_text())
                    else:
                        with self.assertRaises(ValueError):
                            upgrade['prepare'](dest, 'arm64', cache if fault == 'cache' else None)
                        self.assertFalse(dest.exists())

    def test_separate_store_and_archive_pins(self):
        runtime = runpy.run_path(str(ROOT/'ansible/scripts/upgrade_runtime.py'))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive = root/'image.tar'
            archive.write_bytes(b'candidate')
            pins = dict(application='a'*64, postgresql='b'*64, redis='c'*64)
            candidate_image = dict(image_id='sha256:'+'d'*64, archive_sha256=runtime['digest'](archive))
            cmd = runtime['engine_for'](root)
            calls = []

            def command(argv):
                calls.append(argv)
                if 'inspect' in argv:
                    return json.dumps([dict(Id=argv[-1], Architecture='arm64', Os='linux')])
                return ''

            load = runtime['load_images']
            with self.assertRaises(ValueError):
                load(['/usr/bin/podman'], root, pins, archive, candidate_image, command)
            with self.assertRaises(ValueError):
                load(cmd, root, pins, archive, dict(candidate_image, archive_sha256='0'*64), command)
            self.assertFalse(calls)
            self.assertEqual(load(cmd, root, pins, archive, candidate_image, command), 'd'*64)
            self.assertEqual(sum('load' in call for call in calls), 4)
            for call in calls:
                if call[:len(cmd)] != cmd:
                    self.assertEqual(call[1], 'save')
                    self.assertIn(call[-1], pins.values())
            with self.assertRaises(FileExistsError):
                load(cmd, root, pins, archive, candidate_image, command)

    def test_trial_play_uses_shared_preflight_and_independent_cleanup(self):
        tasks = yaml.safe_load((ROOT/'ansible/playbooks/qualify-upgrade.yaml').read_text())[0]['tasks']
        self.assertEqual(tasks[1]['ansible.builtin.include_tasks'], 'restore-stage.yaml')
        argv = tasks[2]['block'][2]['ansible.builtin.command']['argv']
        self.assertIn('--user', argv)
        self.assertIn('--property=RuntimeMaxSec=3600', argv)
        self.assertTrue(any('ExecStopPost=' in arg and ' cleanup ' in arg for arg in argv))
        self.assertNotIn('restore-application.yaml', str(tasks))

    def test_release_recovery_never_uses_latest_or_reopens_after_uncertain_restore(self):
        from unittest.mock import MagicMock
        release = runpy.run_path(str(ROOT/'ansible/scripts/release_transaction.py'))
        checkpoint = release['Checkpoint']('a'*64, 'local', 'b'*64, (), ())
        for fault in ('success', 'drain', 'checkpoint', 'migration', 'drift', 'restore', 'post_open'):
            with self.subTest(fault=fault), tempfile.TemporaryDirectory() as tmp:
                service = MagicMock(spec=["lease", "admit", "block_writes", "drain_and_stop", "assert_fenced", "capture", "migrate", "verify", "stop_candidate", "verify_checkpoint", "restore", "open_writes", "verify_serving"])
                service.capture.return_value = checkpoint
                service.verify_checkpoint.return_value = checkpoint
                if fault == 'drain':
                    service.drain_and_stop.side_effect = RuntimeError('drain')
                if fault == 'checkpoint':
                    service.capture.side_effect = RuntimeError('checkpoint')
                if fault in ('migration', 'drift', 'restore'):
                    service.migrate.side_effect = RuntimeError('migration')
                if fault == 'drift':
                    service.verify_checkpoint.return_value = release['Checkpoint']('c'*64, 'local', 'b'*64, (), ())
                if fault == 'restore':
                    service.restore.side_effect = RuntimeError('restore')
                if fault == 'post_open':
                    service.verify_serving.side_effect = RuntimeError('post_open')
                root = Path(tmp)
                if fault == 'success':
                    release['update'](root, service)
                else:
                    with self.assertRaises(RuntimeError):
                        release['update'](root, service)
                if fault in ('drift', 'restore'):
                    self.assertTrue((root/'manual_intervention.json').exists())
                    service.open_writes.assert_not_called()
                elif fault in ('drain','checkpoint','migration'):
                    service.open_writes.assert_called_once_with('predecessor')
                else:
                    service.open_writes.assert_called_once_with('candidate')
                if fault in ('migration','restore'):
                    service.restore.assert_called_once_with(checkpoint)
                else:
                    service.restore.assert_not_called()
                if fault == 'drain':
                    service.capture.assert_not_called()
                    service.assert_fenced.assert_not_called()
                    service.verify.assert_called_once_with('predecessor')
                if fault in ('checkpoint','drain'):
                    service.migrate.assert_not_called()
                if fault == 'post_open':
                    self.assertTrue((root/'reconcile_writes.json').exists())
                with self.assertRaises(FileExistsError):
                    release['update'](root, service)
                service.admit.assert_called_once()

    def test_checkpoint_reads_producer_receipt_and_rejects_changed_payload(self):
        from unittest.mock import Mock
        backup = runpy.run_path(str(ROOT.parent/'restic/tests/test_application_backup.py'))
        release = runpy.run_path(str(ROOT/'ansible/scripts/release_transaction.py'))
        verify = release['verify_checkpoint']
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            producer = backup['producer']
            contract = backup['contract']()
            (root/'logical-reference.json').write_text('{}')
            images = dict.fromkeys(['web','worker','scheduler','postgresql','redis'], 'c'*64)
            (root/'recurring-before.json').write_text(json.dumps({'images': images}))
            logical = Mock()
            node = Mock()
            node.load.return_value = contract
            import subprocess
            contract.update(restic='/usr/bin/echo', restic_version='version',
                            required_filesystem=subprocess.check_output(
                                ['/usr/bin/findmnt', '-n', '-o', 'SOURCE', '-T', tmp], text=True).strip(),
                            dump_validator=['/usr/bin/grep', '-q', '^PGDMP'])
            for section in contract['captures'].values():
                section['argv'] = ['/usr/bin/echo', 'PGDMPfixture']
            (root/'application-backup.json').write_text(json.dumps(contract))
            for name, value in [('source-password','temporary'),('source-credentials.json','{}'),
                                ('repository', contract['repository_url'])]:
                (root/name).write_text(value)
                (root/name).chmod(0o600)
            capture = release['capture']
            point = capture(root, node, producer, logical)
            self.assertFalse((root/'application-backup-started.json').exists())
            self.assertFalse((root/'application-upload-attempt.json').exists())
            receipt = root/'application-capture-result.json'
            self.assertEqual(point.checkpoint_id, producer.digest(receipt))
            self.assertEqual(point.storage, 'local')
            self.assertFalse((root/'source-password').exists())
            self.assertFalse((root/'source-credentials.json').exists())
            self.assertEqual(point, verify(root, producer, logical))
            with self.assertRaisesRegex(ValueError, 'already attempted'):
                capture(root, node, producer, logical)
            valid = receipt.read_bytes()
            for change in (dict(mode='all'), dict(upload_attempted=True), dict(snapshot_id='b'*64)):
                receipt.write_text(json.dumps(dict(json.loads(valid), **change)))
                with self.assertRaisesRegex(ValueError, 'checkpoint incomplete'):
                    verify(root, producer, logical)
            failed = dict(json.loads(valid), phase='capture_media', failure_class='Blocked', reason='command_timeout')
            receipt.write_text(json.dumps(failed))
            with self.assertRaisesRegex(ValueError, 'capture_media .*command_timeout'):
                verify(root, producer, logical)
            failed.update(phase='private', reason='sensitive text')
            receipt.write_text(json.dumps(failed))
            with self.assertRaisesRegex(ValueError, 'preparation .*see private producer receipt'):
                verify(root, producer, logical)
            receipt.write_bytes(valid)
            (root/'payload/media').write_bytes(b'drift')
            with self.assertRaisesRegex(producer.Blocked, 'payload_changed'):
                verify(root, producer, logical)

    def test_release_refuses_different_installed_capture_helper(self):
        import hashlib
        import sys
        scripts = ROOT/'ansible/scripts'
        with patch.object(sys, 'path', [str(scripts), *sys.path]):
            check = runpy.run_path(str(scripts/'run-release.py'))['check_capture_helper']
        key = 'scripts/recurring_node.py'
        check({key: hashlib.sha256((scripts/'recurring_node.py').read_bytes()).hexdigest()})
        for invalid in ({}, {key:'0'*64}):
            with self.assertRaisesRegex(ValueError, 'capture helper'):
                check(invalid)

    def test_capture_respects_recovery_reserve(self):
        import sys
        from unittest.mock import Mock
        with patch.object(sys, 'path', [str(ROOT/'ansible/scripts'), *sys.path]):
            module = runpy.run_path(str(ROOT/'ansible/scripts/release_node.py'))
        service = object.__new__(module['Release'])
        service.node = Mock()
        service.root = Path('/unused')
        service.observe = Mock()
        service.probe = Mock()
        service.node.load.return_value = {'timeout_seconds':300}
        service.op = {'cutoff':1300}
        with patch.object(module['ReleaseBackup'], 'capture') as run:
            with patch('time.time', return_value=1001), self.assertRaisesRegex(ValueError, 'reserve'):
                service.capture()
            run.assert_not_called()
            with patch('time.time', return_value=1000):
                service.capture()
            run.assert_called_once()

    def test_backup_exclusion_and_interrupted_credential_preparation(self):
        from unittest.mock import Mock
        import sys
        scripts = ROOT/'ansible/scripts'
        release = runpy.run_path(str(scripts/'release_transaction.py'))
        with tempfile.TemporaryDirectory() as tmp, patch.object(sys, 'path', [str(scripts), *sys.path]):
            import recurring_protection
            parent = Path(tmp)
            root = parent/'nautobot-recurring.trial'
            root.mkdir(mode=0o700)
            node = Mock()
            node.binding.return_value = dict(logical_reference=True, supervisor_configuration='supervisor.json')
            supervisor = node.Supervisor.return_value
            supervisor.config = dict(staging_directory=str(parent))
            supervisor.state_dir = parent
            supervisor.state.return_value = dict(phase='armed')
            backup = release['ReleaseBackup'](root, parent/'binding', node, recurring_protection, Mock())
            with self.assertRaises(ValueError):
                backup.lease()
            supervisor.state.return_value = dict(phase='complete')
            source = root/'source-password'

            def partial(*args):
                source.touch(mode=0o600)
                raise RuntimeError('interrupted')

            node.prepare.side_effect = partial
            with self.assertRaisesRegex(RuntimeError, 'interrupted'), backup.lease():
                with self.assertRaises(BlockingIOError):
                    backup.lease()
                release['record'](root, 'attempt')
                backup.prepare()
            self.assertFalse(source.exists())
            with backup.lease():
                pass

    def test_database_swap_requires_verified_bytes_and_continuing_fence(self):
        import hashlib
        from unittest.mock import Mock
        release = runpy.run_path(str(ROOT/'ansible/scripts/release_transaction.py'))
        data = b'PGDMPfixture'
        sections = (('postgresql_custom_dump', hashlib.sha256(data).hexdigest()),)
        point = release['Checkpoint']('a'*64, 'repo', 'ref', sections, ())
        recover = release['recover_database']
        pg = Mock()
        with self.assertRaises(ValueError):
            recover(pg, Mock(), point, data+b'changed')
        pg.assert_not_called()
        fence = Mock(side_effect=[None, RuntimeError('writer returned')])
        with self.assertRaisesRegex(RuntimeError, 'writer returned'):
            recover(pg, fence, point, data)
        self.assertEqual(pg.call_count, 2)
        self.assertEqual(pg.call_args.args[1], data)
        self.assertNotIn('RENAME', str(pg.call_args_list))

    def test_release_refresh_and_interrupted_install(self):
        import sys
        import hashlib
        with patch.object(sys, 'path', [str(ROOT/'ansible/scripts'), *sys.path]):
            import release_node as release
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            binding = base/'binding.json'
            metadata = base/'metadata'
            metadata.mkdir()
            previous = json.loads((ROOT/'manifests/qualified-image.json').read_text())
            cfg = dict(artifact_sha256={}, metadata_files={}, image_ids={'redis':'unchanged'},
                       versions={}, logical_reference=True)
            for role in (*release.ROLES, 'migration'):
                unit = base/('nautobot-'+role+'.container')
                unit.write_text('[Container]\nImage='+previous['reference']+'\nPull=never\n')
                unit.chmod(0o600)
                cfg['artifact_sha256'][str(unit)] = release.digest(unit.read_bytes())
                if role != 'migration':
                    cfg['image_ids'][role] = previous['image_id']
            for name, path in (('qualified-image.json', ROOT/'manifests/qualified-image.json'),
                               ('desired-state.yaml', ROOT/'manifests/desired-state.yaml'),
                               ('requirements.lock', ROOT/'container/requirements.lock')):
                target = metadata/name
                target.write_bytes(path.read_bytes())
                target.chmod(0o600)
                cfg['metadata_files'][name] = dict(path=str(target), sha256=release.digest(target.read_bytes()))
            binding.write_text(json.dumps(cfg))
            binding.chmod(0o600)
            image = dict(image_id='sha256:'+'1'*64, oci_manifest_digest='sha256:'+'2'*64,
                         archive_sha256='3'*64, versions={k:candidate[k] for k in ('nautobot','nautobot-dns-models')})
            new = dict(image, reference='localhost/nautobot-homelab@'+image['oci_manifest_digest'])
            files = release.changes(binding, cfg, image, {'qualified-image.json':json.dumps(new).encode(),
                                    'desired-state.yaml': b'candidate', 'requirements.lock':b'new'}, base)
            def guard():
                if sum(p.read_bytes() == pair[1] for p,pair in files.items()) == 5:
                    raise RuntimeError('fence lost')
            with self.assertRaisesRegex(RuntimeError, 'fence lost'):
                release.install(files, True, guard)
            release.install(files, False, lambda: None)
            self.assertTrue(all(p.read_bytes() == pair[0] for p,pair in files.items()))
            release.install(files, True, lambda: None)
            refreshed = json.loads(binding.read_text())
            self.assertEqual(refreshed['image_ids']['redis'], 'unchanged')
            self.assertTrue(refreshed['logical_reference'])
            self.assertEqual(refreshed['versions'], image['versions'])
            for key, item in refreshed['metadata_files'].items():
                self.assertEqual(hashlib.sha256(Path(item['path']).read_bytes()).hexdigest(), item['sha256'])
            for path, expected in refreshed['artifact_sha256'].items():
                self.assertEqual(release.digest(Path(path).read_bytes()), expected)
            binding.write_text('unexpected')
            with self.assertRaisesRegex(ValueError, 'installation drift'):
                release.install(files, False, lambda: None)
            self.assertEqual(binding.read_text(), 'unexpected')

    def test_observer_loss_and_timer_drift_stop_the_release(self):
        import sys
        import io
        import time
        from unittest.mock import Mock
        with patch.object(sys, 'path', [str(ROOT/'ansible/scripts'), *sys.path]):
            import release_node as release
        service = object.__new__(release.Release)
        service.op = dict(cutoff=time.time()+60)
        service.initial_timers = {'protection':'before'}
        service.timers = lambda: {'protection':'after'}
        with self.assertRaisesRegex(ValueError, 'timer or boot'):
            service.observe()
        service.continuity = Mock()
        service.sample = Mock()
        with patch.object(release.select, 'select', return_value=([],[],[])), patch.object(sys, 'stdout', io.StringIO()):
            with self.assertRaisesRegex(ValueError, 'observer unavailable'):
                service.observe()
        service.op['cutoff'] = time.time()-1
        with self.assertRaisesRegex(ValueError, 'recovery reserve'):
            service.observe()

    def test_partial_drain_requires_unchanged_running_writers(self):
        import sys
        from unittest.mock import Mock
        with patch.object(sys, 'path', [str(ROOT/'ansible/scripts'), *sys.path]):
            import release_node as release
        with tempfile.TemporaryDirectory() as tmp:
            service = object.__new__(release.Release)
            service.root = Path(tmp)
            service.continuity = Mock()
            service.partially_drained = True
            service.verify_partial = Mock()
            service.cfg = dict(artifact_sha256={})
            service.binding = service.root/'binding'
            service.node = Mock()
            service.node.binding.return_value = service.cfg
            worker = dict(ActiveState='active', InvocationID='original')
            service.before = dict(services={'nautobot-worker.service':worker})
            states = {'nautobot-'+r+'.service':dict(ActiveState='inactive') for r in release.ROLES}
            states['nautobot-worker.service'] = dict(worker)
            service.node.states.return_value = states
            service.verify('predecessor')
            states['nautobot-worker.service']['InvocationID'] = 'changed'
            with self.assertRaisesRegex(ValueError, 'uncertain writer'):
                service.verify('predecessor')
            with self.assertRaisesRegex(ValueError, 'partial drain'):
                service.verify('candidate')

    def test_release_controller_responds_only_on_live_pipe(self):
        import io
        import subprocess
        import sys
        import time
        with patch.object(sys, 'path', [str(ROOT/'ansible/scripts'), *sys.path]):
            controller = runpy.run_path(str(ROOT/'ansible/scripts/run-release.py'))['controller']
        for code in (0, 1):
            with self.subTest(code=code), subprocess.Popen(
                [sys.executable, '-B', '-c',
                 "import sys; sys.stdin.readline(); print('observe '+'b'*24,flush=True); "
                 "assert sys.stdin.readline().strip()=='b'*24; print('done'); sys.exit("+str(code)+")"],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, bufsize=0) as proc:
                out = io.BytesIO()
                self.assertEqual(controller(proc, 'disposable', time.monotonic()+5, out), code)
                self.assertEqual(out.getvalue(), b'done\n')

    def test_probe_failure_survives_controller_exit(self):
        import io
        import subprocess
        import sys
        import time
        scripts = ROOT/'ansible/scripts'
        with patch.object(sys, 'path', [str(scripts), *sys.path]):
            launcher = runpy.run_path(str(scripts/'run-release.py'))
        child = """
import sys
from pathlib import Path
from release_node import run_probe, record, emit_result
root = Path(sys.argv[1])
sys.stdin.readline()
record(root, 'admitted', timers={}, sample={'count': 1})
record(root, 'migration_started')
sections = {str(i): 'a'*64 for i in range(6)}
record(root, 'application-capture-result', mode='capture', capture_passed=True,
       upload_attempted=False, content_sha256=sections)
record(root, 'checkpoint', checkpoint_id='b'*64, storage='local', sections=list(sections.items()))
try:
    run_probe(root, 'migrate', [sys.executable, '-c',
        "import sys; print('x'*9000+' progress'); print('release-step=post_upgrade', file=sys.stderr); "
        "print(sys.stdin.read(), file=sys.stderr); print('cause 42',file=sys.stderr); sys.exit(7)"],
        b'private-example', [b'private-example'])
except RuntimeError:
    record(root, 'upgrade_failed')
    record(root, 'data_recovered', checkpoint_id='b'*64)
    record(root, 'predecessor_verified')
    record(root, 'opening', release='predecessor')
    record(root, 'readback', release='predecessor', timers={}, sample={'count': 2})
    record(root, 'serving', release='predecessor')
    emit_result(root)
    sys.exit(1)
"""
        with tempfile.TemporaryDirectory() as tmp, subprocess.Popen(
                [sys.executable, '-B', '-c', child, tmp], cwd=scripts,
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, bufsize=0) as proc:
            out = io.BytesIO()
            self.assertEqual(launcher['controller'](proc, 'unused', time.monotonic()+10, out), 1)
            result = json.loads(out.getvalue())
            self.assertNotIn(b'private-example', out.getvalue())
            receipt = Path(tmp)/'probe_migrate.json'
            self.assertEqual(receipt.stat().st_mode & 0o777, 0o600)
            failure = result['receipts']['probe_migrate']
            self.assertEqual(json.loads(receipt.read_bytes()), failure)
            self.assertEqual((failure['exit_status'], failure['step']), (7, 'post_upgrade'))
            self.assertTrue(failure['truncated'])
            self.assertIn('progress', failure['stdout'])
            self.assertIn('cause 42', failure['stderr'])
            self.assertIn('predecessor serving', launcher['failure_status'](result))
            self.assertTrue(launcher['local_checkpoint'](result['receipts']))
            capture = result['receipts']['application-capture-result']
            for change in (dict(mode='all'), dict(upload_attempted=True), dict(content_sha256={})):
                with patch.dict(capture, change):
                    self.assertFalse(launcher['local_checkpoint'](result['receipts']))
            result['receipts']['data_recovered']['checkpoint_id'] = 'changed'
            self.assertNotIn('predecessor serving', launcher['failure_status'](result))

    def test_migration_error_precedes_cleanup_error(self):
        import subprocess
        import sys
        from unittest.mock import Mock
        with patch.object(sys, 'path', [str(ROOT/'ansible/scripts'), *sys.path]):
            import release_node as release
        with tempfile.TemporaryDirectory() as tmp, patch.object(release, 'HOME', Path(tmp)):
            service = object.__new__(release.Release)
            service.op = {'token': 'example', 'candidate': {'image_id': 'disposable'}}
            service.cfg = {'image_ids': {'redis': 'disposable'}}
            service.password = b'disposable-input'
            service.node = Mock()
            service.assert_fenced = Mock()
            service.helpers = Mock(return_value=[])
            service.root = Path(tmp)
            (service.root/'runtime').mkdir()
            (service.root/'runtime/web.env').write_bytes(b'DB_PASSWORD=example-value')
            service.cleanup = Mock(side_effect=RuntimeError('cleanup failed'))
            native = subprocess.Popen

            def execute(argv, **kwargs):
                if argv[-1] == 'migrate':
                    command = ("import sys; print('example-value'); "
                               "sys.exit('database error during migration')")
                else:
                    self.assertIn('redis-server', argv)
                    command = "print('broker')"
                return native([sys.executable, '-B', '-c', command], **kwargs)

            with patch.object(subprocess, 'Popen', execute), self.assertRaisesRegex(RuntimeError, 'cleanup failed'):
                service.probe('migrate')
            receipt = (service.root/'probe_migrate.json').read_bytes()
            self.assertIn(b'database error during migration', receipt)
            self.assertNotIn(b'example-value', receipt)

    def test_output_limit_does_not_cap_native_files(self):
        import sys
        with patch.object(sys, 'path', [str(ROOT/'ansible/scripts'), *sys.path]):
            import release_node as release
        with tempfile.TemporaryDirectory() as tmp:
            command = ("import tempfile; f=tempfile.TemporaryFile(); "
                       "f.truncate(5*1024**2); print('ok')")
            output = release.run_probe(Path(tmp), 'baseline', [sys.executable, '-c', command], b'', [])
            self.assertEqual(output.strip(), b'ok')

    def test_probe_timeout_and_output_limit(self):
        import sys
        with patch.object(sys, 'path', [str(ROOT/'ansible/scripts'), *sys.path]):
            import release_node as release
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for mode, reason, cmd in (
                    ('baseline', 'timeout', "import time; print('before', flush=True); time.sleep(5)"),
                    ('candidate', 'output_limit', "import os; os.write(1, b'x'*(4*1024**2))")):
                with self.assertRaises(RuntimeError):
                    release.run_probe(root, mode, [sys.executable, '-c', cmd], b'', [], timeout=1)
                failure = json.loads((root/('probe_'+mode+'.json')).read_text())
                self.assertEqual(failure['reason'], reason)
                if reason == 'timeout':
                    self.assertIn('before', failure['stdout'])
                else:
                    self.assertTrue(failure['truncated'])

    def test_helper_removal_requires_matching_ids_in_dependency_order(self):
        import sys
        from unittest.mock import Mock
        with patch.object(sys, 'path', [str(ROOT/'ansible/scripts'), *sys.path]):
            import release_node as release
        service = object.__new__(release.Release)
        service.op = {'token': 'local'}
        service.node = Mock()
        broker, app = 'a'*64, 'b'*64
        service.helpers = Mock(side_effect=[[broker, app], []])
        service.node.pod.side_effect = [b'local-broker', b'local-app', b'', b'']
        service.cleanup()
        self.assertEqual([call.args[0][-1] for call in service.node.pod.call_args_list[2:]], [app, broker])
        service.helpers = Mock(return_value=[broker, app])
        service.node.pod.reset_mock()
        service.node.pod.side_effect = [b'local-broker', b'other-app']
        with self.assertRaisesRegex(ValueError, 'unexpected helper'):
            service.cleanup()
        self.assertTrue(all(call.args[0][0] == 'inspect' for call in service.node.pod.call_args_list))

    def test_stale_scheduler_stops_before_web_and_prohibits_reset(self):
        import sys
        from unittest.mock import Mock
        with patch.object(sys, 'path', [str(ROOT/'ansible/scripts'), *sys.path]):
            import release_transaction as transaction
        with tempfile.TemporaryDirectory() as tmp:
            service = object.__new__(transaction.ReleaseBackup)
            service.root = Path(tmp)
            service.boot = Path('/proc/sys/kernel/random/boot_id').read_text().strip()
            service.node = Mock()
            service.masks = []
            service.original_writers = {'scheduler':('old', 'a'*64)}
            active = dict(LoadState='loaded', ActiveState='active', SubState='running',
                          InvocationID='old', ExecStop='/usr/bin/podman rm', Result='success')
            failed = dict(active, ActiveState='failed', SubState='failed', Result='timeout',
                          MainPID='0', ControlPID='0')
            service.writer_state = Mock(side_effect=[(active,['a'*64])] + [(failed,['a'*64])]*3)
            with self.assertRaisesRegex(ValueError, 'writer stop unconfirmed'):
                service.drain_and_stop()
            with self.assertRaisesRegex(ValueError, 'writer stop unconfirmed'):
                service.verify_partial()
            service.node.system.assert_called_once_with(['stop','nautobot-scheduler.service'], timeout=120)
            service.node.pod.assert_not_called()
            receipt = json.loads((service.root/'stop_scheduler.json').read_text())
            self.assertEqual(receipt['result'], 'timeout')
            self.assertEqual(receipt['containers'], ['a'*64])
