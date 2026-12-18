"""Generate a concept spec drawing (SVG) of the 45 L winter peak pack."""
import math
import sys
import textwrap
from contextlib import contextmanager

# --interactive: the site's version. Front, side and back views only (no title block, key, spec or 3/4 view), with
# each feature's shapes grouped by feature number (data-f) and by layer (data-layer), callouts tagged for hover.
INTERACTIVE = "--interactive" in sys.argv
_args = [a for a in sys.argv[1:] if not a.startswith("--")]
OUT = _args[0] if _args else "pack_concept.svg"

W, H = 1800, 2494
GROUND = 880
FONT = "Inter, 'DejaVu Sans', Helvetica, Arial, sans-serif"

# palette
PAPER = "#FAF8F5"
INK = "#1F2328"
MUTED = "#6B6F76"
BODY = "#4A4D53"        # black Ultra 200X, drawn as charcoal so black webbing shows
BODY_EDGE = "#1C1D20"
BOTTOM = "#96402F"      # 1000D Cordura, red
WEB = "#262626"         # webbing
ZIP = "#151515"
FLAP = "#2F3135"
GHOST = "#8A8F98"
STAY = "#E4E7EB"
HW = "#80848A"          # hardware (lighter than the body so it reads)

CX_BACK, CX_SIDE, CX_FRONT = 330, 900, 1470
HALF_W = 121            # half width (front/back views)
HALF_D = 88             # half depth (side view)
BODY_TOP = 374
# Roll-top drawn closed but not rolled: full-size body, then each side panel folds out gradually
# (a triangle) up to a flat ~19 in wide top edge that rolls. Top edge ~10 in above the stay tops.
COLLAR_TOP = GROUND - 32 * 22   # top edge, ~32 in
TAPER_BOT = GROUND - 24 * 22    # full 11 x 8 section up to here
EAR = 88                        # each side panel's front half, folded out flat (4 in)
BOTTOM_PANEL_TOP = 836

out = []


def add(s):
    out.append(s)


@contextmanager
def tag(f=None, layer=None, note=None):
    """Group what's drawn inside under feature number f and/or a layer (seams, webbing, hardware, dims), with an
    optional note the site shows on hover (e.g. naming another feature a shared part also serves).
    Only in --interactive; otherwise it adds nothing, so the standard drawing is unchanged."""
    if not INTERACTIVE:
        yield
        return
    esc = lambda t: t.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")
    attrs = ((f' data-f="{f}"' if f is not None else "") + (f' data-layer="{layer}"' if layer else "")
             + (f' data-note="{esc(note)}"' if note else ""))
    add(f"<g{attrs}>")
    yield
    add("</g>")


def bez(p0, p1, p2, p3, t):
    u = 1 - t
    x = u**3 * p0[0] + 3 * u**2 * t * p1[0] + 3 * u * t**2 * p2[0] + t**3 * p3[0]
    y = u**3 * p0[1] + 3 * u**2 * t * p1[1] + 3 * u * t**2 * p2[1] + t**3 * p3[1]
    return x, y


def bez_d(p0, p1, p2, p3, t):
    u = 1 - t
    dx = 3 * u**2 * (p1[0] - p0[0]) + 6 * u * t * (p2[0] - p1[0]) + 3 * t**2 * (p3[0] - p2[0])
    dy = 3 * u**2 * (p1[1] - p0[1]) + 6 * u * t * (p2[1] - p1[1]) + 3 * t**2 * (p3[1] - p2[1])
    n = (dx * dx + dy * dy) ** 0.5 or 1
    return dx / n, dy / n


def text(x, y, s, size=15, weight=400, fill=INK, anchor="start", italic=False):
    st = ' font-style="italic"' if italic else ""
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size}" '
        f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{st}>{s}</text>')


def callout(n, bx, by, anchors):
    if __import__("os").environ.get("CLEAN"):
        return
    if INTERACTIVE:
        add(f'<g class="callout" data-callout="{n}">')
    for ax, ay in anchors:
        add(f'<line x1="{bx:.1f}" y1="{by:.1f}" x2="{ax:.1f}" y2="{ay:.1f}" stroke="{INK}" '
            f'stroke-width="1.3"/>')
        add(f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="3.2" fill="{INK}"/>')
    add(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="15" fill="#FFFFFF" stroke="{INK}" stroke-width="1.8"/>')
    text(bx, by + 5.5, str(n), size=15, weight=700, anchor="middle")
    if INTERACTIVE:
        add("</g>")


def body_front_back(cx, cordura=True):
    x0, x1 = cx - HALF_W, cx + HALF_W
    r = 18
    d = (f"M{x0},{TAPER_BOT} L{x0 - EAR},{COLLAR_TOP} L{x1 + EAR},{COLLAR_TOP} "
         f"L{x1},{TAPER_BOT} L{x1},{GROUND - r} Q{x1},{GROUND} {x1 - r},{GROUND} "
         f"L{x0 + r},{GROUND} Q{x0},{GROUND} {x0},{GROUND - r} Z")
    with tag(17):
        add(f'<path d="{d}" fill="{BODY}" stroke="{BODY_EDGE}" stroke-width="2.5"/>')
    if not cordura:
        with tag(18):
            add(f'<line x1="{x0 + r}" y1="{GROUND - 2.5}" x2="{x1 - r}" y2="{GROUND - 2.5}" stroke="{BOTTOM}" stroke-width="5"/>')
        return
    # Cordura bottom panel, running a few inches up the front
    d2 = (f"M{x0},{BOTTOM_PANEL_TOP} L{x1},{BOTTOM_PANEL_TOP} L{x1},{GROUND - r} Q{x1},{GROUND} {x1 - r},{GROUND} "
          f"L{x0 + r},{GROUND} Q{x0},{GROUND} {x0},{GROUND - r} Z")
    with tag(18):
        add(f'<path d="{d2}" fill="{BOTTOM}" stroke="{BODY_EDGE}" stroke-width="2.5"/>')
    with tag(18, "seams"):
        add(f'<line x1="{x0}" y1="{BOTTOM_PANEL_TOP}" x2="{x1}" y2="{BOTTOM_PANEL_TOP}" stroke="#1d1a19" '
            f'stroke-width="1.5" stroke-dasharray="4 3"/>')


def collar_front_back(cx):
    """Closed, not rolled: each side panel folds out gradually (a triangle) to the stiffened top edge."""
    with tag(1):
        _collar(cx)


def _collar(cx):
    x0, x1 = cx - HALF_W, cx + HALF_W
    for xa, xb in ((x0, x0 - EAR), (x1, x1 + EAR)):
        add(f'<path d="M{xa},{TAPER_BOT} L{xb},{COLLAR_TOP} L{xa},{COLLAR_TOP} Z" '
            f'fill="{BODY_EDGE}" opacity="0.28"/>')
        add(f'<line x1="{xa}" y1="{TAPER_BOT}" x2="{xa}" y2="{COLLAR_TOP}" stroke="{BODY_EDGE}" stroke-width="1.6"/>')
    add(f'<rect x="{x0 - EAR}" y="{COLLAR_TOP}" width="{2 * (HALF_W + EAR)}" height="11" fill="{BODY_EDGE}" opacity="0.7"/>')
    for s_ in (-1, 1):
        ex = cx + s_ * (HALF_W + EAR)
        with tag(layer="webbing"):
            webbing(f"M{ex},{COLLAR_TOP + 6} L{ex + s_ * 14},{COLLAR_TOP + 6}", w=10)
        with tag(layer="hardware"):
            buckle(ex + s_ * 25, COLLAR_TOP + 6, w=22, h=15)


def front_loop(x, y):
    """Front top-strap loop: a short 16 mm webbing piece, both ends box-stitched to the face, the two boxes touching one
    above the other at y; the ~1 in of free webbing between them folds out ~1/2 in from the face as a loop whose
    opening runs side to side. Face-on only the fold's edge shows, at the line where the boxes meet."""
    b = 14
    for y0 in (y - b, y):
        add(f'<rect x="{x - 7}" y="{y0}" width="14" height="{b}" fill="{WEB}" stroke="#000" stroke-width="0.8"/>')
        add(f'<path d="M{x - 5},{y0 + 2} L{x + 5},{y0 + b - 2} M{x + 5},{y0 + 2} L{x - 5},{y0 + b - 2} '
            f'M{x - 5},{y0 + 2} L{x + 5},{y0 + 2} L{x + 5},{y0 + b - 2} L{x - 5},{y0 + b - 2} Z" fill="none" '
            f'stroke="#9A9A9A" stroke-width="0.9"/>')                                         # box-X stitching
    add(f'<rect x="{x - 8}" y="{y + 1}" width="16" height="4" rx="2" fill="#000" opacity="0.4"/>')   # its shadow
    add(f'<rect x="{x - 8}" y="{y - 2.5}" width="16" height="5" rx="2.5" fill="#30333A" stroke="#000" stroke-width="0.8"/>')
    add(f'<line x1="{x - 6}" y1="{y - 1}" x2="{x + 6}" y2="{y - 1}" stroke="#8A8E94" stroke-width="1.2"/>')   # the fold


def seam_loop(x, y):
    """A short 16 mm webbing loop standing ~3/4 in up out of a seam at y, its ends caught in the seam."""
    add(f'<rect x="{x - 7}" y="{y - 17}" width="14" height="17" rx="1" fill="{WEB}" stroke="#000" stroke-width="0.8"/>')
    add(f'<rect x="{x - 8}" y="{y - 2}" width="16" height="4" fill="#141414"/>')


def webbing(d, w=8, color=WEB):
    add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="butt"/>')


METAL, METAL_E, SLOT = "#C9CCD1", "#6E737A", "#2E3135"


def ghook(x, y, w, h, rot=0, mouth=1, part="all", col=None, edge=None):
    """Flat metal G-hook seen face-on, drawn as the hipbelt sheet draws it: a frame w along the webbing and h
    across it, with a middle bar (where its loop wraps) and an outer bar open at the top (its mouth). `mouth` = +1
    puts the outer bar on the right, -1 on the left. part: "frame" (all but the outer bar), "outer", or "all"."""
    t = max(2.2, min(w, h) * 0.16)
    x0, x1, y0, y1 = x - w / 2 + t / 2, x + w / 2 - t / 2, y - h / 2 + t / 2, y + h / 2 - t / 2
    if mouth > 0:
        xg, xo, xm, lip = x1 - w * 0.3, x1, x - w * 0.08, x1 - t * 0.7
        frame = f"M{xg:.1f},{y0:.1f} L{x0:.1f},{y0:.1f} L{x0:.1f},{y1:.1f} L{x1:.1f},{y1:.1f}"
    else:
        xg, xo, xm, lip = x0 + w * 0.3, x0, x + w * 0.08, x0 + t * 0.7
        frame = f"M{xg:.1f},{y0:.1f} L{x1:.1f},{y0:.1f} L{x1:.1f},{y1:.1f} L{x0:.1f},{y1:.1f}"
    frame += f" M{xm:.1f},{y0:.1f} L{xm:.1f},{y1:.1f}"
    outer = f"M{xo:.1f},{y1:.1f} L{xo:.1f},{y0:.1f} L{lip:.1f},{y0:.1f}"
    ds = [frame] if part == "frame" else [outer] if part == "outer" else [frame, outer]
    g = [f'<g transform="rotate({rot} {x:.1f} {y:.1f})" fill="none" stroke-linecap="round" stroke-linejoin="round">']
    for d in ds:
        g.append(f'<path d="{d}" stroke="{edge or METAL_E}" stroke-width="{t + 1.6:.1f}"/>')
        g.append(f'<path d="{d}" stroke="{col or METAL}" stroke-width="{t:.1f}"/>')
    g.append('</g>')
    add("".join(g))


def buckle(x, y, w=22, h=14, rot=0):
    add(f'<rect x="{x - w / 2:.1f}" y="{y - h / 2:.1f}" width="{w}" height="{h}" rx="3.5" fill="{HW}" '
        f'stroke="#111" stroke-width="1.2" transform="rotate({rot} {x:.1f} {y:.1f})"/>')


def zone(f, d, note=None):
    """Interactive only: an invisible region standing for a feature with no shape of its own (e.g. the lip below
    the zip), which the site tints when the feature is highlighted."""
    if INTERACTIVE:
        with tag(f, note=note):
            add(f'<path class="zone" d="{d}"/>')


DIM = INK


def _arrow(x, y, ux, uy, color=None):
    """Small filled arrowhead with its tip at (x, y), pointing along unit (ux, uy)."""
    L, Wd = 9, 3.5
    bx_, by_ = x - ux * L, y - uy * L
    add(f'<path d="M{x:.1f},{y:.1f} L{bx_ - uy * Wd:.1f},{by_ + ux * Wd:.1f} L{bx_ + uy * Wd:.1f},{by_ - ux * Wd:.1f} Z" '
        f'fill="{color or DIM}"/>')


def dim_h(x0, x1, y, label, ext_from=None, above=False, sub=None, color=None):
    """Horizontal dimension from x0 to x1 at y; extension lines up/down from ext_from (a y) when given."""
    if ext_from is not None:
        for x_ in (x0, x1):
            y_a, y_b = sorted((ext_from, y))
            add(f'<line x1="{x_:.1f}" y1="{y_a - 4:.1f}" x2="{x_:.1f}" y2="{y_b + 4:.1f}" stroke="{DIM}" stroke-width="0.8"/>')
    add(f'<line x1="{x0:.1f}" y1="{y:.1f}" x2="{x1:.1f}" y2="{y:.1f}" stroke="{color or DIM}" stroke-width="1.2"/>')
    _arrow(x0, y, -1, 0, color)
    _arrow(x1, y, 1, 0, color)
    ty = y - 8 if above else y + 18
    text((x0 + x1) / 2, ty, label, size=13, weight=600, anchor="middle", fill=color or INK)
    if sub:
        text((x0 + x1) / 2, ty + 16, sub, size=12, fill=MUTED, anchor="middle")


def dim_v(x, y0, y1, label, sub=None, ext_from=None, side=1):
    """Vertical dimension from y0 to y1 at x, label rotated along it, on `side` (+1 right, -1 left)."""
    if ext_from is not None:
        for y_ in (y0, y1):
            x_a, x_b = sorted((ext_from, x))
            add(f'<line x1="{x_a - 4:.1f}" y1="{y_:.1f}" x2="{x_b + 4:.1f}" y2="{y_:.1f}" stroke="{DIM}" stroke-width="0.8"/>')
    add(f'<line x1="{x:.1f}" y1="{y0:.1f}" x2="{x:.1f}" y2="{y1:.1f}" stroke="{DIM}" stroke-width="1.2"/>')
    _arrow(x, min(y0, y1), 0, -1)
    _arrow(x, max(y0, y1), 0, 1)
    my = (y0 + y1) / 2
    tx = x + side * 9
    lab = label + (f"  {sub}" if sub else "")
    add(f'<text x="{tx:.1f}" y="{my:.1f}" font-family="{FONT}" font-size="13" font-weight="600" fill="{INK}" '
        f'text-anchor="middle" transform="rotate(-90 {tx:.1f} {my:.1f})" dy="{4 if side > 0 else 0}">{lab}</text>')


def tab(x, y, side):
    """Small webbing anchor tab protruding from an edge."""
    w = 10
    x0 = x if side > 0 else x - w
    add(f'<rect x="{x0:.1f}" y="{y - 8:.1f}" width="{w}" height="16" rx="2" fill="{WEB}"/>')


# ---------------------------------------------------------------------------
VIEWS_Y0, VIEWS_Y1 = 120, 1000       # the three views, labels included: all the interactive version keeps
if INTERACTIVE:
    add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {VIEWS_Y0} {W} {VIEWS_Y1 - VIEWS_Y0}" class="spec" '
        f'role="img" aria-label="Winter peak pack: back, side and front views">')
else:
    add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">')
# UltraGrid, Dark Chili: the shoulder straps' and hipbelt's outer shells (5 mm double grid, to scale at 22 px/in);
# the sides against you stay black stretch woven
add('<defs><pattern id="chili" width="4.33" height="4.33" patternUnits="userSpaceOnUse"><rect width="4.33" height="4.33" fill="#93402A"/><path d="M0,0.35 H4.33 M0,0.95 H4.33 M0.35,0 V4.33 M0.95,0 V4.33" stroke="#24120D" stroke-width="0.28" fill="none"/></pattern></defs>')
if not INTERACTIVE:           # on the site a <title> would show as a tooltip over the whole drawing
    add(f'<title>Winter peak pack: concept spec drawing</title>')
add(f'<rect width="{W}" height="{H}" fill="{PAPER}"/>')

# title block
if not INTERACTIVE:
    text(60, 64, "Winter Peak Pack: concept spec", size=32, weight=700)
    text(60, 96, "Concept drawing: what each feature is. How it's built is in the construction notes, by item number. "
         "Dashed gray items are carried gear; light dashed lines are hidden internal parts.",
         size=16, fill=MUTED)
    text(W - 60, 64, "Rev CT", size=16, weight=600, fill=MUTED, anchor="end")
    add(f'<line x1="60" y1="118" x2="{W - 60}" y2="118" stroke="#D9D4CC" stroke-width="1.5"/>')

# ground lines
for cx, half in ((CX_BACK, 300), (CX_SIDE, 250), (CX_FRONT, 230)):
    add(f'<line x1="{cx - half}" y1="{GROUND}" x2="{cx + half}" y2="{GROUND}" stroke="#CFC8BE" stroke-width="1.5"/>')

# =========================== BACK VIEW =====================================
cx = CX_BACK
body_front_back(cx, cordura=False)
# exterior back over the body, under the hipbelt (its seams are added after the straps' geometry): Ultra above the
# lumbar seam, brick red Cordura below it, matching the bottom
with tag(15):
    add(f'<rect x="{cx - HALF_W}" y="{GROUND - 23.0 * 22}" width="{2 * HALF_W}" height="{(23.0 - 5.5) * 22}" fill="#53565D"/>')
with tag(18, note="Exterior lumbar panel: the lower part of the double back (15)."):
    add(f'<rect x="{cx - HALF_W}" y="{GROUND - 5.5 * 22}" width="{2 * HALF_W}" height="{5.5 * 22 - 3}" fill="{BOTTOM}"/>')

# hipbelt: one piece, 38 mm webbing riding over its wings, a fixed G-hook near each wing's front edge,
# bare webbing across the front to the buckle (details on the hipbelt sheet)
WING_END = 215                   # 7 in past each edge, drawn partly wrapped
PIV = 3.625 * 22                 # sewn on along a line just outside each stay sleeve, where the wings pivot
EDGE_L = 2.375 * 22              # ...and along its top and bottom edges between the sleeves
_xe = WING_END - 33
with tag(14):
    add(f'<path d="M{cx - HALF_W},{812 - 44} L{cx + HALF_W},{812 - 44} L{cx + _xe},{812 - 33} A33,33 0 0 1 {cx + _xe},{812 + 33} '
        f'L{cx + HALF_W},{812 + 44} L{cx - HALF_W},{812 + 44} L{cx - _xe},{812 + 33} A33,33 0 0 1 {cx - _xe},{812 - 33} Z" '
        f'fill="#3E4147" stroke="{BODY_EDGE}" stroke-width="2"/>')
_bs = 'stroke="#9DA1A8" stroke-width="1.6" stroke-dasharray="5 3"'
with tag(14, "seams"):
    for s in (-1, 1):
        add(f'<line x1="{cx + s * PIV:.1f}" y1="{812 - 44 + 2}" x2="{cx + s * PIV:.1f}" y2="{812 + 44 - 2}" {_bs}/>')
    for y_ in (812 - 44 + 4, 812 + 44 - 4):
        add(f'<line x1="{cx - EDGE_L:.1f}" y1="{y_}" x2="{cx + EDGE_L:.1f}" y2="{y_}" {_bs}/>')
# seen from the harness side, the webbing over the wings and the G-hooks are on the far side of the pads:
# only the bare webbing beyond the wings, out to the buckle, shows
with tag(14, "webbing"):
    for s in (-1, 1):
        x0_, x1_ = sorted((cx + s * (WING_END - 8), cx + s * 262))
        add(f'<rect x="{x0_}" y="801" width="{x1_ - x0_}" height="22" fill="{WEB}"/>')
with tag(14, "hardware"):
    buckle(cx - 262, 812, w=26, h=26)
    buckle(cx + 262, 812, w=26, h=26)
with tag(14):
    text(cx, 866, "buckle in front", size=12, fill="#D9D4CC", anchor="middle", italic=True)

# ghost bottle sleeve on the belt (separate item), on the wing just behind the hook
with tag(14, "items", note="Bottle sleeve, carried on the wing."):
    add(f'<rect x="{cx + 136}" y="796" width="46" height="74" rx="10" fill="none" stroke="{GHOST}" '
        f'stroke-width="2" stroke-dasharray="6 4"/>')
    text(cx + 159, 892, "bottle sleeve (separate)", size=12, fill=GHOST, anchor="middle", italic=True)

# snowshoes edge-on on both sides (crampons out, binding against the pack, toe curving in at the top)
for s_ in (-1, 1):
    xe = cx + s_ * HALF_W                    # pack side face
    TOE, TAIL, CR = 308, 792, 466            # toe, tail, crampon heights (match the side view)
    o = lambda d: xe + s_ * d                # offset outward from the pack side
    inner = (f"M{o(3):.1f},{TAIL} L{o(4):.1f},{TAIL - 60} C{o(16):.1f},{CR + 120} {o(18):.1f},{CR - 70} "
             f"{o(6):.1f},{TOE + 70} C{o(3):.1f},{TOE + 30} {o(-4):.1f},{TOE + 4} {o(-18):.1f},{TOE - 2}")
    outer = (f"M{o(21):.1f},{TAIL} L{o(22):.1f},{TAIL - 60} C{o(34):.1f},{CR + 120} {o(36):.1f},{CR - 70} "
             f"{o(24):.1f},{TOE + 70} C{o(20):.1f},{TOE + 24} {o(8):.1f},{TOE - 6} {o(-18):.1f},{TOE - 12}")
    with tag(9, "items", note="Snowshoe, carried: the side panels are sized for it."):
        add(f'<path d="{inner}" fill="none" stroke="{GHOST}" stroke-width="2" stroke-dasharray="7 4"/>')
        add(f'<path d="{outer}" fill="none" stroke="{GHOST}" stroke-width="2.4" stroke-dasharray="7 4"/>')
        add(f'<line x1="{o(3):.1f}" y1="{TAIL}" x2="{o(21):.1f}" y2="{TAIL}" stroke="{GHOST}" stroke-width="2"/>')
        # toe crampon teeth pointing away from the pack
        for k in range(5):
            ty = CR - 24 + k * 12
            add(f'<path d="M{o(34):.1f},{ty - 4} L{o(48):.1f},{ty} L{o(34):.1f},{ty + 4}" fill="none" stroke="{GHOST}" stroke-width="1.8"/>')
        # compressed binding between the decking and the pack (hidden)
        add(f'<path d="M{o(2):.1f},{CR - 60} C{o(12):.1f},{CR - 54} {o(12):.1f},{CR + 54} {o(2):.1f},{CR + 60}" fill="none" '
            f'stroke="{GHOST}" stroke-width="1.4" stroke-dasharray="3 3"/>')
    # side straps wrapping the frame at toe and tail
    for yy in (418, 682):
        with tag(8, "webbing"):
            add(f'<rect x="{min(o(-2), o(30)):.1f}" y="{yy - 5}" width="32" height="10" fill="{WEB}" opacity="0.85"/>')
with tag(9, "items"):
    text(cx + HALF_W + 60, 560, "snowshoe edge-on", size=12, fill=GHOST, italic=True)
    text(cx + HALF_W + 60, 576, "(crampons out)", size=12, fill=GHOST, italic=True)

# shoulder straps (S-shaped), laid down over the back: each rises from the exterior's strap seam at ~20 in (its
# end sandwiched into that seam), 3 in wide there, tapering to 2 in at the rounded bottom; inner corners of the
# folds 4 in apart; 18 in, straight line, from the fold to the webbing. Same centerline as the pattern.
import math
_SPX = [(76.5, 440), (68.9, 483.3), (129.8, 514.8), (127.6, 585.2), (125.6, 651.2), (99, 737), (116.6, 834)]
TAIL_PX = 0.5 * 22                           # the strap's end, sandwiched into the strap seam
_cl = []
for _seg in ((0, 1, 2, 3), (3, 4, 5, 6)):
    for _i in range(41):
        _q = bez(*[_SPX[_k] for _k in _seg], _i / 40)
        if not _cl or math.dist(_q, _cl[-1]) > 1e-9:
            _cl.append(_q)
_cum = [0.0]
for _i in range(len(_cl) - 1):
    _cum.append(_cum[-1] + math.dist(_cl[_i], _cl[_i + 1]))
_HW0, _HW1 = 1.5 * 22, 1.0 * 22
_SCAP = _cum[-1] - _HW1
_hw = lambda sv: _HW0 + (_HW1 - _HW0) * min(sv, _SCAP) / _SCAP


def _strap_outline():
    """Strap outline for the wearer's-left (+x) strap, x measured from the center line, screen y."""
    c = [(q, sv) for q, sv in zip(_cl, _cum) if sv < _SCAP]
    i = len(c)
    t = (_SCAP - _cum[i - 1]) / (_cum[i] - _cum[i - 1])
    c.append(((_cl[i - 1][0] + (_cl[i][0] - _cl[i - 1][0]) * t, _cl[i - 1][1] + (_cl[i][1] - _cl[i - 1][1]) * t), _SCAP))
    L, R = [], []
    for k, (q, sv) in enumerate(c):
        a, b = c[max(k - 1, 0)][0], c[min(k + 1, len(c) - 1)][0]
        tx, ty = b[0] - a[0], b[1] - a[1]
        n = math.hypot(tx, ty) or 1
        nx, ny = -ty / n, tx / n
        L.append((q[0] + nx * _hw(sv), q[1] + ny * _hw(sv)))
        R.append((q[0] - nx * _hw(sv), q[1] - ny * _hw(sv)))
    (ax, ay), (bx, by) = c[-2][0], c[-1][0]
    n = math.hypot(bx - ax, by - ay)
    tx, ty = (bx - ax) / n, (by - ay) / n
    nx, ny = -ty, tx
    arc = [(bx + _HW1 * (math.cos(th) * nx + math.sin(th) * tx), by + _HW1 * (math.cos(th) * ny + math.sin(th) * ty))
           for th in (math.pi * k / 30 for k in range(1, 30))]
    (ax, ay), (bx, by) = c[0][0], c[1][0]                       # the fold: a slight round over the top
    n = math.hypot(bx - ax, by - ay)
    tx, ty = (bx - ax) / n, (by - ay) / n
    fold = [((R[0][0] + L[0][0]) / 2 + (L[0][0] - R[0][0]) / 2 * math.cos(th) - tx * 5 * math.sin(th),
             (R[0][1] + L[0][1]) / 2 + (L[0][1] - R[0][1]) / 2 * math.cos(th) - ty * 5 * math.sin(th))
            for th in (math.pi - math.pi * k / 16 for k in range(1, 16))]
    return L + arc + R[::-1] + fold, min(L[0][0], R[0][0])


def _strap_at(sv):
    """Centerline point and unit normal at arc length sv (px)."""
    for i in range(len(_cum) - 1):
        if _cum[i] <= sv <= _cum[i + 1]:
            t = (sv - _cum[i]) / (_cum[i + 1] - _cum[i])
            (ax, ay), (bx, by) = _cl[i], _cl[i + 1]
            n = math.hypot(bx - ax, by - ay)
            return (ax + (bx - ax) * t, ay + (by - ay) * t), (-(by - ay) / n, (bx - ax) / n)


_SO, _inner = _strap_outline()
STRAP_SHIFT = 2.0 * 22 - _inner              # inner top corners 2 in each side of center
# exterior back: five pieces, joined to the interior only around its edge, from the bottom seam up to a folded
# top edge just over the stay tops (lifters, grab handle and loops come out of it); the strap seam runs along
# the strap folds, and the lumbar seam (provisional) sits just above the hipbelt
TOP_SEAM_Y = GROUND - 23.0 * 22
LUMB_Y = GROUND - 5.5 * 22
(_fq, _fn) = _strap_at(0.0)
_fc = sorted([(_fq[0] + _fn[0] * _hw(0.0) * k + STRAP_SHIFT, _fq[1] + _fn[1] * _hw(0.0) * k) for k in (-1, 1)])
(_xi, _yi), (_xo, _yo) = _fc
_ye = _yi + (_yo - _yi) * (HALF_W - _xi) / (_xo - _xi)
_seam = 'stroke="#A4A8AE" stroke-width="1.5" stroke-dasharray="5 4" fill="none"'
with tag(15, "seams"):
    add(f'<line x1="{cx - HALF_W}" y1="{TOP_SEAM_Y}" x2="{cx + HALF_W}" y2="{TOP_SEAM_Y}" {_seam}/>')
    add(f'<line x1="{cx - HALF_W}" y1="{LUMB_Y}" x2="{cx + HALF_W}" y2="{LUMB_Y}" {_seam}/>')
_ypk = _yi + (_yo - _yi) * (0 - _xi) / (_xo - _xi)          # the strap seam: A-B carried on to a peak at center
with tag(15, "seams", note="Strap seam: the shoulder straps (12) are sewn into it."):
    add(f'<polyline points="{cx - HALF_W},{_ye:.1f} {cx:.1f},{_ypk:.1f} {cx + HALF_W},{_ye:.1f}" {_seam}/>')

# the straps are drawn pulled forward, toward you, as when worn: foreshortened below the fold. Their lower
# webbing runs down to the bottom corners, behind the hipbelt
Y_FOLD, K_FS = _SPX[0][1], 0.62
fs = lambda y: y if y <= Y_FOLD else Y_FOLD + (y - Y_FOLD) * K_FS
add(f'<defs><clipPath id="abovebelt"><rect x="0" y="0" width="{W}" height="{812 - 44 - 1}"/>'
    f'<rect x="0" y="{812 + 44 + 1}" width="{W}" height="200"/></clipPath></defs>')
straps = []
for s in (-1, 1):
    a0, a1, a2, a3, b1, b2, b3 = [(cx + s * (px_ + STRAP_SHIFT), fs(py_)) for px_, py_ in _SPX]
    straps.append((a0, a1, a2, a3, b1, b2, b3))
    _cx_, _cy_ = cx + s * (HALF_W - 3), GROUND - 41                     # into the strap wedge at the corner seam, behind the belt
    with tag(12, "webbing"):
        add(f'<line x1="{b3[0]:.1f}" y1="{b3[1]:.1f}" x2="{_cx_}" y2="{_cy_}" stroke="#6A6E74" stroke-width="15" '
            f'clip-path="url(#abovebelt)"/>')
        add(f'<line x1="{b3[0]:.1f}" y1="{b3[1]:.1f}" x2="{_cx_}" y2="{_cy_}" stroke="#1A1A1A" stroke-width="12" '
            f'clip-path="url(#abovebelt)"/>')
    with tag(12):                                                       # (its wedge rises toward the wearer, behind the belt)
        d = "M" + " L".join(f"{cx + s * (x_ + STRAP_SHIFT):.1f},{fs(y_):.1f}" for x_, y_ in _SO) + " Z"
        add(f'<path d="{d}" fill="url(#chili)" stroke="#141414" stroke-width="2.5" stroke-linejoin="round"/>')   # outer face
    # webbing loops (daisy) down the strap; the same webbing carries on up off the strap as the load lifter
    pts = [bez(a0, a1, a2, a3, 0.45)] + [bez(a0, a1, a2, a3, t / 10) for t in range(5, 11)] + \
          [bez(a3, b1, b2, b3, t / 10) for t in range(1, 11)]
    dd = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    with tag(12, "webbing", note="Daisy chain: the same piece of webbing carries on up off the strap as the load lifter (11)."):
        add(f'<path d="{dd}" fill="none" stroke="#6A6E74" stroke-width="15" stroke-linejoin="round"/>')   # webbing edges
        add(f'<path d="{dd}" fill="none" stroke="#1A1A1A" stroke-width="12" stroke-linejoin="round"/>')
    ticks = [(a0, a1, a2, a3, t / 10) for t in (6, 8, 10)] + [(a3, b1, b2, b3, t / 10) for t in (2, 4, 6, 8)]
    with tag(12, "seams"):
        for p0, p1, p2, p3, t in ticks:
            x, y = bez(p0, p1, p2, p3, t)
            tx, ty = bez_d(p0, p1, p2, p3, t)
            nx, ny = -ty, tx
            add(f'<line x1="{x - nx * 6:.1f}" y1="{y - ny * 6:.1f}" x2="{x + nx * 6:.1f}" y2="{y + ny * 6:.1f}" '
                f'stroke="#9A9A9A" stroke-width="2.4"/>')                                       # bar tacks
    # load lifter: the daisy webbing leaves the strap at the top of the shoulder, runs up through a buckle on a
    # short webbing loop caught under the exterior's folded top edge, right over the stay top, and comes back down
    # as the pull tail
    lx, ly = bez(a0, a1, a2, a3, 0.45)
    tx_, ty_ = cx + s * 66, TOP_SEAM_Y
    mx, my = lx + (tx_ - lx) * 0.72, ly + (ty_ - ly) * 0.72
    with tag(11, "webbing"):
        add(f'<line x1="{mx:.1f}" y1="{my:.1f}" x2="{tx_}" y2="{ty_}" stroke="#6A6E74" stroke-width="12"/>')     # buckle tab
        add(f'<line x1="{mx:.1f}" y1="{my:.1f}" x2="{tx_}" y2="{ty_}" stroke="#1A1A1A" stroke-width="9"/>')
    _ul = math.hypot(tx_ - lx, ty_ - ly)
    _ux, _uy = (tx_ - lx) / _ul, (ty_ - ly) / _ul
    _px, _py = -_uy * s * 6, _ux * s * 6                                   # pull tail, back down beside it
    with tag(11, "webbing", note="The same piece of webbing as the shoulder strap's daisy chain (12), carried on up off the strap."):
        add(f'<line x1="{lx:.1f}" y1="{ly:.1f}" x2="{mx:.1f}" y2="{my:.1f}" stroke="#6A6E74" stroke-width="15"/>')
        add(f'<line x1="{lx:.1f}" y1="{ly:.1f}" x2="{mx:.1f}" y2="{my:.1f}" stroke="#1A1A1A" stroke-width="12"/>')
        add(f'<line x1="{mx + _px:.1f}" y1="{my + _py:.1f}" x2="{mx + _px - _ux * 24:.1f}" y2="{my + _py - _uy * 24:.1f}" '
            f'stroke="#1A1A1A" stroke-width="10" stroke-linecap="round"/>')
    with tag(11, "hardware"):
        buckle(mx, my, w=18, h=10)
    with tag(11, "webbing"):
        add(f'<rect x="{tx_ - 5}" y="{ty_ - 3}" width="10" height="5" fill="#141414"/>')         # tab into the seam
    _ll = math.hypot(_cx_ - b3[0], _cy_ - b3[1])
    _vx, _vy = (_cx_ - b3[0]) / _ll, (_cy_ - b3[1]) / _ll
    _bkx, _bky = b3[0] + _vx * 12, b3[1] + _vy * 12                      # strap adjuster at the daisy's end
    _tx0, _ty0 = _bkx - s * 9, _bky
    with tag(12, "webbing"):
        add(f'<line x1="{_tx0:.1f}" y1="{_ty0:.1f}" x2="{_tx0 + _vx * 30:.1f}" y2="{_ty0 + _vy * 30:.1f}" stroke="#1A1A1A" '
            f'stroke-width="9" stroke-linecap="round"/>')                     # the lower webbing's pull tail
    with tag(12, "hardware"):
        buckle(_bkx, _bky, w=20, h=10)

# sternum strap
_sy = 578                                    # sternum strap reaches the strap centerlines
_j = next(i for i in range(len(_cl) - 1) if _cl[i][1] <= _sy <= _cl[i + 1][1])
_sx = _cl[_j][0] + (_cl[_j + 1][0] - _cl[_j][0]) * (_sy - _cl[_j][1]) / (_cl[_j + 1][1] - _cl[_j][1]) + STRAP_SHIFT
with tag(12, "webbing"):
    add(f'<rect x="{cx - _sx:.1f}" y="{fs(574):.1f}" width="{2 * _sx:.1f}" height="9" fill="{WEB}"/>')
with tag(12, "hardware"):
    buckle(cx, fs(578) + 4.5, w=28, h=16)

# stays (internal sleeves, hidden line) drawn over the harness so they read: bottom up to just under the top edge,
# where the lifter tabs are caught
_STAY_TOP = GROUND - 22.4 * 22
with tag(10, "hardware"):
    for s in (-1, 1):
        add(f'<line x1="{cx + s * 66}" y1="{_STAY_TOP}" x2="{cx + s * 66}" y2="874" stroke="#141414" '
            f'stroke-width="6" stroke-opacity="0.35"/>')
        add(f'<line x1="{cx + s * 66}" y1="{_STAY_TOP}" x2="{cx + s * 66}" y2="874" stroke="{STAY}" '
            f'stroke-width="3" stroke-dasharray="10 6"/>')

# grab handle between / above shoulder straps
GH = f"M{cx - 42},{TOP_SEAM_Y} C{cx - 44},{TOP_SEAM_Y - 34} {cx + 44},{TOP_SEAM_Y - 34} {cx + 42},{TOP_SEAM_Y}"
with tag(13, "webbing"):
    add(f'<path d="{GH}" fill="none" stroke="#141414" stroke-width="16" stroke-linecap="butt"/>')
    add(f'<path d="{GH}" fill="none" stroke="{WEB}" stroke-width="12" stroke-linecap="butt"/>')
    for s_ in (-1, 1):
        add(f'<rect x="{cx + s_ * 42 - 9}" y="{TOP_SEAM_Y - 3}" width="18" height="5" fill="#141414"/>')

collar_front_back(cx)

# top-strap loops: either side of the grab handle, just outboard of the stay tops, coming up out of the exterior
# back's top edge (ends tucked under its fold and caught by the top seam's two rows)
with tag(2, "webbing"):
    for s_ in (-1, 1):
        _lx = cx + s_ * 88
        add(f'<rect x="{_lx - 7}" y="{TOP_SEAM_Y - 21}" width="14" height="21" rx="1" fill="{WEB}" stroke="#000" '
            f'stroke-width="0.8"/>')                                    # a flat, folded webbing loop
        add(f'<rect x="{_lx - 8}" y="{TOP_SEAM_Y - 2}" width="16" height="4" fill="#141414"/>')        # into the seam

# =========================== SIDE VIEW (wearer's right) =====================
sx = CX_SIDE
fx_edge, bx_edge = sx - HALF_D, sx + HALF_D   # front edge left, back panel right
r = 16
# side view: straight-sided wedge from the full depth at ~24 in to the thin flat top edge,
# matching the side panels folding out gradually (triangles in the front/back views)
FLAT_Y = COLLAR_TOP + 30          # fabric pressed flat from here up: two layers plus the sleeved top edge
_k = 0.08
_fs = (fx_edge + (sx - 2 - fx_edge) * _k, TAPER_BOT - (TAPER_BOT - FLAT_Y) * _k)
_bs = (bx_edge - (bx_edge - sx - 2) * _k, _fs[1])
side_body = (f"M{fx_edge},{GROUND - r} L{fx_edge},{TAPER_BOT + 14} Q{fx_edge},{TAPER_BOT} {_fs[0]:.1f},{_fs[1]:.1f} "
             f"L{sx - 2},{FLAT_Y} L{sx - 2},{COLLAR_TOP} L{sx + 2},{COLLAR_TOP} L{sx + 2},{FLAT_Y} L{_bs[0]:.1f},{_bs[1]:.1f} "
             f"Q{bx_edge},{TAPER_BOT} {bx_edge},{TAPER_BOT + 14} L{bx_edge},{GROUND - r} "
             f"Q{bx_edge},{GROUND} {bx_edge - r},{GROUND} L{fx_edge + r},{GROUND} Q{fx_edge},{GROUND} {fx_edge},{GROUND - r} Z")
with tag(9):
    add(f'<path d="{side_body}" fill="{BODY}" stroke="{BODY_EDGE}" stroke-width="2.5"/>')
side_bottom = (f"M{fx_edge},{BOTTOM_PANEL_TOP} L{bx_edge},{BOTTOM_PANEL_TOP} L{bx_edge},{GROUND - r} "
               f"Q{bx_edge},{GROUND} {bx_edge - r},{GROUND} L{fx_edge + r},{GROUND} Q{fx_edge},{GROUND} {fx_edge},{GROUND - r} Z")
with tag(18):
    add(f'<line x1="{fx_edge + r}" y1="{GROUND - 2.5}" x2="{bx_edge - r}" y2="{GROUND - 2.5}" stroke="{BOTTOM}" stroke-width="5"/>')
    add(f'<path d="M{fx_edge + 3},{BOTTOM_PANEL_TOP} L{fx_edge + 3},{GROUND - r} Q{fx_edge + 3},{GROUND - 3} {fx_edge + r},{GROUND - 3}" fill="none" stroke="{BOTTOM}" stroke-width="6"/>')
with tag(layer="seams"):
    add(f'<line x1="{fx_edge}" y1="{GROUND - 22 * 22}" x2="{bx_edge}" y2="{GROUND - 22 * 22}" {_seam}/>')   # band seam

# side view, front edge: the door stands proud of the front, a little more toward the bottom (its flare), so round
# the U's bottom the zip stands on edge between the door's fold and the front's. The storm flap lies on the door down
# the sides; round the bottom it can't lie flat (a straight strip has no longer outer edge to go round the bend), so
# it turns down and in over the on-edge zip, its fold reaching back to the front below it.
_zc = 19.25 - (36.0 - 2 * 0.125 - math.pi * 4.5) / 2                        # as pattern.py: the U for a 36 in zip
_hy, _cy, _by = GROUND - 19.25 * 22, GROUND - _zc * 22, GROUND - (_zc - 4.5) * 22   # hinge, start of the curve, zip bottom
_P = 0.75 * 22                                                                # how far the door stands proud at the bottom:
                                                                              # the on-edge zip's width, fold to fold
_door = (f"M{fx_edge},{_hy} L{fx_edge - _P * 0.6:.1f},{_cy} Q{fx_edge - _P:.1f},{_cy + 40} {fx_edge - _P:.1f},{_by - 6} "
         f"L{fx_edge - _P + 2:.1f},{_by} L{fx_edge},{_by + 3} Z")
with tag(3):
    add(f'<path d="{_door}" fill="{BODY}" stroke="{BODY_EDGE}" stroke-width="1.5" stroke-linejoin="round"/>')
with tag(3, "hardware"):
    add(f'<line x1="{fx_edge - _P + 2:.1f}" y1="{_by}" x2="{fx_edge}" y2="{_by + 3}" stroke="{ZIP}" stroke-width="3.5"/>')
_flap = (f"M{fx_edge - 1:.1f},{_hy + 6} L{fx_edge - _P * 0.6 - 1.5:.1f},{_cy} Q{fx_edge - _P - 1.5:.1f},{_cy + 40} "
         f"{fx_edge - _P - 1.5:.1f},{_by - 8} C{fx_edge - _P - 3:.1f},{_by + 6} {fx_edge - _P + 2:.1f},{_by + 15} "
         f"{fx_edge - 2:.1f},{_by + 17}")
with tag(5, note="Storm flap, from the side: flat over the zip down the sides; round the bottom, where the door stands "
                 "proud and the zip is on edge, it turns down and in over the zip."):
    add(f'<path d="{_flap}" fill="none" stroke="#24120D" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>')
    add(f'<path d="{_flap}" fill="none" stroke="#93402A" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>')
    text(fx_edge - 38, _by - 34, "storm flap turns", size=12, fill=MUTED, italic=True, anchor="end")
    text(fx_edge - 38, _by - 18, "down over the zip", size=12, fill=MUTED, italic=True, anchor="end")

# stays (dashed, near back panel)
with tag(10, "hardware"):
    add(f'<line x1="{bx_edge - 14}" y1="404" x2="{bx_edge - 14}" y2="874" stroke="{STAY}" '
        f'stroke-width="3" stroke-dasharray="10 6"/>')

# roll-top closed, not rolled (side): the side panel folds out toward the viewer along its centerline
with tag(1):
    add(f'<line x1="{sx}" y1="{TAPER_BOT + 2}" x2="{sx}" y2="{FLAT_Y}" stroke="{BODY_EDGE}" stroke-width="1.4" opacity="0.8"/>')
    add(f'<rect x="{sx - 3.5}" y="{COLLAR_TOP}" width="7" height="11" rx="1.5" fill="{BODY_EDGE}"/>')
with tag(1, "hardware"):
    buckle(sx, COLLAR_TOP + 6, w=20, h=15)
with tag(1):
    text(sx + 40, COLLAR_TOP + 34, "shown closed, not rolled", size=12, fill=MUTED, italic=True)
    text(sx + 40, COLLAR_TOP + 50, "flat top rolls 2-3 times", size=12, fill=MUTED, italic=True)
    text(bx_edge + 12, TAPER_BOT - 60, "side panels fold out", size=12, fill=MUTED, italic=True)
    text(bx_edge + 12, TAPER_BOT - 44, "gradually to the top", size=12, fill=MUTED, italic=True)

# ghost snowshoe on the side panel: women's 22 in x 7.4 in, toe up, tail ~1 in above the bottom
PX = 22.0                      # drawing scale, px per inch
SS_TAIL = GROUND - 4 * PX      # tail ~4 in up, toe ~26 in
SS_TOE = SS_TAIL - 22 * PX     # 374
SS_HW = 7.4 * PX / 2           # 81.4


def shoe_path(inset=0.0):
    hw = SS_HW - inset
    t0, t1 = SS_TOE + inset, SS_TAIL - inset
    L = t1 - t0
    pts_r = (f"C{sx + hw * 0.76:.1f},{t0:.1f} {sx + hw:.1f},{t0 + L * 0.06:.1f} {sx + hw:.1f},{t0 + L * 0.2:.1f} "
             f"L{sx + hw * 0.91:.1f},{t0 + L * 0.68:.1f} "
             f"C{sx + hw * 0.86:.1f},{t0 + L * 0.86:.1f} {sx + hw * 0.80:.1f},{t1 - L * 0.012:.1f} {sx + hw * 0.5:.1f},{t1:.1f} "
             f"L{sx - hw * 0.5:.1f},{t1:.1f} "
             f"C{sx - hw * 0.80:.1f},{t1 - L * 0.012:.1f} {sx - hw * 0.86:.1f},{t0 + L * 0.86:.1f} {sx - hw * 0.91:.1f},{t0 + L * 0.68:.1f} "
             f"L{sx - hw:.1f},{t0 + L * 0.2:.1f} "
             f"C{sx - hw:.1f},{t0 + L * 0.06:.1f} {sx - hw * 0.76:.1f},{t0:.1f} {sx:.1f},{t0:.1f} Z")
    return f"M{sx:.1f},{t0:.1f} " + pts_r


SSC = "#C9CDD3"
_ss = tag(9, "items", note="Women's Lightning Ascent 22, carried crampons out: the side panels are sized for it.")
_ss.__enter__()
add(f'<path d="{shoe_path()}" fill="#FFFFFF" fill-opacity="0.07" stroke="{SSC}" stroke-width="2.4" stroke-dasharray="9 5"/>')
add(f'<path d="{shoe_path(7)}" fill="none" stroke="{SSC}" stroke-width="1.2" stroke-dasharray="4 4" opacity="0.8"/>')
# rivets along the frame
for frac in (0.12, 0.22, 0.32, 0.42, 0.52, 0.62, 0.72, 0.82, 0.92):
    yy = SS_TOE + 22 * PX * frac
    hw_ = SS_HW * (1.0 if frac < 0.2 else (1.0 - (frac - 0.2) / 0.48 * 0.09 if frac < 0.68 else 0.88)) - 12
    for sgn in (-1, 1):
        add(f'<circle cx="{sx + sgn * hw_:.1f}" cy="{yy:.1f}" r="2.2" fill="none" stroke="{SSC}" stroke-width="1.1"/>')
# toe opening under the binding (crampon pivots through it)
add(f'<ellipse cx="{sx}" cy="{SS_TOE + 7.2 * PX:.1f}" rx="34" ry="44" fill="none" stroke="{SSC}" stroke-width="1.4" stroke-dasharray="5 3"/>')
# crampons out: the visible face is the underside; toe crampon at the pivot, binding faces the pack
cy_ = SS_TOE + 7.2 * PX
add(f'<rect x="{sx - 28}" y="{cy_ - 20:.1f}" width="56" height="40" rx="4" fill="none" stroke="{SSC}" stroke-width="2" stroke-dasharray="5 3"/>')
top_t = " ".join(f"L{sx - 28 + 7 * i},{cy_ - 20 - (10 if i % 2 else 0):.1f}" for i in range(1, 9))
bot_t = " ".join(f"L{sx - 28 + 7 * i},{cy_ + 20 + (10 if i % 2 else 0):.1f}" for i in range(1, 9))
add(f'<path d="M{sx - 28},{cy_ - 20:.1f} {top_t}" fill="none" stroke="{SSC}" stroke-width="1.8"/>')
add(f'<path d="M{sx - 28},{cy_ + 20:.1f} {bot_t}" fill="none" stroke="{SSC}" stroke-width="1.8"/>')
text(sx, SS_TAIL - 0.95 * PX, "crampons out", size=12, fill="#E6E2DC", anchor="middle", italic=True)
_ss.__exit__(None, None, None)

# front top-strap and axe loops, edge-on: flat against the front face, standing up out of the band seam
with tag(2, "webbing", note="Edge-on: the front top-strap loops, with the axe shaft loops (19) beside them."):
    add(f'<rect x="{fx_edge - 4}" y="{GROUND - 22.75 * 22:.1f}" width="5" height="{0.75 * 22:.1f}" rx="1.5" fill="{WEB}" '
        f'stroke="#000" stroke-width="0.8"/>')

# snowshoe straps (both alike; compression straps when no snowshoes are on): a short webbing loop, its ends in the
# back-side seam just above and just below the base's end, and ~1 3/4 in forward of it the strap's adjustable gated G-hook (plastic), hooked onto the tab so the strap
# and its hardware come off whole; the strap runs forward across the snowshoe to a flat metal G-hook
# that clips into a daisy chain near the front-side edge, its loops a little loose for gloves. The daisy sews onto the front end of a 16 mm webbing
# base that runs across the side panel, caught in the front and back corner seams. Pull tail hangs down and forward.
for yy in (418, 682):
    _bn = "The lower base's front end is bar-tacked to the belly band's in the front corner seam (20)." if yy == 682 else None
    with tag(8, "webbing", note=_bn):
        add(f'<line x1="{fx_edge}" y1="{yy}" x2="{bx_edge}" y2="{yy}" stroke="#7A7E84" stroke-width="15"/>')   # the base
        add(f'<line x1="{fx_edge}" y1="{yy}" x2="{bx_edge}" y2="{yy}" stroke="#2B2B2B" stroke-width="12"/>')
    tacks = [fx_edge + 4 + 20 * i for i in range(4)]
    with tag(8, "webbing", note="Daisy chain, its loops a little open for gloved clipping: the strap's G-hook clips into it, and its last loop doubles as an anchor "
                                "for shock cords holding trekking poles (7), an umbrella or other gear."):
        add(f'<line x1="{tacks[0] - 3}" y1="{yy}" x2="{tacks[-1] + 3}" y2="{yy}" stroke="#6A6E74" stroke-width="15"/>')
        add(f'<line x1="{tacks[0] - 3}" y1="{yy}" x2="{tacks[-1] + 3}" y2="{yy}" stroke="#1A1A1A" stroke-width="12"/>')
    with tag(8, "seams"):
        for x_ in tacks:                                                # bar tacks between the daisy chain's loops
            add(f'<line x1="{x_}" y1="{yy - 6}" x2="{x_}" y2="{yy + 6}" stroke="#9A9A9A" stroke-width="2.4"/>')
    hx = (tacks[1] + tacks[2]) / 2                                      # the G-hook, in the middle loop
    LLX = bx_edge - 38                                                  # gated G-hook, ~1 3/4 in from the back seam
    with tag(8, "webbing"):
        for sg in (-1, 1):                                                          # the tab: a loop, its ends in the
            add(f'<line x1="{LLX + 4}" y1="{yy + sg * 3}" x2="{bx_edge}" y2="{yy + sg * 16.5}" '   # seam above and below
                f'stroke="#000" stroke-width="12"/>')                                   # the base's end
            add(f'<line x1="{LLX + 4}" y1="{yy + sg * 3}" x2="{bx_edge}" y2="{yy + sg * 16.5}" '
                f'stroke="{WEB}" stroke-width="10.4"/>')
    with tag(8, "hardware"):
        ghook(hx, yy, 18, 19, mouth=-1)
    with tag(8, "webbing"):
        add(f'<rect x="{hx + 1.5}" y="{yy - 5}" width="{LLX - hx - 1.5:.1f}" height="10" rx="2" fill="#111"/>')
        add(f'<path d="M{LLX - 5},{yy + 5} Q{LLX - 12},{yy + 24} {LLX - 30},{yy + 36}" fill="none" stroke="#111" '
            f'stroke-width="9" stroke-linecap="round"/>')                                # pull tail
    with tag(8, "hardware"):
        ghook(LLX, yy, 18, 19, mouth=1, col=HW, edge="#111")                           # hooked onto the tab




# shoulder strap in profile (S)
SE_X, SE_Y = bx_edge + 148, 686                                         # the strap's padded end
_wat = lambda t, o: (bx_edge + (t - o) / math.sqrt(2) * PX, GROUND - (1.0 + (t + o) / math.sqrt(2)) * PX)   # the strap wedge:
WG_L, WG_W0, WG_W1 = 5.5, 1.75, 1.25                                    # t along its fold, o across; as the pattern's
_wa = _wat(WG_W1 / 2, WG_W1 / 2)                                         # the webbing's end, in the back corner seam
_lw = f'M{SE_X},{SE_Y + 4} L{_wa[0]:.1f},{_wa[1]:.1f}'                    # lower webbing, 45 deg up from the seam
sp = (f"M{bx_edge},444 C{bx_edge + 40},402 {bx_edge + 118},392 {bx_edge + 146},462 "
      f"C{bx_edge + 168},522 {bx_edge + 164},616 {SE_X},{SE_Y}")
with tag(12):
    add(f'<path d="{sp}" fill="none" stroke="#141414" stroke-width="18" stroke-linecap="round"/>')
    add(f'<path d="{sp}" fill="none" stroke="url(#chili)" stroke-width="14" stroke-linecap="round"/>')
_ang = math.degrees(math.atan2(_wa[1] - SE_Y, _wa[0] - SE_X))

# load lifter (side view)
lx0, ly0 = bx_edge + 77, 411                                           # leaves the strap at the top of the shoulder
lx1, ly1 = bx_edge - 1, TOP_SEAM_Y                                      # buckle tab at the stay top
with tag(11, "webbing", note="The same piece of webbing as the shoulder strap's daisy chain (12), carried on up off the strap."):
    add(f'<line x1="{lx0}" y1="{ly0}" x2="{lx1}" y2="{ly1}" stroke="{WEB}" stroke-width="7"/>')
    add(f'<line x1="{bx_edge + 22}" y1="{ly1 + 6}" x2="{bx_edge + 34}" y2="{ly1 + 26}" stroke="{WEB}" stroke-width="6" '
        f'stroke-linecap="round"/>')                                        # pull tail
with tag(11, "hardware"):
    buckle(bx_edge + 22, (ly0 + ly1) / 2, w=10, h=16)

# grab handle (side)
_ghy = TOP_SEAM_Y - 5                                                   # at the top edge
with tag(13, "webbing"):
    add(f'<path d="M{bx_edge},{_ghy - 12} C{bx_edge + 12},{_ghy - 14} {bx_edge + 12},{_ghy + 14} {bx_edge},{_ghy + 12}" fill="none" '
        f'stroke="{WEB}" stroke-width="9"/>')

# lower shoulder-strap webbing and its wedge: inside the belt's wing, which wraps the hip outboard of the corner
with tag(12, "webbing"):
    add(f'<path d="{_lw}" stroke="#6A6E74" stroke-width="10" fill="none"/>')
    add(f'<path d="{_lw}" stroke="#1A1A1A" stroke-width="7" fill="none"/>')
with tag(12):
    _wp = [_wat(0, 0), _wat(WG_W0, WG_W0), _wat(WG_L, WG_W1), _wat(WG_L, 0)]
    add(f'<path d="M{" L".join(f"{x_:.1f},{y_:.1f}" for x_, y_ in _wp)} Z" fill="url(#chili)" stroke="{BODY_EDGE}" '
        f'stroke-width="1.5" stroke-linejoin="round"/>')   # strap wedge, its 45 end in the back corner seam
# hipbelt (side) + ghost pouch
with tag(14):
    add(f'<path d="M{bx_edge - 4},{812 - 44} C{bx_edge + 40},{812 - 43} {bx_edge + 76},{812 - 37} {bx_edge + 94},{812 - 33} '
        f'Q{bx_edge + 128},{813} {bx_edge + 94},{812 + 34} C{bx_edge + 76},{812 + 38} {bx_edge + 40},{812 + 44} '
        f'{bx_edge - 4},{812 + 44} Z" fill="url(#chili)" stroke="{BODY_EDGE}" stroke-width="2"/>')   # padded wing, outer face
_bw = f"M{bx_edge + 8},812 C{bx_edge + 50},812 {bx_edge + 120},815 {bx_edge + 152},826"
with tag(14, "hardware"):
    ghook(bx_edge + 92, 815, 24, 40, rot=6, mouth=1, part="frame")          # G-hook body, under the webbing
with tag(14, "webbing"):
    webbing(_bw, w=32, color="#6A6E74")
    webbing(_bw, w=29, color="#1A1A1A")
_ax0, _ax1 = bx_edge + 8, bx_edge + 40                                   # webbing anchor, near the back of the wing
with tag(14, "seams"):
    add(f'<path d="M{_ax0},{812 - 13} L{_ax1},{812 - 13} L{_ax1},{812 + 13} L{_ax0},{812 + 13} Z M{_ax0},{812 - 13} '
        f'L{_ax1},{812 + 13} M{_ax1},{812 - 13} L{_ax0},{812 + 13}" fill="none" stroke="#9A9A9A" stroke-width="1.4"/>')
with tag(14, "hardware"):
    ghook(bx_edge + 92, 815, 24, 40, rot=6, mouth=1, part="outer")          # its outer bar, over the webbing
    buckle(bx_edge + 160, 829, w=22, h=30, rot=12)
with tag(14, "items", note="Bottle sleeve, carried on the wing."):
    add(f'<rect x="{bx_edge + 30}" y="806" width="40" height="66" rx="9" fill="none" stroke="{GHOST}" '
        f'stroke-width="2" stroke-dasharray="6 4"/>')
_sl = math.hypot(_wa[0] - SE_X, _wa[1] - SE_Y)
_svx, _svy = (_wa[0] - SE_X) / _sl, (_wa[1] - SE_Y) / _sl
with tag(12, "webbing"):
    add(f'<line x1="{SE_X + 5:.1f}" y1="{SE_Y + 16:.1f}" x2="{SE_X + 5 + _svx * 30:.1f}" y2="{SE_Y + 16 + _svy * 30:.1f}" '
        f'stroke="#1A1A1A" stroke-width="7" stroke-linecap="round"/>')  # pull tail
with tag(12, "hardware"):
    buckle(SE_X - 3, SE_Y + 12, w=16, h=10, rot=round(_ang - 90))       # strap adjuster at the daisy's end


# =========================== FRONT VIEW =====================================
fx = CX_FRONT
body_front_back(fx)
zone(6, f"M{fx - HALF_W + 3},{792} L{fx + HALF_W - 3},{792} L{fx + HALF_W - 3},{BOTTOM_PANEL_TOP} "
        f"L{fx - HALF_W + 3},{BOTTOM_PANEL_TOP} Z", note="The lip: ~2 in of front below the bottom of the U holds the contents in.")
collar_front_back(fx)
BAND_Y = GROUND - 22 * 22                           # band seam: the top band above, the front and side panels below
with tag(layer="seams", note="Band seam: the front top-strap loops (2) and axe shaft loops (19) stand up out of it."):
    add(f'<line x1="{fx - HALF_W}" y1="{BAND_Y}" x2="{fx + HALF_W}" y2="{BAND_Y}" {_seam}/>')

ZL, ZR, ZT, ZB = fx - 99, fx + 99, GROUND - 19.25 * 22, GROUND - (_zc - 4.5) * 22   # zip from [3 13/16] to [19 1/4]
ZYC = ZB - 99                     # the bottom of the U is one half-circle, 4 1/2 in radius


def u_scr(a, b, top, n=60):
    """U around the zip in screen px: straight sides at fx +/- a from `top` down to ZYC, then one curve b deep."""
    arc = [(fx + a * math.cos(t), ZYC + b * math.sin(t)) for t in (math.pi - math.pi * k / n for k in range(1, n))]
    return [(fx - a, top), (fx - a, ZYC)] + arc + [(fx + a, ZYC), (fx + a, top)]


_ps = lambda pts: " L".join(f"{x_:.1f},{y_:.1f}" for x_, y_ in pts)
zpath = "M" + _ps(u_scr(99, 99, ZT))
# hinge line (no zip across the top)
with tag(4, "seams", note="Hinge seam: the door hinges here, below the roll-top."):
    add(f'<line x1="{ZL}" y1="{ZT}" x2="{ZR}" y2="{ZT}" stroke="{STAY}" stroke-width="2" stroke-dasharray="3 5"/>')
# zipper
with tag(3, "hardware"):
    add(f'<path d="{zpath}" fill="none" stroke="{ZIP}" stroke-width="8"/>')
    add(f'<path d="{zpath}" fill="none" stroke="#5A5A5A" stroke-width="8" stroke-dasharray="2 3"/>')
# storm flap: a folded UltraGrid strip, its rolled edge over the door's fold in the zip seam, its fold 7/8 in past the
# zip line all the way around, Rigilene along the fold. The panel flares 3/8 in toward the bottom and stands proud
# there, so its edge (and the flap) sits that much lower at the bottom.
_PR = 0.375 * 22
_FT = ZT - 0.5 * 22                # the flap's ends: past its tacks, 3/8 above the hinge line
_fo = u_scr(99 + 0.875 * 22, 99 + _PR + 0.875 * 22, _FT)
_fi = u_scr(99 - 0.625 * 22, 99 - 0.625 * 22 + _PR, _FT)
with tag(5, note="Storm flap: a folded strip of UltraGrid with Rigilene along its edge. It lies over the zip down the "
                 "sides and hangs over it where the door stands proud round the bottom; pop it up to reach the zip."):
    add(f'<path d="M{_ps(_fo)} L{_ps(_fi[::-1])} Z" fill="url(#chili)" fill-opacity="0.62"/>')
    add(f'<path d="M{_ps(_fo)}" fill="none" stroke="#24120D" stroke-width="1.6"/>')
with tag(5, "seams"):
    for s in (-1, 1):                 # top ends tacked down above the hinge line, over the zip's tape tails
        add(f'<line x1="{fx + s * 87}" y1="{ZT - 0.375 * 22:.1f}" x2="{fx + s * 116}" y2="{ZT - 0.375 * 22:.1f}" stroke="#9A9A9A" stroke-width="3"/>')
# zip ends / stops at the top of each leg
with tag(4, "hardware", note="The zip's top ends, just below shoulder-strap height."):
    for xx in (ZL, ZR):
        add(f'<rect x="{xx - 6}" y="{ZT - 4}" width="12" height="8" fill="{ZIP}"/>')
# two sliders parked together a little off to one side of the bottom, each with a big glove-friendly pull tab
SLIDERS = []
with tag(3, "hardware", note="Two locking sliders, head to head, with glove-friendly pulls."):
    for th in (24, 34):                       # degrees round the curve from the bottom, toward the viewer's left
        px, py = fx - 99 * math.sin(math.radians(th)), ZYC + 99 * math.cos(math.radians(th))
        SLIDERS.append((px, py))
        add(f'<rect x="{px - 7:.1f}" y="{py - 7:.1f}" width="14" height="14" rx="2" fill="#2E2E2E" stroke="#000" stroke-width="1" '
            f'transform="rotate({th} {px:.1f} {py:.1f})"/>')
        add(f'<g transform="rotate(5 {px:.1f} {py + 5:.1f})">'
            f'<rect x="{px - 5.5:.1f}" y="{py + 4:.1f}" width="11" height="30" rx="4" fill="#2E2E2E" stroke="#000" stroke-width="1"/>'
            f'<rect x="{px - 2:.1f}" y="{py + 22:.1f}" width="4" height="8" rx="2" fill="#6A6A6A"/></g>')

# zip pocket hanging inside the door from the hinge seam (hidden line): ~7 x 4 in, a 6 in zip across its front
# face 3/4 in below the seam, its stops 1/2 in inside the side seams
PK_L, PK_R, PK_T, PK_B = fx - 77, fx + 77, ZT + 2, GROUND - 15.25 * 22
with tag(16):
    add(f'<rect x="{PK_L}" y="{PK_T}" width="{PK_R - PK_L}" height="{PK_B - PK_T:.1f}" rx="4" fill="{STAY}" fill-opacity="0.10" '
        f'stroke="#141414" stroke-width="5" stroke-opacity="0.35"/>')
    add(f'<rect x="{PK_L}" y="{PK_T}" width="{PK_R - PK_L}" height="{PK_B - PK_T:.1f}" rx="4" fill="none" stroke="{STAY}" '
        f'stroke-width="2.2" stroke-dasharray="6 4"/>')
PK_ZY = ZT + 0.75 * 22
with tag(16, "hardware"):
    add(f'<line x1="{PK_L + 11}" y1="{PK_ZY:.1f}" x2="{PK_R - 11}" y2="{PK_ZY:.1f}" stroke="{STAY}" stroke-width="3.5" '
        f'stroke-dasharray="2 2"/>')
    add(f'<rect x="{PK_R - 21}" y="{PK_ZY - 5:.1f}" width="9" height="10" rx="1.5" fill="{STAY}"/>')   # its slider, closed
# belly band (hidden line): across the inside of the front at ~9 in, over the door opening; its ends bar-tacked to
# the lower snowshoe daisy bases' ends in the front corner seams
BB_Y = GROUND - 9 * 22
with tag(20, "webbing", note="Across the inside of the front, its ends bar-tacked to the lower snowshoe-strap bases' (8) in the front corner seams."):
    add(f'<rect x="{fx - HALF_W}" y="{BB_Y - 7}" width="{2 * HALF_W}" height="14" fill="{STAY}" fill-opacity="0.10" '
        f'stroke="#141414" stroke-width="5" stroke-opacity="0.35"/>')
    add(f'<rect x="{fx - HALF_W}" y="{BB_Y - 7}" width="{2 * HALF_W}" height="14" fill="none" stroke="{STAY}" '
        f'stroke-width="2.2" stroke-dasharray="6 4"/>')

# top-strap loops: directly above the zip ends, standing up out of the band seam, their ends caught in it
with tag(2, "webbing"):
    for xx in (ZL, ZR):
        seam_loop(xx, BAND_Y)

# no separate pole anchors: the poles' shock cords clip to the snowshoe daisy chains at the front-side corners
POLE_YS = (418 + 15, 682 + 15)                       # the daisy chains' heights, ~20 and ~8 in up

# ghost pole + shock cord loops on the wearer's left front corner (viewer's right in front view)
gx = fx + HALF_W + 12
# the pole itself is carried gear (items layer); its holders, the shock-cord loops, are feature 7's own parts
with tag(7, "items", note="Trekking pole, carried in the pole holders."):
    add(f'<line x1="{gx}" y1="796" x2="{gx}" y2="160" stroke="{GHOST}" stroke-width="3" stroke-dasharray="9 6"/>')
    add(f'<ellipse cx="{gx}" cy="772" rx="15" ry="5" fill="none" stroke="{GHOST}" stroke-width="2" stroke-dasharray="4 3"/>')
    add(f'<rect x="{gx - 6}" y="150" width="12" height="54" rx="5" fill="none" stroke="{GHOST}" stroke-width="2" stroke-dasharray="4 3"/>')
with tag(7, "webbing", note="Pole holders: shock-cord loops with mini-combo-hooks, clipped to the snowshoe straps' daisy chains (8)."):
    for yy in POLE_YS:
        add(f'<ellipse cx="{gx - 2}" cy="{yy}" rx="11" ry="6" fill="none" stroke="{GHOST}" stroke-width="2" stroke-dasharray="3 2"/>')
with tag(7, "items"):
    text(gx + 14, 138, "pole", size=12, fill=GHOST, italic=True)
    text(gx + 14, 154, "(carried)", size=12, fill=GHOST, italic=True)

# ice ax: loop on the Cordura at front center, shaft loops in the band seam
# 16 mm (5/8 in) webbing, ~5-6 in around; the ends go into the Cordura seam [2] side by side ~1 in apart,
# go in to the raw edges and roll up with its allowances, caught by both rows; the loop hangs down
SEAM_Y = GROUND - 44
AXC = 18                                           # leg centers: 1 in gap + half the 5/8 in width
LP = (f"M{fx - AXC},{SEAM_Y} L{fx - AXC},{SEAM_Y + 20} Q{fx - AXC},{SEAM_Y + 38} {fx},{SEAM_Y + 38} "
      f"Q{fx + AXC},{SEAM_Y + 38} {fx + AXC},{SEAM_Y + 20} L{fx + AXC},{SEAM_Y}")
with tag(19, "webbing", note="Axe loop, its ends caught in the Cordura seam."):
    add(f'<path d="{LP}" fill="none" stroke="#000" stroke-width="16"/>')
    add(f'<path d="{LP}" fill="none" stroke="{WEB}" stroke-width="13"/>')
# shaft anchor: two short 16 mm loops side by side at center, standing up out of the band seam; the shock-cord
# loop larks-heads onto one, crosses the shaft and hooks onto the other (drawn after the ghost axe, over it)
AXS = 11                                            # loop centers, 1/2 in each side of center
with tag(19, "webbing", note="Axe shaft loops, standing up out of the band seam."):
    for s_ in (-1, 1):
        seam_loop(fx + s_ * AXS, BAND_Y)
AT = BAND_Y - 17                                    # the loops' tops
# ghost ax (carried, head down in the loop): classic straight-shaft mountaineering ax, inverted
AXL = "#D4D8DD"
shaft = (f"M{fx - 10},841 L{fx - 8},249 L{fx - 6},235 L{fx + 2},211 L{fx + 7},235 L{fx + 8},249 L{fx + 10},841 Z")   # 75 cm
with tag(19, "items", note="Ice axe, carried head down."):
    add(f'<path d="{shaft}" fill="#FFFFFF" fill-opacity="0.10" stroke="{AXL}" stroke-width="2" stroke-dasharray="7 4"/>')
    add(f'<line x1="{fx - 8}" y1="249" x2="{fx + 8}" y2="249" stroke="{AXL}" stroke-width="1.5" stroke-dasharray="3 2"/>')
teeth = " ".join(f"L{fx - x},{y}" for x, y in ((88, 836), (92, 831), (96, 835), (100, 829), (104, 833),
                                                 (108, 826), (112, 830), (116, 823)))
head = (f"M{fx - 13},840 L{fx - 13},842 L{fx - 58},841 L{fx - 84},838 {teeth} L{fx - 128},818 "
        f"C{fx - 112},838 {fx - 62},858 {fx - 13},860 L{fx + 13},860 L{fx + 104},849 L{fx + 104},838 "
        f"L{fx + 13},843 L{fx + 13},840 Z")
with tag(19, "items", note="Ice axe, carried head down."):
    add(f'<path d="{head}" fill="#FFFFFF" fill-opacity="0.12" stroke="{AXL}" stroke-width="2" stroke-dasharray="6 3"/>')
    add(f'<circle cx="{fx}" cy="851" r="4" fill="none" stroke="{AXL}" stroke-width="1.6"/>')
# the shock-cord loop holding the shaft: larks-headed onto the left loop, across the shaft, hooked onto the right one
_cord = (f"M{fx - AXS},{BAND_Y - 11} C{fx - AXS - 16},{BAND_Y - 13} {fx - 18},{BAND_Y - 27} {fx - 4},{BAND_Y - 26} "
         f"L{fx + 6},{BAND_Y - 25} C{fx + 17},{BAND_Y - 24} {fx + AXS + 6},{BAND_Y - 18} {fx + AXS + 2},{BAND_Y - 11}")
with tag(19, "webbing", note="Shock-cord loop across the shaft, larks-headed onto one shaft loop."):
    add(f'<path d="{_cord}" fill="none" stroke="#111" stroke-width="5" stroke-linecap="round"/>')
    add(f'<path d="{_cord}" fill="none" stroke="#A9ADB3" stroke-width="3" stroke-linecap="round"/>')
    add(f'<path d="M{fx - AXS - 6},{BAND_Y - 13} L{fx - AXS + 6},{BAND_Y - 13} L{fx - AXS + 6},{BAND_Y - 9} '
        f'L{fx - AXS - 6},{BAND_Y - 9} Z" fill="#A9ADB3" stroke="#111" stroke-width="1"/>')             # the larks head
with tag(19, "hardware", note="Mini-combo-hook, round the other shaft loop."):
    add(f'<path d="M{fx + AXS + 3},{BAND_Y - 14} L{fx + AXS - 4},{BAND_Y - 14} Q{fx + AXS - 8},{BAND_Y - 11} '
        f'{fx + AXS - 4},{BAND_Y - 8} L{fx + AXS + 3},{BAND_Y - 8}" fill="none" stroke="#111" stroke-width="4" '
        f'stroke-linecap="round"/>')                                                              # the hook, round the loop
with tag(19, "items"):
    text(fx + 16, 640, "axe (carried)", size=12, fill="#E6E2DC", italic=True)

# side view: ghost ax along the front face, head edge-on at the bottom
with tag(19, "items", note="Ice axe, carried head down, edge-on."):
    add(f'<line x1="{fx_edge - 27}" y1="846" x2="{fx_edge - 27}" y2="213" stroke="{GHOST}" stroke-width="5" '
        f'stroke-dasharray="10 6"/>')
    add(f'<rect x="{fx_edge - 34}" y="842" width="13" height="20" rx="2" fill="none" stroke="{GHOST}" stroke-width="2" '
        f'stroke-dasharray="4 3"/>')

# =========================== DIMENSIONS (interactive only) ==================
if INTERACTIVE:
    with tag(layer="dims"):
        IN = 22
        # front: width below, flat top width above, zip U width on the door
        dim_h(fx - HALF_W, fx + HALF_W, GROUND + 22, "11 in wide", ext_from=GROUND)
        dim_h(fx - HALF_W - EAR, fx + HALF_W + EAR, COLLAR_TOP - 18, "19 in flat top", ext_from=COLLAR_TOP, above=True)
        dim_h(ZL, ZR, GROUND - 14 * IN, "zip U 9 in wide", above=True, color="#F3E7DD")
        # front: feature heights, an ordinate scale off the left edge
        OX = fx - HALF_W - 22
        add(f'<line x1="{OX}" y1="{GROUND}" x2="{OX}" y2="{TAPER_BOT}" stroke="{DIM}" stroke-width="1.2"/>')
        for h_in, lab in ((0, "0"), (2, "2"), (_zc - 4.5, "3 7/8"), (19.25, "19 1/4"), (22, "22"), (24, "24")):
            yy_ = GROUND - h_in * IN
            add(f'<line x1="{OX - 4}" y1="{yy_:.1f}" x2="{fx - HALF_W}" y2="{yy_:.1f}" stroke="{DIM}" stroke-width="0.8"/>')
            text(OX - 7, yy_ + 4, lab, size=12, weight=600, anchor="end")
        text(OX - 7, GROUND + 18, "in", size=12, fill=MUTED, anchor="end")
        # side: depth below, heights (full body, then the part that folds and rolls) beside the harness
        dim_h(fx_edge, bx_edge, GROUND + 22, "8 in deep", ext_from=GROUND)
        HX_ = 1196
        dim_v(HX_, GROUND, TAPER_BOT, "24 in", "full body", ext_from=bx_edge, side=-1)
        dim_v(HX_, TAPER_BOT, COLLAR_TOP, "8 in", "folds, rolls", side=-1)
        add(f'<line x1="{sx + 4}" y1="{COLLAR_TOP}" x2="{HX_ + 4}" y2="{COLLAR_TOP}" stroke="{DIM}" stroke-width="0.8"/>')
        text(HX_ - 6, COLLAR_TOP + 17, "32 in overall", size=13, weight=600, anchor="end")
        # side: snowshoe strap heights
        for h_in in (9, 21):
            yy_ = GROUND - h_in * IN
            text(sx + 6, yy_ - 12 if h_in == 21 else yy_ + 24, f"strap {h_in} in", size=12, fill="#F3E7DD", anchor="middle",
                 italic=True)
        # back: torso, stays
        dim_v(cx + HALF_W + 18, GROUND, GROUND - 22.4 * IN, "stays ~22 in", ext_from=cx + 66, side=1)

# =========================== VIEW LABELS ====================================
for cx_, lab, sub in ((CX_BACK, "BACK", "harness side"),
                      (CX_SIDE, "RIGHT SIDE", "wearer's right; front of pack at left"),
                      (CX_FRONT, "FRONT", "face opposite the shoulder straps")):
    text(cx_, 958, lab, size=18, weight=700, anchor="middle")
    text(cx_, 980, sub, size=13, fill=MUTED, anchor="middle")

# =========================== CALLOUTS =======================================
# front view
callout(1, 1750, 250, [(fx + HALF_W + EAR + 30, COLLAR_TOP + 6)])
callout(4, 1690, 420, [(fx + 70, ZT)])
callout(3, 1690, 560, [(ZR + 2, 580)])
callout(5, 1690, 676, [(ZR + 10, 640), (fx + 5, ZYC + 99 + _PR + 0.875 * 22 - 8)])
callout(6, 1690, 818, [(fx + 60, 824)])
callout(2, 1690, 340, [(ZR + 6, BAND_Y - 9)])
callout(17, 1250, 560, [(fx - 60, 600)])
callout(16, 1250, 460, [(PK_L + 14, PK_B - 14)])
callout(7, 1690, 500, [(fx + HALF_W + 22, POLE_YS[0] + 4), (fx + HALF_W + 22, POLE_YS[1] - 4)])
callout(18, 1250, 860, [(fx - 60, 860)])
callout(19, 1250, 380, [(fx - AXS, BAND_Y - 6)])
callout(19, 1690, 905, [(fx + 14, 848)])
callout(3, 1250, 760, [(SLIDERS[1][0], SLIDERS[1][1] + 22)])
callout(20, 1250, 662, [(fx - HALF_W + 22, BB_Y)])
# side view
callout(8, 730, 560, [(fx_edge + 34, 434), (fx_edge + 34, 698)])
callout(9, 730, 820, [(fx_edge + 24, 790)])
callout(11, 1130, 350, [(bx_edge + 50, (ly0 + ly1) / 2)])
callout(1, 1130, 150, [(sx + 9, COLLAR_TOP + 6)])
# back view
callout(10, 600, 300, [(cx + 66, 430)])
callout(2, 600, 220, [(cx + 88, TOP_SEAM_Y - 14)])
callout(13, 600, 430, [(cx + 32, TOP_SEAM_Y - 17)])
_c12 = bez(*straps[0][3:7], 0.25)
callout(12, 100, round(_c12[1]), [(_c12[0], _c12[1])])
callout(15, 100, 700, [(cx - 30, 720)])
callout(14, 100, 880, [(cx - 180, 832)])

def _write():
    add("</svg>")
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out))
    print("wrote", OUT)


if INTERACTIVE:                 # the site renders the key and spec in HTML, and leaves the 3/4 view out
    _write()
    sys.exit()

# =========================== KEY + SPEC =====================================
KEY_Y = 1030
add(f'<line x1="60" y1="{KEY_Y - 28}" x2="{W - 60}" y2="{KEY_Y - 28}" stroke="#D9D4CC" stroke-width="1.5"/>')
key = [
    (1, "Roll-top closure, ends clipping over the top."),
    (2, "Top-strap loops, front and back, for detachable straps."),
    (3, "Front U-zip with two sliders."),
    (4, "Zip top below the roll-top."),
    (5, "Storm flap over the zip: folded UltraGrid, Rigilene in its edge."),
    (6, "Lip below the zip opening."),
    (7, "Trekking pole carry."),
    (8, "Snowshoe straps; compression straps without snowshoes."),
    (9, "Side panels sized for snowshoes."),
    (10, "Two removable aluminum stays."),
    (11, "Load lifters."),
    (12, "S-shaped shoulder straps with daisy chains; sternum strap."),
    (13, "Grab handle."),
    (14, "Padded one-piece hipbelt with bottle sleeve carry. See the hipbelt sheet."),
    (15, "Double back panel with built-in foam."),
    (16, "Zip pocket hanging inside the door, big enough for a car key fob."),
    (17, "Ultra 200X body, black; Dark Chili UltraGrid strap and hipbelt shells and storm flap."),
    (18, "Brick red Cordura bottom and lumbar panel."),
    (19, "Ice axe carry loop and top anchor."),
    (20, "Belly band inside the front, tying the lower snowshoe straps together across the door."),
]
wrapped = [(n, textwrap.wrap(desc, 40)) for n, desc in key]
heights = [18 * len(l) + 14 for _, l in wrapped]
_n = len(wrapped)                                 # split into three runs with the shortest tallest column
_i, _j = min(((i, j) for i in range(1, _n - 1) for j in range(i + 1, _n)),
             key=lambda ij: max(sum(heights[:ij[0]]), sum(heights[ij[0]:ij[1]]), sum(heights[ij[1]:])))
cols_items = [wrapped[:_i], wrapped[_i:_j], wrapped[_j:]]
KEY_BOTTOM = KEY_Y + max(sum(heights[:_i]), sum(heights[_i:_j]), sum(heights[_j:])) - 32
print("key columns end at", KEY_BOTTOM, "split", _i, _j)
for x0, items in zip((60, 400, 740), cols_items):
    y = KEY_Y
    for n, lines in items:
        add(f'<circle cx="{x0 + 12}" cy="{y - 5}" r="12" fill="#FFFFFF" stroke="{INK}" stroke-width="1.5"/>')
        text(x0 + 12, y, str(n), size=12, weight=700, anchor="middle")
        for i, ln in enumerate(lines):
            text(x0 + 34, y + i * 18, ln, size=14)
        y += 18 * len(lines) + 14

sx0 = 1100
text(sx0, KEY_Y, "SPEC", size=14, weight=700, fill=MUTED)
spec = [
    ("Volume", "~47 L (± 2) by SWD’s formula, packed and rolled"),
    ("Size", "11 x 8 in (38 in around), straight body with no SWD-style taper; ~32 in unrolled, ~25 in tall packed and rolled"),
    ("Torso", "18.5 in"),
    ("Weight", "target under 2 lb empty, all straps on"),
    ("Hardware", "buckles and hooks usable in heavy leather gloves"),
    ("Reference", "loosely based on SWD Long Haul"),
    ("Leave off", "lid, outside pockets, hydration sleeve or port, avalanche pocket, ski carry"),
]
y = KEY_Y + 24
for k, v in spec:
    text(sx0, y, k, size=14, weight=600)
    lines = textwrap.wrap(v, 52)
    for i, ln in enumerate(lines):
        text(sx0 + 88, y + i * 18, ln, size=14)
    y += 18 * len(lines) + 8
print("spec block ends at", y)
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "view34.py"), encoding="utf-8").read())
_write()
