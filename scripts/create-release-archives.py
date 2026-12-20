"""Create source-only launcher release archives; never include player data."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import zipfile

FORBIDDEN_SUFFIXES = {'.gba', '.agb', '.bin', '.sav', '.srm', '.state', '.replay', '.resource'}
ALLOWED_ROOTS = ('assets', 'payload', 'tools')
ALLOWED_FILES = ('TheSimsBustinAgainLauncher.exe', 'recomplauncher.json', 'SDL2.dll', 'libstdc++-6.dll',
                 'libgcc_s_seh-1.dll', 'libwinpthread-1.dll', 'recipe.json',
                 'TOOLCHAIN-SOURCES.json', 'THIRD_PARTY_NOTICES.md', 'README.txt')


def sha256(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle', required=True, type=Path)
    source_group = parser.add_mutually_exclusive_group(required=True)
    source_group.add_argument('--sources', type=Path)
    source_group.add_argument('--source-zip', type=Path)
    parser.add_argument('--toml-source', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--version', default='v0.1.0-alpha.1')
    args = parser.parse_args()
    if not re.fullmatch(r'v[0-9]+\.[0-9]+\.[0-9]+(?:-[A-Za-z0-9.]+)?', args.version):
        raise ValueError('Invalid release version')
    bundle, output = args.bundle.resolve(), args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((bundle / 'TOOLCHAIN-SOURCES.json').read_text(encoding='utf-8'))
    if any(item.get('status') != 200 for item in manifest['packages']):
        raise ValueError('Some exact dependency sources have not been verified')
    urls = sorted(set(item['source'] for item in manifest['packages']))
    if not args.toml_source.is_file():
        raise ValueError('The toml++ source archive is missing')
    source_names = [url.rsplit('/', 1)[-1] for url in urls]
    source_files = []
    if args.sources:
        source_files = [args.sources.resolve() / name for name in source_names]
        if any(not path.is_file() or path.stat().st_size == 0 for path in source_files):
            raise ValueError('A corresponding toolchain source archive is missing')
    else:
        with zipfile.ZipFile(args.source_zip) as previous:
            expected = {'msys2/' + name for name in source_names}
            expected |= {'tomlplusplus/' + args.toml_source.name, 'TOOLCHAIN-SOURCES.json'}
            if set(previous.namelist()) != expected or previous.testzip() is not None:
                raise ValueError('Existing toolchain source ZIP does not match package inputs')
            with previous.open('tomlplusplus/' + args.toml_source.name) as stream:
                if hashlib.file_digest(stream, 'sha256').hexdigest() != sha256(args.toml_source):
                    raise ValueError('Existing toml++ source does not match pinned source')
    files = [bundle / name for name in ALLOWED_FILES]
    for folder in ALLOWED_ROOTS:
        root = bundle / folder
        if not root.is_dir():
            raise ValueError(f'Missing bundle directory: {root}')
        files.extend(path for path in root.rglob('*') if path.is_file())
    for path in files:
        relative = path.relative_to(bundle)
        if not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(bundle):
            raise ValueError(f'Unsafe or missing input: {relative}')
        if path.suffix.lower() in FORBIDDEN_SUFFIXES or any(part.lower() == 'userdata' for part in relative.parts):
            raise ValueError(f'Private game data in package input: {relative}')
    for name in ('assets/img/title_wordmark.png', 'assets/img/title-clean-background.png'):
        if not (bundle / name).is_file():
            raise ValueError(f'Title design input is missing: {name}')
    player_zip = output / f'TheSimsBustinAgain-{args.version}-Windows-x64.zip'
    sources_zip = output / f'TheSimsBustinAgain-{args.version}-Toolchain-Sources.zip'
    if player_zip.exists() or sources_zip.exists():
        raise ValueError('Refusing to overwrite an existing release archive')
    with zipfile.ZipFile(player_zip, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=6, allowZip64=True) as archive:
        for path in sorted(files):
            archive.write(path, 'TheSimsBustinAgain/' + path.relative_to(bundle).as_posix())
    if args.source_zip:
        shutil.copyfile(args.source_zip, sources_zip)
    else:
        with zipfile.ZipFile(sources_zip, 'x', compression=zipfile.ZIP_STORED, allowZip64=True) as archive:
            for path in source_files:
                archive.write(path, 'msys2/' + path.name)
            archive.write(args.toml_source, 'tomlplusplus/' + args.toml_source.name)
            archive.write(bundle / 'TOOLCHAIN-SOURCES.json', 'TOOLCHAIN-SOURCES.json')
    checksums = output / 'SHA256SUMS.txt'
    checksums.write_text(''.join(f'{sha256(path)}  {path.name}\n' for path in (player_zip, sources_zip)), encoding='utf-8')
    for path in (player_zip, sources_zip, checksums):
        print(f'{path.name}: {path.stat().st_size} bytes')


if __name__ == '__main__':
    main()
