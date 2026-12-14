"""Build and verify the skill and check the original kit without running its code."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from hashlib import sha256
from tempfile import TemporaryDirectory
import argparse
import json

root = Path(__file__).resolve().parent
name = 'kkd-growth-reactor-skill'
files = ('SKILL.md', 'contract.md', 'data.json')
dest = root / (name + '.zip')


def check(ok, label):
    if not ok:
        raise SystemExit('Mismatch: ' + label)


def verify(path):
    with ZipFile(path) as z:
        check(sorted(z.namelist()) == sorted(name + '/' + f for f in files), 'layout')
        for f in files:
            check(z.read(name + '/' + f) == (root / f).read_bytes(), f)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build', action='store_true', help='rebuild the skill ZIP')
    args = parser.parse_args()
    with ZipFile(root / 'growth-reactor-kit.zip') as kit:
        prefix = 'growth-reactor-kit/'
        check(kit.testzip() is None, 'kit CRC')
        manifest = json.loads(kit.read(prefix + 'manifest.json'))
        for f, info in manifest['files'].items():
            check(sha256(kit.read(prefix + f)).hexdigest() == info['sha256'], f)
        for f in ('workbench.html', 'spec/contract.md', 'spec/data.json'):
            check(kit.read(prefix + f) == (root / Path(f).name).read_bytes(), f)
    data = json.loads((root / 'data.json').read_text(encoding='utf-8'))
    for key, count in manifest['counts'].items():
        check(len(data[key]) == count, key)
    check(('name: ' + name) in (root / 'SKILL.md').read_text(encoding='utf-8').splitlines(), 'name')
    if args.build:
        with TemporaryDirectory(dir=root) as tmp:
            candidate = Path(tmp) / dest.name
            with ZipFile(candidate, 'w', ZIP_DEFLATED) as z:
                for f in files:
                    z.write(root / f, name + '/' + f)
            verify(candidate)
            candidate.replace(dest)
    verify(dest)
    print('OK: kit manifest, workbench, model data and skill package')
