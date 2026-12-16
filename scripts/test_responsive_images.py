#!/usr/bin/env python3
"""Test responsive WebP derivatives without modifying published photographs."""
import io
import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
records = json.loads((ROOT / "photography/uploads/manifest.json").read_text())
totals = {640: 0, 960: 0, 1440: 0}
source_bytes = 0
mismatches = []
for record in records:
    source = ROOT / record["path"]
    source_bytes += source.stat().st_size
    with Image.open(source) as im:
        im.load()
        if im.size != (record["width"], record["height"]):
            mismatches.append((record["reference"], im.size, (record["width"], record["height"])))
        for width in totals:
            if im.width <= width:
                totals[width] += source.stat().st_size
                continue
            height = max(1, round(im.height * width / im.width))
            resized = im.resize((width, height), Image.Resampling.LANCZOS)
            buf = io.BytesIO()
            options = {"quality": 90, "method": 4}
            if im.info.get("icc_profile"):
                options["icc_profile"] = im.info["icc_profile"]
            resized.save(buf, format="WEBP", **options)
            totals[width] += len(buf.getvalue())
print(f"Original: {source_bytes:,} bytes across {len(records)} photographs")
for width, size in totals.items():
    print(f"{width}px: {size:,} bytes ({100 * (1 - size/source_bytes):.1f}% smaller)")
print(f"Dimension mismatches: {len(mismatches)}")
for item in mismatches:
    print(item)
if mismatches:
    raise SystemExit(1)
