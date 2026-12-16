"""Create responsive derivatives and add browser image selection to approved pages."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WIDTHS = (640, 960, 1440)
PAGES = ["index.html", "collections/index.html", "about/index.html"] + [
    f"collections/{slug}/index.html" for slug in ("earth", "urban", "moments", "closer-looks")
]

def derivative(path, width):
    return path.with_name(f"{path.stem}-{width}w.webp")

def attributes(src, width, sizes, page):
    source = (page.parent / src).resolve()
    candidates = []
    for w in WIDTHS:
        if w < width and derivative(source, w).is_file():
            relative = src.rsplit("/", 1)[0] + "/" + derivative(source, w).name
            candidates.append(f"{relative} {w}w")
    if not candidates:
        return ""
    candidates.append(f"{src} {width}w")
    return f' srcset="{", ".join(candidates)}" sizes="{sizes}"'

def main():
    from PIL import Image
    records = json.loads((ROOT / "photography/uploads/manifest.json").read_text())
    for record in records:
        source = ROOT / record["path"]
        with Image.open(source) as im:
            im.load()
            if im.size != (record["width"], record["height"]):
                raise ValueError(f"Dimension mismatch: {source}")
            for w in WIDTHS:
                if w >= im.width:
                    continue
                target = derivative(source, w)
                resized = im.resize((w, max(1, round(im.height*w/im.width))), Image.Resampling.LANCZOS)
                opts = {"quality": 90, "method": 4}
                if im.info.get("icc_profile"):
                    opts["icc_profile"] = im.info["icc_profile"]
                resized.save(target, format="WEBP", **opts)
    for name in PAGES:
        page = ROOT / name
        html = page.read_text(encoding="utf-8")
        def update(match):
            tag = match[0]
            src = re.search(r'src="([^"]+)"', tag)[1]
            width = int(re.search(r'width="(\d+)"', tag)[1])
            if "hero-photo" in tag:
                sizes = "100vw"
            elif "cover-photo" in tag:
                sizes = "(max-width: 680px) 90vw, (max-width: 1600px) 45vw, 720px"
            elif "about-portrait" in tag:
                sizes = "(max-width: 680px) 90vw, 50vw"
            else:
                # Exhibition markup is generated separately with precise group sizes.
                return tag
            tag = re.sub(r' (?:srcset|sizes)="[^"]*"', "", tag)
            return tag[:-1] + attributes(src, width, sizes, page) + ">"
        page.write_text(re.sub(r"<img\b[^>]*>", update, html), encoding="utf-8")
    print(f"Generated responsive derivatives for {len(records)} approved images.")

if __name__ == "__main__":
    main()
