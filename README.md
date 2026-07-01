# RedlineBench — case viewer

A static, browsable viewer for **every task** in the Crosby–micro1
**RedlineBench** contract-redlining benchmark: for each negotiation turn, the
contract the model receives, the attorney model answer (golden), and the grading
rubrics — plus a plain-English methodology.

- **140 tasks · 101 cases · 3 scenarios · 4 turns each.**
- Every page opens in a browser; the model answers are also downloadable as Word
  `.docx` with native tracked changes.
- Light/dark theme + adjustable reading width (controls, top-right).

## Live site

Published via GitHub Pages → see the repository's Pages URL.

## Build

```bash
pip install markdown python-docx lxml
python3 build_site.py          # regenerates the whole site from the benchmark
```

The generator reads the RedlineBench tasks (locally resolved / downloaded from
HuggingFace) and emits `index.html`, `s{1,2,3}.html`, `methodology.html`, and one
folder per input group under `cases/`. Styling lives in `theme_assets.py`.

## Data & license

Content is derived from the **Crosby–micro1 RedlineBench** dataset
([`crosbylegal/RedlineBench`](https://huggingface.co/datasets/crosbylegal/RedlineBench)),
released under **CC-BY-4.0** — synthetic contracts, safe to share. This repository
is an independent, read-only viewer. Site code: MIT.
