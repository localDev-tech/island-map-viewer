# Island map exporter

An offline tool for turning one authorized map illustration and reviewed polygons into aligned artwork and semantic masks. It does not generate art, infer correct labels, or modify E2 World.

## Run on Windows

```powershell
cd "$HOME\Documents\ChatGPT\Crypto\island-map-pipeline"
python -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
& .\.venv\Scripts\python.exe -m unittest -v
```

Export your own image and annotations into an empty directory, then validate the result using the same inputs.

```powershell
& .\.venv\Scripts\python.exe map_pipeline.py export --image example-map.png --annotations example-annotations.json --out my-tiles --tile-size 128 --gutter 2
& .\.venv\Scripts\python.exe map_pipeline.py validate --image example-map.png --annotations example-annotations.json --out my-tiles
```

The sample polygons illustrate the format and are approximate. Review and replace them before using the masks for gameplay. For an 8192-pixel image, use the same command with your image and reviewed annotations, and `--tile-size 512`.

The included example is original procedural art with authored polygons. For your own map, review every polygon before using it for gameplay. To view the included export, run `python -m http.server 8767 --bind 127.0.0.1` from this folder and open `http://127.0.0.1:8767/viewer.html`. The viewer loads `demo-tiles`; export to that folder when preparing a new viewer copy. The optional `stress_test.py` exercises an 8192 × 8192 synthetic export in a temporary directory.

## Coordinates and integration

Annotations specify the coordinate-space width and height and lists of polygons for streets, water and buildings. Coordinates start at the top left. Each point must lie inside that space. The exporter scales all layers into the image's pixel coordinates and rasterizes before cropping, preserving alignment across tiles. Masks are grayscale PNGs with 255 inside each polygon and 0 outside. Independent layers can overlap, so review intersections and water crossings.

`manifest.json` records the world dimensions, tile origins, core crop rectangles, gutter bounds and SHA-256 hashes. Bounds and crop rectangles use left, top, right, bottom with exclusive right/bottom edges. Render only each core at its world origin. The surrounding gutter can be used for texture sampling. Validate checks each tile and mask against the shared source pixels and verifies the hashes. Partial edge tiles are supported.

For a game integration, review collision rules, texture sampling, level of detail, streaming and renderer coordinate transforms in the actual engine. Run a visual crossing test at multiple zoom levels. An exported map alone does not prove the live game is seamless. Only use artwork you have permission to use.
