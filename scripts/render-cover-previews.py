"""Install verified, master-encoded films and previews for the portfolio."""
from argparse import ArgumentParser
from pathlib import Path
import hashlib
import os
import shutil
import subprocess
import tempfile
import zipfile

PACKAGE = 'yoocamdoit-films-hq.zip'
SHA256 = '8f06e38b31b7e56a5a5d65179752dfb07daf95f7e571bea6f4f7e2d211801a4c'
FILMS = {'gone-and-again', 'howfar', 'hui-switch', 'rum-summer', 'run-alone', 'victor',
         'run-alone-portrait', 'run-alone-hd', 'commercial-preview', 'personal-preview'}

def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('media', type=Path)
    parser.add_argument('--package', type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        package = args.package or Path(temp) / PACKAGE
        if not args.package:
            subprocess.run(['gh', 'release', 'download', 'portfolio-assets', '--repo',
                            os.environ['GITHUB_REPOSITORY'], '--pattern', PACKAGE,
                            '--output', str(package)], check=True)
        digest = hashlib.sha256()
        with package.open('rb') as stream:
            for data in iter(lambda: stream.read(1024 * 1024), b''):
                digest.update(data)
        if digest.hexdigest() != SHA256:
            raise ValueError('Unexpected video archive checksum')
        with zipfile.ZipFile(package) as source:
            names = {name + '.mp4' for name in FILMS}
            if set(source.namelist()) != names or len(source.infolist()) != len(names):
                raise ValueError('Unexpected video list')
            args.media.mkdir(parents=True, exist_ok=True)
            for name in sorted(names):
                with source.open(name) as src, (args.media / name).open('wb') as dst:
                    shutil.copyfileobj(src, dst, 1024 * 1024)
                print(name, (args.media / name).stat().st_size)

if __name__ == '__main__':
    main()
