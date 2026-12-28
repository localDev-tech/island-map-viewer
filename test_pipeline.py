import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw
from map_pipeline import export, validate


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.image = self.root / 'map.png'
        self.annotation = self.root / 'annotations.json'
        self.out = self.root / 'tiles'
        art = Image.new('RGB', (137, 93), '#4a7355')
        ImageDraw.Draw(art).line((0,46,136,46), fill='#c5a777', width=9)
        art.save(self.image)
        self.annotation.write_text(json.dumps({'width':137,'height':93,
            'streets':[[[0,42],[136,42],[136,50],[0,50]]],
            'water':[[[0,0],[136,0],[136,15],[0,15]]],
            'buildings':[[[57,20],[72,20],[72,35],[57,35]]]}), encoding='utf-8')

    def tearDown(self):
        self.temp.cleanup()

    def test_partial_tiles_and_shared_pixels(self):
        manifest = export(self.image, self.annotation, self.out, 32, 3)
        self.assertEqual(validate(self.out, self.image, self.annotation), 15)
        left, right = manifest['tiles'][:2]
        self.assertEqual(left['bounds'][2] - right['bounds'][0], 6)
        for layer in ('art','streets','water','buildings'):
            with Image.open(self.out / left['files'][layer]['path']) as a, Image.open(self.out / right['files'][layer]['path']) as b:
                self.assertEqual(a.crop((a.width-6,0,a.width,a.height)).tobytes(), b.crop((0,0,6,b.height)).tobytes())

    def test_detects_modified_tile(self):
        manifest = export(self.image, self.annotation, self.out, 32, 2)
        (self.out / manifest['tiles'][0]['files']['art']['path']).write_bytes(b'corrupt')
        with self.assertRaises(ValueError):
            validate(self.out, self.image, self.annotation)

    def test_rejects_nonempty_output(self):
        export(self.image, self.annotation, self.out, 32, 2)
        with self.assertRaises(ValueError):
            export(self.image, self.annotation, self.out, 32, 2)

    def test_rejects_out_of_bounds_annotation(self):
        self.annotation.write_text(json.dumps({'width':137,'height':93,'water':[[[0,0],[200,0],[0,10]]]}))
        with self.assertRaises(ValueError):
            export(self.image, self.annotation, self.out, 32, 2)


if __name__ == '__main__':
    unittest.main()
