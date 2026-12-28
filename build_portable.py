"""Build a self-contained offline viewer from the included sample export."""
from pathlib import Path
import base64
import json

root = Path(__file__).resolve().parent
tiles = root / "demo-tiles"
manifest = json.loads((tiles / "manifest.json").read_text(encoding="utf-8"))
assets = {}
for tile in manifest["tiles"]:
    for item in tile["files"].values():
        name = item["path"]
        assets[name] = "data:image/png;base64," + base64.b64encode((tiles / name).read_bytes()).decode("ascii")
html = (root / "viewer.html").read_text(encoding="utf-8")
js = (root / "viewer.js").read_text(encoding="utf-8")
js = js.replace("img.src='demo-tiles/'+encodeURIComponent(job.key);", "img.src=ASSETS[job.key];")
js = js.replace("fetch('demo-tiles/manifest.json').then(r=>{if(!r.ok)throw Error('Export demo-tiles first');return r.json();})", "Promise.resolve(MANIFEST)")
html = html.replace('<script src="viewer.js"></script>', "<script>const MANIFEST=" + json.dumps(manifest) + ";const ASSETS=" + json.dumps(assets) + ";\n" + js + "\n</script>")
target = root / "portable-viewer.html"
target.write_text(html, encoding="utf-8")
print(target)
