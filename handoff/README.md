# Winter Peak Pack

A winter daypack for snowshoe peak bagging: an 11 × 8 in roll-top body in Challenge Ultra 200X with a U-zip front door, a Cordura bottom, removable aluminum stays, S-shaped shoulder straps, a one-piece hipbelt, and snowshoe straps that double as compression straps.

This repository holds the complete design: drawings, a reference pattern, construction notes, a materials list, prototyping notes and the sewing order.

## What's here

| Folder | Contents |
| --- | --- |
| `drawings/` | `spec.svg` (four views and the numbered feature key), `pattern.svg` (pieces, placement marks, cut list, cut layouts), `hipbelt.svg` (hipbelt sheet) |
| `notes/` | `construction-notes.md` (how each numbered feature is built, plus materials and hardware with buy links), `prototyping-notes.md`, `sewing-order.md`, `design-baseline.md` (general soft-goods practices drawn from this design) |
| `scripts/` | The Python scripts that generate the three drawings. Python 3, no extra packages. |

## Regenerating the drawings

```sh
python3 scripts/draw_pack.py drawings/spec.svg      # reads view34.py from the same folder
python3 scripts/pattern.py   drawings/pattern.svg
python3 scripts/draw_belt.py drawings/hipbelt.svg
```

Current revisions: spec Rev CT, pattern Rev BB, hipbelt Rev K.

## License

To be decided.
