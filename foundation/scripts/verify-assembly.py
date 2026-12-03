#!/usr/bin/env python3
"""Read-only foundation manifest/provenance verification; no deployment or sealing."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import stat
import subprocess
import tarfile


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def member(root, name):
    parts = PurePosixPath(name).parts
    require(parts and not name.startswith('/') and '..' not in parts and str(PurePosixPath(name)) == name, 'unsafe member: ' + name)
    path = root
    for part in parts:
        path = path / part
        require(not path.is_symlink(), 'symlink: ' + name)
    require(path.is_file(), 'missing regular member: ' + name)
    return path


def verify(root, owners, sealed=False):
    root = root.resolve()
    manifest_raw = member(root, 'manifest.json').read_bytes()
    manifest = json.loads(manifest_raw)
    checks = json.loads(member(root, 'assembly-checks.json').read_bytes())
    provenance = checks['provenance']
    require(set(provenance) == set(manifest) - {'assembly-checks.json'}, 'provenance must cover every payload member')
    repositories = {}
    for owner, directory in owners.items():
        directory = Path(directory).resolve()
        top = subprocess.check_output(['git', '-C', str(directory), 'rev-parse', '--show-toplevel'], text=True).strip()
        require(Path(top).resolve() == directory, 'owner must be a repository root')
        tracked = subprocess.check_output(['git', '-C', str(directory), 'ls-files', '-z']).decode().split('\0')
        repositories[owner] = (directory, set(tracked))
    for name, expected in manifest.items():
        path = member(root, name)
        raw = path.read_bytes()
        require(stat.S_IMODE(path.stat().st_mode) == expected['mode'] and len(raw) == expected['size'] and digest(raw) == expected['sha256'], 'manifest mismatch: ' + name)
        if name == 'assembly-checks.json':
            continue
        origin = provenance[name]
        if origin['role'] == 'source':
            directory, tracked = repositories[origin['owner']]
            require(origin['path'] in tracked, 'source must be tracked or staged: ' + name)
            require(digest(member(directory, origin['path']).read_bytes()) == expected['sha256'], 'owner source mismatch: ' + name)
        else:
            require(origin['role'] in ('input', 'record'), 'unknown role: ' + name)
            require(not (expected['mode'] & 0o111) and not raw.startswith(b'#!') and path.suffix.lower() in ('.json', '.md', '.txt', '.pub'), 'code or unsupported data must have source provenance: ' + name)
    coverage = checks['qualification']
    require(coverage and isinstance(coverage, list), 'qualification records required')
    for item in coverage:
        require(item['entrypoint'] in provenance and provenance[item['entrypoint']]['role'] == 'source', 'qualification entrypoint must be bound source')
        require(item['sha256'] == manifest[item['entrypoint']]['sha256'], 'qualification revision mismatch')
        require(item['command'].strip() and item['result'] in ('pass', 'native-pending'), 'explicit qualification result required')
        require(item['evidence'] in manifest, 'qualification evidence must be bound')
    require(isinstance(checks['remaining_native_checks'], list), 'native uncertainty must be explicit')
    require(checks['review_commands'] == 'invocations-only-reviewed', 'review command blocks need explicit human inspection')
    reassessment = checks['reassessment']
    require(reassessment['ledger'] in manifest and reassessment['disposition'].strip(), 'bound ledger and disposition required')
    require(reassessment['unresolved_procedure_defects'] == [], 'unresolved procedure defects block assembly')
    if sealed:
        seal = json.loads(member(root, 'sealing.json').read_bytes())
        require(digest(manifest_raw) == seal['manifest_sha256'], 'manifest seal mismatch')
        archive = member(root, seal['archive'])
        require(digest(archive.read_bytes()) == seal['archive_sha256'], 'archive seal mismatch')
        with tarfile.open(archive) as tar:
            entries = tar.getmembers()
            require(len(entries) == len(manifest) + 1 and {m.name for m in entries} == set(manifest) | {'manifest.json'}, 'archive member mismatch')
            for entry in entries:
                require(entry.isfile(), 'archive non-file')
                raw = tar.extractfile(entry).read()
                expected = manifest.get(entry.name)
                require(raw == manifest_raw if expected is None else digest(raw) == expected['sha256'] and entry.mode == expected['mode'] and len(raw) == expected['size'], 'archive content mismatch')
        prior = root / 'inputs/prior-records.json'
        if prior.exists():
            require('inputs/prior-records.json' in manifest, 'unbound recovery references')
            for reference in json.loads(prior.read_bytes()).values():
                require(digest(Path(reference['path']).read_bytes()) == reference['sha256'], 'recovery reference mismatch')
    return {'verified': True, 'sealed': sealed, 'members': len(manifest), 'target_contact': False}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--owners', type=Path, required=True, help='JSON owner-name to repository-root map')
    parser.add_argument('--sealed', action='store_true')
    args = parser.parse_args()
    print(json.dumps(verify(args.directory, json.loads(args.owners.read_bytes()), args.sealed)))
