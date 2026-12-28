# Island Map Viewer

An offline-first exporter and interactive viewer for aligned map artwork and street, water and building masks. The sample artwork and annotations were created for this project.

## Try it

The live viewer is at https://island-map-viewer.shady-book-7932.chatgpt.site/

For an offline preview, download `portable-viewer.html` and open it in a browser. Drag to pan, use the zoom controls, and toggle tile boundaries and layers.

## Run the exporter on Windows

```powershell
python restore_sample.py
python -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
& .\.venv\Scripts\python.exe -m unittest -v
& .\.venv\Scripts\python.exe map_pipeline.py validate --image example-map.png --annotations example-annotations.json --out demo-tiles
& .\.venv\Scripts\python.exe -m http.server 8767 --bind 127.0.0.1
```

Open http://127.0.0.1:8767/viewer.html. The restoration script reconstructs the included sample PNG files from `sample-assets.json`. For your own authorized image and reviewed polygons, use the export and validate commands in the exporter documentation.

## Scope and limitations

The sample viewer is 512 × 512 pixels. A separate local stress test validated an 8192 × 8192 synthetic export of 256 tiles. The masks are illustrative and require review before gameplay use. This project does not integrate with the E2 World renderer or prove that the live game is seamless. A renderer crossing test at a district boundary remains necessary.

See `EXPORTER.md` for coordinate conventions, export commands and integration notes.
