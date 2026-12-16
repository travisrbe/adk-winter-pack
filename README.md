# Winter Peak Pack

A winter daypack for snowshoe peak bagging: an 11 × 8 in roll-top body in Challenge Ultra 200X with a U-zip front door, a Cordura bottom, removable aluminum stays, S-shaped shoulder straps, a one-piece hipbelt, and snowshoe straps that double as compression straps.

This repository holds the design and the site that presents it.

| Folder | Contents |
| --- | --- |
| `design/` | The design: `scripts/` generate `drawings/` (spec, pattern, hipbelt, and the sewing steps' detail drawings in `drawings/details/`); `notes/` are the master copies of the construction notes, sewing order, prototyping notes and design baseline. |
| `site/` | The static site (Vite + TypeScript), published to GitHub Pages. |
| `tools/build_data.py` | Builds the site's data (`site/src/data/pack.json`) and interactive drawings from `design/`. |
| `handoff/` | The design as first handed over, kept as the starting point. |

## Drawings

Drawings are generated, never hand-edited: change a script, then regenerate. The scripts reproduce the committed SVGs byte for byte, which CI checks.

```sh
python -m venv .venv && .venv/bin/pip install -r design/requirements.txt   # Windows: .venv\Scripts\pip
python design/scripts/draw_pack.py design/drawings/spec.svg       # reads view34.py from the same folder
python design/scripts/pattern.py   design/drawings/pattern.svg
python design/scripts/draw_belt.py design/drawings/hipbelt.svg
python design/scripts/draw_details.py design/drawings/details   # one step-NN.svg per sewing step drawn
```

`draw_pack.py` and `draw_belt.py` also take `--interactive`, which writes the site's version: the views only, with each feature's shapes tagged by feature number and layer.

Current revisions: spec Rev CT, pattern Rev BC, hipbelt Rev M.

## Site

```sh
cd site
npm install
npm run data    # after changing anything in design/: regenerates pack.json and the interactive drawings
npm run dev
```

Pushing to `main` builds and deploys the site (`.github/workflows/pages.yml`); in the repository's Pages settings, set the source to GitHub Actions.

## License

To be decided.
