# Notice & Wonder

Independent photography project by Kendrick Henson. Phase 1: eight core pages, four curated exhibitions, 91 exhibition photographs. Static HTML and CSS hosted on GitHub Pages; no runtime frameworks or external build dependencies.

## Adding photographs
1. Upload web-sized sRGB exports to photography/inbox/ with original filenames. This repository is public; remove sensitive metadata and keep original masters elsewhere.
2. Ask ChatGPT to review, organize and propose additions. Uploads are not automatically included in exhibitions.
3. After curation approval, optimize and assign unique file references; record actual dimensions, descriptive alt text and known metadata in photography/uploads/manifest.json.
4. Update content/exhibition-layouts.json to match manifest sequence and preserve intentional opening, paired, solo and closing photographs.
5. Run `python3 scripts/build_exhibitions.py` (Python 3.9+) to regenerate exhibition sections, then `python3 scripts/build_exhibitions.py --check`. Review the diff and commit approved changes. GitHub Pages deploys the committed static site.

The generator is opt-in, not a scheduled job or automatic publish action. It updates exhibition sections only; homepage and archive covers are separately curated. content/collections.json is legacy draft metadata and is not a source of truth for live copy.

## Preview and launch
Serve the repository root with `python3 -m http.server 8000`. Review desktop, mobile, keyboard focus, navigation, image quality and performance before publishing. Draft pages retain noindex until launch approval. Keep Phase 2 and Phase 3 features out of the current navigation.

Current audit: all eight core pages' local href/src targets exist and exhibition image sequences match metadata. 65 photographs lack approved descriptive alternative text; 16 WebP files are not referenced by the core pages and are retained pending review. Actual image dimensions, visual accessibility, browser rendering and responsive derivatives require further testing. Do not delete unreferenced photos without review.
