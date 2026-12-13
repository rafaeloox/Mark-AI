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
    catalog = json.loads(read('catalog.json'))
    rigs = {}
    for entry in catalog:
        if entry['review'] == 'awaiting-rig':
            continue
        svg = read(entry['asset'])
        digest = base64.b64encode(hashlib.sha256(svg.encode()).digest()).decode()
        if entry['integrity'] != 'sha256-' + digest:
            raise ValueError('Unreviewed SVG digest')
        rigs[entry['id']] = svg
    assets = json.dumps(dict(catalog=catalog, rigs=rigs, spec=json.loads(read('manifest.json')))).replace('<', r'\u003c')
    controller = '\n'.join(line for line in read('review.js').splitlines()
                           if not line.startswith('import '))
    motion = read('motion.mjs').replace('export const profiles', 'const profiles').replace('export function createMotion', 'function createMotion')
    expression = read('expressions.mjs').replace('export const ', 'const ').replace('export function ', 'function ')
    script = (expression + '\n' + motion + '\n' + read('machine.mjs').replace('export function reduce', 'function reduce') +
              '\nconst embedded = ' + assets + ';\nfunction loadCatalog(){ return embedded.catalog; }\n'
              'function loadAssets(entry){ return {spec:embedded.spec,source:embedded.rigs[entry.id]}; }\n' + controller)
    return read('index.html').replace('<link rel="stylesheet" href="review.css">',
                                      '<style>' + read('review.css') + '</style>').replace(
        '<script type="module" src="review.js"></script>', '<script>' + script + '</script>')


if __name__ == '__main__':
    Path(sys.argv[1]).write_text(bundle())

