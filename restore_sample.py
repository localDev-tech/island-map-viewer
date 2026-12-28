"""Restore original sample PNGs and manifest from the text-only distribution."""
from pathlib import Path
import base64
import json

root = Path(__file__).resolve().parent
files = json.loads((root / "sample-assets.json").read_text(encoding="utf-8"))
for name, encoded in files.items():
    target = (root / name).resolve()
    if not target.is_relative_to(root):
        raise ValueError("Invalid sample path")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(base64.b64decode(encoded, validate=True))
print(f"Restored {len(files)} sample files.")
