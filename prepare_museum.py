"""Install the museum supplement into an existing Indian Painting Dataset checkout."""
import argparse
import hashlib
import io
import json
import os
import shutil
import tempfile
from pathlib import Path
from urllib.request import Request, urlopen

from PIL import Image

ROOT = Path(__file__).resolve().parent


def install(folder):
    if not (folder / 'kalighat painting').is_dir():
        raise ValueError("First clone the dataset as described in README.md.")
    manifest = json.loads((ROOT / 'museum/downloads.json').read_text())
    for record in manifest:
        source = ROOT / 'museum' / record['path']
        destination = folder / record['path']
        with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as tmp:
            tmp_path = Path(tmp.name)
        try:
            if source.is_file():
                shutil.copyfile(source, tmp_path)
            else:
                request = Request(record['url'], headers={'User-Agent': 'Kalpavriksha/1.0 educational image explorer'})
                with urlopen(request, timeout=40) as response:
                    raw = response.read()
                if hashlib.sha256(raw).hexdigest() != record['sha256']:
                    raise ValueError(f"Source reproduction changed for {destination.name}. Check its catalogue record.")
                with Image.open(io.BytesIO(raw)) as image:
                    image.convert('RGB').save(tmp_path, format='JPEG', quality=94)
            os.replace(tmp_path, destination)
        finally:
            tmp_path.unlink(missing_ok=True)
    print(f"Installed {len(manifest)} museum records in {folder}.")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dataset', type=Path)
    install(parser.parse_args().dataset)
