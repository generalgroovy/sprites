"""Use the standalone Pixel Forge editor to create an editable elemental atlas."""
import argparse
import io
import json
from pathlib import Path
import zipfile

from playwright.sync_api import sync_playwright


def export(page, out, seed, scale=1):
    """Keep the editor's clip order, timing, compositing and PNG encoder."""
    doc = page.evaluate("""seed => PixelForge.generate('impact', 8,
        {element: 'all', seed, motion: 65})""", seed)
    # Stable IDs make independent exports comparable in source control.
    for i, frame in enumerate(doc['frames']):
        frame['id'] = f'pose{i}'
        frame['cels'] = {f'layer{j}': frame['cels'][layer['id']] for j, layer in enumerate(doc['layers'])}
    for i, layer in enumerate(doc['layers']):
        layer['id'] = f'layer{i}'
    page.evaluate('(doc) => PixelForge.loadProject(doc)', doc)
    data = page.evaluate("""async scale => {
        const {blob} = await PixelForge.export({format: 'sheet', columns: 8, scale});
        return Array.from(new Uint8Array(await blob.arrayBuffer()));
    }""", scale)
    with zipfile.ZipFile(io.BytesIO(bytes(data))) as archive:
        image = archive.read(next(name for name in archive.namelist() if name.endswith('.png')))
        metadata = json.loads(archive.read(next(name for name in archive.namelist() if name.endswith('.json'))))
    metadata['meta']['image'] = 'hex-impact.png'
    out.mkdir(exist_ok=True, parents=True)
    (out / 'hex-impact.png').write_bytes(image)
    (out / 'hex-impact.json').write_bytes((json.dumps(metadata, indent=2) + '\n').encode())
    (out / 'hex-impact.spriteforge.json').write_bytes((json.dumps(doc, indent=2) + '\n').encode())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True, help='Directory for the PNG, metadata and source project')
    parser.add_argument('--chromium', help='Optional local Chromium browser executable')
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--scale', type=int, choices=range(1, 17), default=1)
    args = parser.parse_args()
    if not 0 <= args.seed <= 999999:
        parser.error('Seed must be between 0 and 999999.')
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.chromium)
        try:
            page = browser.new_page()
            page.goto((Path(__file__).resolve().parents[1] / 'index.html').as_uri(), timeout=60000)
            page.wait_for_function('!!window.PixelForge')
            export(page, args.out, args.seed, args.scale)
            print(f'Wrote hex-impact files to {args.out} using Chromium {browser.version}.')
        finally:
            browser.close()
