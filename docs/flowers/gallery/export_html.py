"""Generate a network-independent private review from the gallery sources."""
import base64
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent


def read(name):
    return (ROOT / name).read_text()


def bundle():
    svg = read('lotus.svg')
    spec = json.loads(read('manifest.json'))
    digest = base64.b64encode(hashlib.sha256(svg.encode()).digest()).decode()
    if spec['integrity'] != 'sha256-' + digest:
        raise ValueError('Unreviewed SVG digest')
    assets = json.dumps(dict(source=svg, spec=spec)).replace('<', r'\u003c')
    controller = '\n'.join(line for line in read('review.js').splitlines()
                           if not line.startswith('import '))
    script = (read('machine.mjs').replace('export function reduce', 'function reduce') +
              '\nfunction loadAssets() { return ' + assets + '; }\n' + controller)
    return read('index.html').replace('<link rel="stylesheet" href="review.css">',
                                      '<style>' + read('review.css') + '</style>').replace(
        '<script type="module" src="review.js"></script>', '<script>' + script + '</script>')


if __name__ == '__main__':
    Path(sys.argv[1]).write_text(bundle())
