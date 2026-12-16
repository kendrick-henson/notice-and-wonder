#!/usr/bin/env python3
"""Render curated exhibition sections from metadata, preserving explicit groupings."""
import argparse
import json
import re
from pathlib import Path
from html import escape
from responsive_images import attributes

ROOT = Path(__file__).resolve().parents[1]
SLUGS = ("earth", "urban", "moments", "closer-looks")

def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))

def figure(record, style, first=False):
    path = escape(record["path"], quote=True)
    alt = escape(record.get("alt") or f'{record["collection"]} photograph {record["reference"]} — description pending', quote=True)
    loading = 'loading="eager" fetchpriority="high"' if first else 'loading="lazy"'
    sizes = {"opening-photo": "100vw", "closing-photo": "100vw", "solo-photo": "(max-width: 680px) 90vw, (max-width: 1447px) 76vw, 1100px"}.get(style, "(max-width: 680px) 90vw, (max-width: 1600px) 45vw, 720px")
    if record["reference"] in ("035", "069"):
        sizes = "(max-width: 680px) 85vw, (max-width: 1231px) 65vw, 800px"
    attrs = attributes("../../" + record["path"], record["width"], sizes, ROOT / "collections" / record["collection"] / "index.html")
    caption = record.get("caption")
    cap = f"<figcaption>{escape(caption)}</figcaption>" if caption else ""
    return (f'<figure class="{style}"><img class="photo" src="../../{path}" '
            f'width="{record["width"]}" height="{record["height"]}" alt="{alt}" '
            f'{loading} decoding="async"{attrs}>{cap}</figure>')

def build():
    records = load("photography/uploads/manifest.json")
    layouts = load("content/exhibition-layouts.json")
    by_ref = {r["reference"]: r for r in records}
    if len(by_ref) != len(records):
        raise ValueError("Duplicate photo reference")
    if set(layouts) != set(SLUGS):
        raise ValueError("Unexpected collection layouts")
    outputs = {}
    for slug in SLUGS:
        groups = layouts[slug]
        expected = [r["reference"] for r in sorted(
            (r for r in records if r["collection"] == slug), key=lambda r: r["sequence"])]
        actual = [ref for g in groups for ref in g["references"]]
        if actual != expected or len(set(actual)) != len(actual):
            raise ValueError(f"{slug}: layout and manifest order must match exactly")
        if not groups or groups[0]["style"] != "opening-photo" or groups[-1]["style"] != "closing-photo":
            raise ValueError(f"{slug}: opening and closing photographs required")
        parts = []
        for i, group in enumerate(groups):
            style, refs = group["style"], group["references"]
            if style not in ("pair", "opening-photo", "solo-photo", "closing-photo"):
                raise ValueError(f"Unknown layout style: {style}")
            if len(refs) != (2 if style == "pair" else 1):
                raise ValueError(f"Invalid group size: {slug} {refs}")
            for ref in refs:
                rec = by_ref[ref]
                path = (ROOT / rec["path"]).resolve()
                if not path.is_relative_to(ROOT / "photography" / "uploads") or not path.is_file():
                    raise ValueError(f"Missing or invalid photograph: {rec['path']}")
                if not all(isinstance(rec[k], int) and rec[k] > 0 for k in ("width", "height")):
                    raise ValueError(f"Invalid image dimensions: {ref}")
            if style == "pair":
                parts.append('<div class="photo-pair">' + "".join(figure(by_ref[ref], "") for ref in refs) + "</div>")
            else:
                parts.append(figure(by_ref[refs[0]], style, i == 0))
        page = ROOT / "collections" / slug / "index.html"
        original = page.read_text(encoding="utf-8")
        pattern = r'(<section class="photo-exhibition"[^>]*>)[\s\S]*?(</section>)'
        result, count = re.subn(pattern, lambda m: m[1] + "".join(parts) + m[2], original)
        if count != 1:
            raise ValueError(f"Expected one exhibition section: {page}")
        outputs[page] = (original, result)
    return outputs

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check without writing")
    args = parser.parse_args()
    outputs = build()
    changed = [p for p, (old, new) in outputs.items() if old != new]
    if args.check:
        for p in changed:
            print(f"Out of date: {p.relative_to(ROOT)}")
        print(f"Checked {len(outputs)} exhibitions; {len(changed)} require regeneration.")
        return int(bool(changed))
    for p in changed:
        p.write_text(outputs[p][1], encoding="utf-8")
    print(f"Validated {len(outputs)} exhibitions; updated {len(changed)} pages.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
