"""Audit all reachable Git history before a source-only publication.

No ROM/BIOS is read. This rejects private paths, binary content and common
credential signatures; it does not establish ownership or detect every secret.
Only finding paths/rule names are printed, never matching credential values.
"""
import argparse
import hashlib
from collections import defaultdict
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
# Owner explicitly requested publishing this supplied README cover (2026-12-09).
# Match both path and exact bytes; no general artwork/binary exemption.
PUBLIC_ARTWORK = {
    'assets/branding/bustin-again.png': 'd1d07b5db05224cde61e2b34c454b812e9fb7a717d0c00c1e8d92377a73fffb8',
    'docs/screenshots/launcher.png': '84424c60aa4db4130b9d0df75e876e667589f4697ac36027057294bbdd3d6ef3',
    'docs/screenshots/title-screen.png': '289befa300e1d18c5219c205903cf951ae545ebe515c0a6b7c56a0fa9863670c',
    'docs/screenshots/farm-gameplay.jpg': '864f038df137c13da3256ad96ee3121abc00e894d335d6c746aefb36a8995d9f',
    'docs/screenshots/barn-gameplay.jpg': 'c20252a945abb08627f2c05f4ca0c690bafb924c50b143757b737a130a3b603c',
    'docs/screenshots/launcher-current.jpg': '70afa41a8e03536249d6f5f585ababdb86033473dbbb5ed8757b751828d921f3',
}
FORBIDDEN = {'.gba', '.agb', '.bin', '.sav', '.srm', '.state', '.replay', '.resource',
             '.exe', '.dll', '.obj', '.o', '.a', '.lib', '.pdb', '.png', '.jpg',
             '.jpeg', '.bmp', '.tga', '.ico', '.zip', '.7z', '.pem', '.key', '.pyc'}
PRIVATE_ROOTS = {'rom', 'bios', 'out', 'userdata', 'generated', 'build', 'external'}
SECRET_RULES = {
    'private key': re.compile(rb'-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----'),
    'GitHub token': re.compile(rb'\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})\b'),
    'AWS access key': re.compile(rb'\b(?:AKIA|ASIA)[A-Z0-9]{16}\b'),
    'Discord token': re.compile(rb'\bmfa\.[A-Za-z0-9_-]{80,}\b'),
}


def path_issue(name):
    if name in PUBLIC_ARTWORK:
        return None
    path = Path(name)
    root = path.parts[0].lower()
    if path.suffix.lower() in FORBIDDEN:
        return 'private/binary extension'
    if root in PRIVATE_ROOTS or root.startswith('build-'):
        return 'private/generated directory'
    if path.name == '.env' or (path.name.startswith('.env.') and path.name != '.env.example'):
        return 'environment file'
    if re.fullmatch(r'(?:bios_)?recompiled(?:_\d+)?\.cpp', path.name):
        return 'generated game/firmware source'
    return None


def content_issues(content, name=None):
    if name in PUBLIC_ARTWORK:
        return [] if hashlib.sha256(content).hexdigest() == PUBLIC_ARTWORK[name] else ['unapproved artwork bytes']
    findings = []
    if len(content) > 2 * 1024 * 1024:
        findings.append('unexpectedly large source blob')
    try:
        content.decode('utf-8-sig')
    except UnicodeDecodeError:
        findings.append('non-UTF8 binary content')
    if b'\0' in content:
        findings.append('NUL/binary content')
    for label, pattern in SECRET_RULES.items():
        if pattern.search(content):
            findings.append(label)
    return findings


def git(*args):
    return subprocess.check_output(['git', '-C', str(ROOT), *args])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ref', action='append', help='Extra fetched refs to include')
    args = parser.parse_args()
    commits = git('rev-list', '--all', *(args.ref or [])).splitlines()
    objects = defaultdict(set)
    findings = set()
    for commit in commits:
        for item in git('ls-tree', '-rz', '--full-tree', commit.decode()).split(b'\0'):
            if not item:
                continue
            metadata, raw_name = item.split(b'\t', 1)
            mode, kind, oid = metadata.split()
            name = raw_name.decode('utf-8')
            issue = path_issue(name)
            if issue:
                findings.add((name, issue))
            if kind != b'blob' or mode not in (b'100644', b'100755'):
                findings.add((name, 'nonregular source entry'))
            else:
                objects[oid.decode()].add(name)
    # One cat-file process; no shell interpolation or decoded binary output.
    result = subprocess.run(['git', '-C', str(ROOT), 'cat-file', '--batch'],
                            input=('\n'.join(objects) + '\n').encode(),
                            stdout=subprocess.PIPE, check=True)
    cursor = 0
    for oid, names in objects.items():
        end = result.stdout.index(b'\n', cursor)
        header = result.stdout[cursor:end].split()
        if header[0].decode() != oid or header[1] != b'blob':
            raise RuntimeError('Unexpected Git object response')
        size = int(header[2])
        content = result.stdout[end + 1:end + 1 + size]
        cursor = end + 2 + size
        for name in names:
            for issue in content_issues(content, name):
                findings.add((name, issue))
    for name, issue in sorted(findings):
        print(f'REJECT: {name}: {issue}')
    print(f'Audited {len(commits)} commits, {len(objects)} unique source blobs; {len(findings)} findings')
    return bool(findings)


if __name__ == '__main__':
    sys.exit(main())
