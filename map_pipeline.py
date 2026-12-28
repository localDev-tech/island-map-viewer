"""Export aligned artwork and semantic masks from one annotated map."""
import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw

LAYERS = ('streets', 'water', 'buildings')


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def masks_for(size, annotations):
    width, height = size
    aw, ah = annotations['width'], annotations['height']
    if aw <= 0 or ah <= 0:
        raise ValueError('Annotation dimensions must be positive')
    masks = {}
    for layer in LAYERS:
        mask = Image.new('L', size, 0)
        draw = ImageDraw.Draw(mask)
        for polygon in annotations.get(layer, []):
            if len(polygon) < 3:
                raise ValueError(f'{layer} polygon needs three points')
            points = []
            for x, y in polygon:
                if not (0 <= x < aw and 0 <= y < ah):
                    raise ValueError(f'{layer} point outside annotation bounds')
                points.append((round(x * (width-1) / max(1, aw-1)),
                               round(y * (height-1) / max(1, ah-1))))
            draw.polygon(points, fill=255)
        masks[layer] = mask
    return masks


def export(image_path, annotation_path, output, tile_size=512, gutter=2):
    if tile_size < 1 or not 0 <= gutter < tile_size:
        raise ValueError('Invalid tile size or gutter')
    output = Path(output)
    if output.exists() and any(output.iterdir()):
        raise ValueError('Output directory must be empty')
    output.mkdir(parents=True, exist_ok=True)
    annotation = json.loads(Path(annotation_path).read_text(encoding='utf-8'))
    with Image.open(image_path) as source:
        image = source.convert('RGB')
    width, height = image.size
    masks = masks_for(image.size, annotation)
    tiles = []
    for y in range(0, height, tile_size):
        for x in range(0, width, tile_size):
            right, bottom = min(x+tile_size, width), min(y+tile_size, height)
            box = (max(0, x-gutter), max(0, y-gutter), min(width, right+gutter), min(height, bottom+gutter))
            stem = f'{x//tile_size}_{y//tile_size}'
            files = {}
            for name, layer in {'art': image, **masks}.items():
                filename = f'{stem}_{name}.png'
                layer.crop(box).save(output / filename)
                files[name] = {'path': filename, 'sha256': digest(output / filename)}
            tiles.append({'x': x, 'y': y, 'width': right-x, 'height': bottom-y,
                          'bounds': list(box), 'core': [x-box[0], y-box[1], right-box[0], bottom-box[1]],
                          'files': files})
    manifest = {'version': 1, 'width': width, 'height': height, 'tileSize': tile_size,
                'gutter': gutter, 'sourceSha256': digest(Path(image_path)),
                'annotationsSha256': digest(Path(annotation_path)), 'tiles': tiles}
    (output / 'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    return manifest


def validate(output, image_path, annotation_path):
    output = Path(output)
    manifest = json.loads((output / 'manifest.json').read_text(encoding='utf-8'))
    if digest(Path(image_path)) != manifest['sourceSha256'] or digest(Path(annotation_path)) != manifest['annotationsSha256']:
        raise ValueError('Source or annotations changed')
    with Image.open(image_path) as source:
        art = source.convert('RGB')
    masks = masks_for(art.size, json.loads(Path(annotation_path).read_text(encoding='utf-8')))
    if art.size != (manifest['width'], manifest['height']):
        raise ValueError('Wrong world dimensions')
    size = manifest['tileSize']
    expected = {(x,y) for y in range(0, art.height, size) for x in range(0, art.width, size)}
    actual = [(t['x'], t['y']) for t in manifest['tiles']]
    if len(actual) != len(expected) or set(actual) != expected:
        raise ValueError('Missing or duplicate tiles')
    for tile in manifest['tiles']:
        x,y = tile['x'], tile['y']
        right,bottom = min(x+size,art.width),min(y+size,art.height)
        g = manifest['gutter']
        box = (max(0,x-g),max(0,y-g),min(art.width,right+g),min(art.height,bottom+g))
        if list(box) != tile['bounds'] or tile['core'] != [x-box[0],y-box[1],right-box[0],bottom-box[1]] or (tile['width'],tile['height']) != (right-x,bottom-y):
            raise ValueError('Incorrect tile coordinates')
        for name, source in {'art': art, **masks}.items():
            info = tile['files'][name]
            path = output / info['path']
            if path.parent != output or digest(path) != info['sha256']:
                raise ValueError('Tile hash mismatch')
            with Image.open(path) as part:
                expected_part = source.crop(box)
                if part.mode != expected_part.mode or part.size != expected_part.size or part.tobytes() != expected_part.tobytes():
                    raise ValueError('Tile differs from shared world pixels')
    return len(actual)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['export','validate'])
    parser.add_argument('--image', required=True, type=Path)
    parser.add_argument('--annotations', required=True, type=Path)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--tile-size', type=int, default=512)
    parser.add_argument('--gutter', type=int, default=2)
    args = parser.parse_args()
    if args.action == 'export':
        print('Exported', len(export(args.image,args.annotations,args.out,args.tile_size,args.gutter)['tiles']), 'tiles')
    else:
        print('Validated', validate(args.out,args.image,args.annotations), 'tiles')
