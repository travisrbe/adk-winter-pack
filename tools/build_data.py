"""Build the site's data and drawings from the design sources.

    python tools/build_data.py

Reads design/notes/construction-notes.md and the spec keys in design/scripts/draw_pack.py and draw_belt.py, runs
the drawing scripts in --interactive mode, and writes:

    design/drawings/spec-interactive.svg
    design/drawings/hipbelt-interactive.svg
    design/drawings/pattern-interactive.svg
    site/src/data/pack.json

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
    }
    check_clean(data)
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {OUT_JSON.relative_to(ROOT)}: {len(features)} features, {len(parts)} parts, {len(belt)} belt parts, "
          f"{len(pattern['cuts'])} pattern pieces, {len(pattern['marks'])} marks")


if __name__ == "__main__":
    main()
