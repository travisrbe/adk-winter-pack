"""Build the site's data and drawings from the design sources.

    python tools/build_data.py

Reads design/notes/construction-notes.md, design/notes/sewing-order.md and the spec keys in design/scripts/draw_pack.py and draw_belt.py, runs
the drawing scripts in --interactive mode, and writes:

    design/drawings/spec-interactive.svg
    design/drawings/hipbelt-interactive.svg
    design/drawings/pattern-interactive.svg
    site/src/data/pack.json

The sewing order goes into pack.json as "sew": its steps in their groups, each with the features and pattern
pieces it works on (STEP_LINKS below, kept by hand), and the calls left to be made at the machine.

pattern.py's interactive run also writes the cut list, placement marks and page sections as JSON; that goes into
pack.json as "pattern".

Buy links and store names are left out of the site; a brand name stays only where it names a specific part
(see VENDORS and BRANDS below). The build fails if a link or a store name gets through.
"""
import ast
import json
import re
import subprocess
import sys
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
DESIGN = ROOT / "design"
NOTES = DESIGN / "notes" / "construction-notes.md"
SEWING = DESIGN / "notes" / "sewing-order.md"
OUT_JSON = ROOT / "site" / "src" / "data" / "pack.json"

# Stores: dropped with any parenthetical that names them, e.g. "(YaHoGa 2-pack, Amazon)".
VENDORS = ["Zoro", "Etsy", "Amazon", "Ripstop by the Roll", "Mozet Supplies", "Rockywoods", "YaHoGa"]
# Brands that make the part what it is: named in front of the part instead of as a store in parentheses.
BRAND_REWRITES = {
    "Magic Twist buckle (Dutchware)": "Dutchware Magic Twist buckle",
    "Mini-combo-hook (Dutchware)": "Dutchware Mini-combo-hook",
}
# Sections of the materials list left off the site.
SKIP_ROWS = ["210D nylon pack cloth (prototype)"]


def clean(text: str) -> str:
    """Drop markdown links (keeping their text), then store names, and move a brand in front of its part."""
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    for old, new in BRAND_REWRITES.items():
        text = text.replace(old, new)
    text = re.sub(r"\s*\(([^()]*)\)", lambda m: "" if any(v in m.group(1) for v in VENDORS) else m.group(0), text)
    return text.replace("\\~", "~")


def check_clean(obj, where="pack.json"):
    blob = json.dumps(obj, ensure_ascii=False)
    bad = [v for v in VENDORS if v in blob] + (["a link"] if re.search(r"https?://", blob) else [])
    if bad:
        sys.exit(f"build_data: {', '.join(bad)} would be published in {where}")


def py_list(script: Path, name: str = "key") -> list:
    """A `name = [(n, "text"), ...]` list from a drawing script, read without running it."""
    tree = ast.parse(script.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == name for t in node.targets):
            return ast.literal_eval(node.value)
    sys.exit(f"build_data: no {name} list in {script}")


def md(text: str) -> str:
    return markdown.markdown(clean(text).strip())


def parse_notes():
    src = NOTES.read_text(encoding="utf-8")
    body, _, materials = src.partition("## Materials and hardware")

    features, group = [], None
    for block in re.split(r"\n(?=##+ )", body):
        head, _, rest = block.partition("\n")
        if m := re.match(r"## (.+?) \(items? [\d-]+\)", head):
            group = m.group(1)
        elif m := re.match(r"### (\d+)\. (.+)", head):
            features.append({"id": int(m.group(1)), "name": m.group(2).strip(), "group": group,
                             "noteHtml": md(rest)})

    parts, sections = [], []
    intro, *chunks = re.split(r"\n### ", materials)
    for chunk in chunks:
        title, _, rest = chunk.partition("\n")
        rows = [ln for ln in rest.splitlines() if ln.startswith("|")][2:]          # skip header and rule
        lead = "\n".join(ln for ln in rest.splitlines() if ln.strip() and not ln.startswith("|"))
        sections.append({"id": slug(title), "name": title.strip(), "note": clean(lead) or None,
                         "accessory": title.strip() == "Accessories"})
        for row in rows:
            name, qty, for_ = [c.strip() for c in row.strip("|").split("|")]
            if name in SKIP_ROWS:
                continue
            ids = sorted({int(n) for grp in re.findall(r"\(([\d,\s]+)\)", for_) for n in re.findall(r"\d+", grp)})
            use = re.sub(r"\s*\([\d,\s]+\)", "", for_).strip()
            parts.append({"id": slug(f"{title}-{name}")[:60], "section": slug(title), "name": clean(name),
                          "qty": clean(qty), "use": clean(use), "features": ids})
    return features, parts, sections, md(intro)


# Each sewing step's features (spec numbers) and pattern pieces (cut-list ids). The order doc holds only the
# sequence, so these are kept here; the build checks every step has an entry and every id exists.
STEP_LINKS = {
    1: ([12], ["strap", "strap_backing", "strap_pad"]),
    2: ([14], ["hipbelt", "belt_lining", "belt_center_pad", "belt_wing_pad"]),
    3: ([8, 11, 13, 2, 19, 12, 10], ["wedge"]),
    4: ([8, 7], []),
    5: ([5], ["storm_flap"]),
    6: ([16], ["door_pocket"]),
    7: ([3], ["front"]),
    8: ([3, 5], ["storm_flap", "door"]),
    9: ([4, 16], ["door", "front", "door_pocket"]),
    10: ([5], ["storm_flap"]),
    11: ([5], ["storm_flap"]),
    12: ([18, 19, 6], ["front", "bottom"]),
    13: ([9, 8, 20, 18], ["side", "front", "bottom"]),
    14: ([1], ["top_band", "roll_sleeve"]),
    15: ([2, 19, 1], ["top_band", "side", "front"]),
    16: ([12, 15], ["upper_back", "main_back", "strap"]),
    17: ([18, 15], ["main_back", "lumbar"]),
    18: ([14], ["hipbelt", "lumbar"]),
    19: ([1], ["roll_sleeve"]),
    20: ([10], ["inner_back"]),
    21: ([18, 15, 10], ["bottom", "lumbar", "inner_back"]),
    22: ([15], ["back_foam"]),
    23: ([11, 13, 2, 10], ["upper_back", "inner_back"]),
    24: ([8, 12, 9], ["side", "upper_back", "main_back", "lumbar", "inner_back", "wedge", "strap_backer"]),
    25: ([8, 12, 9], ["side", "upper_back", "main_back", "lumbar", "inner_back", "wedge", "strap_backer"]),
    26: ([9, 18], ["side", "bottom"]),
    27: ([1], ["roll_sleeve", "inner_back", "top_band"]),
    28: ([1], ["roll_sleeve"]),
    29: ([8, 12, 11, 7, 19, 14], []),
}


def inline(text: str) -> str:
    """One line of markdown as inline HTML (no wrapping <p>)."""
    html = md(text)
    return re.sub(r"^<p>(.*)</p>$", r"\1", html, flags=re.S)


def parse_sewing(feature_ids: set, cut_ids: set) -> dict:
    src = SEWING.read_text(encoding="utf-8")
    head, *blocks = re.split(r"\n## ", src)
    intro = [ln for ln in head.splitlines()[1:] if ln.strip() and not re.match(r"^[A-Z][a-z]{2} \d+, \d{4}$", ln)]
    groups, before, calls = [], "", []
    for block in blocks:
        title, _, rest = block.partition("\n")
        title = title.strip()
        if title == "Before sewing":
            before = inline(rest.strip())
        elif title.startswith("Calls made at the machine"):
            for m in re.finditer(r"^- \*\*(.+?) \(step (\d+)\):\*\* (.+)$", rest, re.M):
                calls.append({"step": int(m.group(2)), "title": m.group(1), "html": inline(m.group(3))})
        else:
            steps = []
            for m in re.finditer(r"^(\d+)\. (.+?)\n((?:   +- .+\n?)*)", rest + "\n", re.M):
                n = int(m.group(1))
                sub = [inline(x) for x in re.findall(r"^ +- (.+)$", m.group(3), re.M)]
                feats, pieces = STEP_LINKS.get(n, (None, None))
                if feats is None:
                    sys.exit(f"build_data: sewing step {n} has no STEP_LINKS entry")
                if bad := [f for f in feats if f not in feature_ids] + [p for p in pieces if p not in cut_ids]:
                    sys.exit(f"build_data: sewing step {n} links unknown {bad}")
                # "**Title.** lead": a short title (what the step is), then any lead text; the sub-list holds its actions
                t = re.match(r"\*\*(.+?)\*\*\s*(.*)$", m.group(2))
                st_title, lead = (inline(t.group(1).rstrip(".")), inline(t.group(2)) if t.group(2) else "") if t else (None, inline(m.group(2)))
                steps.append({"n": n, "title": st_title, "html": lead, "sub": sub, "features": feats, "pieces": pieces})
            groups.append({"name": re.sub(r"\s*\(.*\)$", "", title), "note": (re.search(r"\((.*)\)$", title) or [None, None])[1],
                           "steps": steps})
    ns = [s["n"] for g in groups for s in g["steps"]]
    if ns != list(range(1, len(ns) + 1)) or sorted(STEP_LINKS) != ns:
        sys.exit(f"build_data: sewing steps {ns} are out of order or STEP_LINKS disagrees")
    if bad := [c["step"] for c in calls if c["step"] not in ns]:
        sys.exit(f"build_data: machine calls name missing steps {bad}")
    return {"introHtml": inline(" ".join(intro)), "beforeHtml": before, "groups": groups, "calls": calls}


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def render(script: str, out: str):
    subprocess.run([sys.executable, str(DESIGN / "scripts" / script), "--interactive", str(DESIGN / "drawings" / out)],
                   check=True, stdout=subprocess.DEVNULL)


def main():
    render("draw_pack.py", "spec-interactive.svg")
    render("draw_belt.py", "hipbelt-interactive.svg")
    render("pattern.py", "pattern-interactive.svg")
    pj = DESIGN / "drawings" / "pattern-interactive.json"
    pattern = json.loads(pj.read_text(encoding="utf-8"))
    pj.unlink()

    features, parts, sections, parts_intro = parse_notes()
    spec = dict(py_list(DESIGN / "scripts" / "draw_pack.py"))
    belt = py_list(DESIGN / "scripts" / "draw_belt.py")
    belt_labels = dict(py_list(DESIGN / "scripts" / "draw_belt.py", "labels"))
    if sorted(belt_labels) != [n for n, _ in belt]:
        sys.exit("build_data: draw_belt.py's labels and key items disagree")
    for f in features:
        f["spec"] = clean(spec[f["id"]])
        f["parts"] = [p["id"] for p in parts if f["id"] in p["features"]]
    if sorted(spec) != [f["id"] for f in features]:
        sys.exit(f"build_data: spec key {sorted(spec)} and notes {[f['id'] for f in features]} disagree")

    data = {
        "features": features,
        "belt": [{"id": f"14{'abcdefg'[n - 1]}", "label": clean(belt_labels[n]), "spec": clean(t)} for n, t in belt],
        "parts": parts,
        "sections": sections,
        "partsIntroHtml": parts_intro,
        "pattern": pattern,
        "sew": parse_sewing({f["id"] for f in features}, {c["id"] for c in pattern["cuts"]}),
    }
    check_clean(data)
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {OUT_JSON.relative_to(ROOT)}: {len(features)} features, {len(parts)} parts, {len(belt)} belt parts, "
          f"{len(pattern['cuts'])} pattern pieces, {len(pattern['marks'])} marks, "
          f"{sum(len(g['steps']) for g in data['sew']['groups'])} sewing steps")


if __name__ == "__main__":
    main()
