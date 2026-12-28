"""Exercise 8192px export on enlarged original sample art in a temporary folder."""
import time
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image
from map_pipeline import export, validate

root = Path(__file__).resolve().parent
start = time.monotonic()
with TemporaryDirectory(prefix='island-8k-test-') as temp:
    folder = Path(temp)
    with Image.open(root / 'example-map.png') as original:
        original.resize((8192,8192), Image.Resampling.NEAREST).save(folder / 'test-8k.png')
    export(folder / 'test-8k.png', root / 'example-annotations.json', folder / 'tiles', 512, 2)
    count = validate(folder / 'tiles', folder / 'test-8k.png', root / 'example-annotations.json')
    assert count == 256
    print(f'PASS: 8192 × 8192 synthetic test, {count} tiles, {time.monotonic()-start:.1f}s')
