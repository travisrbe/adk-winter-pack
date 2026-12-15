"""Hipbelt sheet for the winter peak pack: plan view, G-hook close-up, key. Writes an SVG."""
import math
import sys
import textwrap
from contextlib import contextmanager

# --interactive: the site's version. Plan view and G-hook close-up only (no title block, key or spec), parts tagged
# 14a-14g (the key's items 1-7, so they don't clash with the pack's feature numbers) and by layer.
INTERACTIVE = "--interactive" in sys.argv
_args = [a for a in sys.argv[1:] if not a.startswith("--")]
OUT = _args[0] if _args else "belt.svg"
W, H = 1800, 1760
FONT = "Inter, 'DejaVu Sans', Helvetica, Arial, sans-serif"
PAPER, INK, MUTED = "#FAF8F5", "#1F2328", "#6B6F76"
BODY, BODY_EDGE, BOTTOM = "#4A4D53", "#1C1D20", "#96402F"
PAD = "#3E4147"            # wing shell
WEB = "#262626"
TAB = "#151515"
GHOST = "#8A8F98"
HW = "#9A9EA4"             # metal
STITCH = "#B9BDC3"

out = []


def add(s):
    out.append(s)


def part(n):
    """The site's label for key item n: 14a-14g."""
    return f"14{'abcdefg'[n - 1]}"


@contextmanager
def tag(n=None, layer=None, note=None):
    """Group what's drawn inside under key item n (as 14a-14g) and/or a layer. Only in --interactive."""
    if not INTERACTIVE:
        yield
        return
    esc = lambda t: t.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")
    add("<g" + (f' data-f="{part(n)}"' if n else "") + (f' data-layer="{layer}"' if layer else "")
        + (f' data-note="{esc(note)}"' if note else "") + ">")
    yield
    add("</g>")


def text(x, y, s, size=15, weight=400, fill=INK, anchor="start", italic=False, rot=None):
    st = ' font-style="italic"' if italic else ""
    tr = f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot is not None else ""
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
        f'fill="{fill}" text-anchor="{anchor}"{st}{tr}>{s}</text>')


def callout(n, bx, by, anchors):
    if INTERACTIVE:
        add(f'<g class="callout" data-callout="{part(n)}">')
    for ax, ay in anchors:
        add(f'<line x1="{bx:.1f}" y1="{by:.1f}" x2="{ax:.1f}" y2="{ay:.1f}" stroke="{INK}" stroke-width="1.3"/>')
        add(f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="3.2" fill="{INK}"/>')
    add(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="15" fill="#FFFFFF" stroke="{INK}" stroke-width="1.8"/>')
    if INTERACTIVE:
        add(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="17" fill="#FFFFFF" stroke="{INK}" stroke-width="1.8"/>')
        text(bx, by + 4.5, part(n), size=12, weight=700, anchor="middle")
        add("</g>")
    else:
        text(bx, by + 5.5, str(n), size=15, weight=700, anchor="middle")


def box_x(x0, y0, x1, y1, color=STITCH, w=1.4):
    add(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" fill="none" stroke="{color}" '
        f'stroke-width="{w}" stroke-dasharray="3 2"/>')
    add(f'<path d="M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f} M{x0:.1f},{y1:.1f} L{x1:.1f},{y0:.1f}" stroke="{color}" '
        f'stroke-width="{w}" stroke-dasharray="3 2"/>')


# G-hook for 38 mm webbing, in mm: u along the belt from the hook's inboard edge, v down from its top edge.
# Ladder body: inboard bar 0-4, slot 4-9, middle bar 9-13, slot 13-18, spine 18-22; hook slot 22-29; outer bar
# 29-35. Slots run v 5-45. The opening is at the top of the hook slot, between the spine and the hook's tip (u 22-26).
GH_W, GH_H = 35.0, 50.0
_GH_OUT = [(2, 0), (22, 0), (22, 45), (29, 45), (29, 5), (26, 5), (26, 0), (33, 0), (35, 2), (35, 48), (33, 50),
           (2, 50), (0, 48), (0, 2)]
_GH_SLOTS = [((4, 5), (9, 45)), ((13, 5), (18, 45))]


def gh_xy(xi, yc, k, sgn, u, v):
    return xi + sgn * u * k, yc + (v - GH_H / 2) * k


def g_hook(xi, yc, k, sgn=1):
    """Flat G-hook seen face on, inboard edge at xi, extending outboard in direction sgn (the left one is the same
    part turned over). k = px per mm."""
    P = lambda u, v: "{:.1f},{:.1f}".format(*gh_xy(xi, yc, k, sgn, u, v))
    d = "M" + " L".join(P(u, v) for u, v in _GH_OUT) + " Z"
    for (u0, v0), (u1, v1) in _GH_SLOTS:
        d += f" M{P(u0, v0)} L{P(u1, v0)} L{P(u1, v1)} L{P(u0, v1)} Z"
    add(f'<path d="{d}" fill="{HW}" fill-rule="evenodd" stroke="#2A2C30" stroke-width="1.4" stroke-linejoin="round"/>')


def gh_rect(xi, yc, k, sgn, u0, v0, u1, v1, **kw):
    (xa, ya), (xb, yb) = gh_xy(xi, yc, k, sgn, u0, v0), gh_xy(xi, yc, k, sgn, u1, v1)
    attrs = " ".join(f'{a.replace("_", "-")}="{b}"' for a, b in kw.items())
    add(f'<rect x="{min(xa, xb):.1f}" y="{min(ya, yb):.1f}" width="{abs(xb - xa):.1f}" height="{abs(yb - ya):.1f}" {attrs}/>')


def arrow(x0, y0, x1, y1, color=INK, w=1.6):
    add(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{color}" stroke-width="{w}"/>')
    a = math.atan2(y1 - y0, x1 - x0)
    p = [(x1, y1), (x1 - 10 * math.cos(a) + 4.5 * math.sin(a), y1 - 10 * math.sin(a) - 4.5 * math.cos(a)),
         (x1 - 10 * math.cos(a) - 4.5 * math.sin(a), y1 - 10 * math.sin(a) + 4.5 * math.cos(a))]
    add(f'<path d="M{p[0][0]:.1f},{p[0][1]:.1f} L{p[1][0]:.1f},{p[1][1]:.1f} L{p[2][0]:.1f},{p[2][1]:.1f} Z" fill="{color}"/>')


def dim_h(x0, x1, y, label, below=True):
    add(f'<line x1="{x0:.1f}" y1="{y:.1f}" x2="{x1:.1f}" y2="{y:.1f}" stroke="{INK}" stroke-width="1"/>')
    for xq in (x0, x1):
        add(f'<line x1="{xq:.1f}" y1="{y - 6:.1f}" x2="{xq:.1f}" y2="{y + 6:.1f}" stroke="{INK}" stroke-width="1"/>')
    text((x0 + x1) / 2, y + (18 if below else -7), label, size=13, anchor="middle")


def dim_v(x, y0, y1, label, left=True):
    add(f'<line x1="{x:.1f}" y1="{y0:.1f}" x2="{x:.1f}" y2="{y1:.1f}" stroke="{INK}" stroke-width="1"/>')
    for yq in (y0, y1):
        add(f'<line x1="{x - 6:.1f}" y1="{yq:.1f}" x2="{x + 6:.1f}" y2="{yq:.1f}" stroke="{INK}" stroke-width="1"/>')
    text(x + (-9 if left else 9), (y0 + y1) / 2 + 4, label, size=13, anchor="end" if left else "start")


# ============================== SHEET ===================================================
VIEWS_Y0, VIEWS_Y1 = 140, 1340
if INTERACTIVE:
    add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {VIEWS_Y0} {W} {VIEWS_Y1 - VIEWS_Y0}" class="spec belt" '
        f'role="img" aria-label="Winter peak pack: hipbelt plan view and G-hook close-up">')
else:
    add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">')
# UltraGrid, Dark Chili, on the belt's outer shell, to scale for the main view (30 px/in) and the details (80 px/in)
add('<defs><pattern id="chili30" width="5.91" height="5.91" patternUnits="userSpaceOnUse"><rect width="5.91" height="5.91" fill="#93402A"/><path d="M0,0.47 H5.91 M0,1.30 H5.91 M0.47,0 V5.91 M1.30,0 V5.91" stroke="#24120D" stroke-width="0.38" fill="none"/></pattern><pattern id="chili80" width="15.75" height="15.75" patternUnits="userSpaceOnUse"><rect width="15.75" height="15.75" fill="#93402A"/><path d="M0,1.26 H15.75 M0,3.46 H15.75 M1.26,0 V15.75 M3.46,0 V15.75" stroke="#24120D" stroke-width="1.02" fill="none"/></pattern></defs>')
if not INTERACTIVE:           # on the site a <title> would show as a tooltip over the whole drawing
    add('<title>Winter peak pack: hipbelt</title>')
add(f'<rect width="{W}" height="{H}" fill="{PAPER}"/>')
if not INTERACTIVE:
    text(60, 64, "Winter Peak Pack: hipbelt", size=32, weight=700)
    text(60, 96, "Companion to the concept spec, item 14. Concept drawing; dashed gray items are carried gear, "
         "not part of the pack.", size=16, fill=MUTED)
    text(W - 60, 64, "Rev M", size=16, weight=600, fill=MUTED, anchor="end")
    add(f'<line x1="60" y1="118" x2="{W - 60}" y2="118" stroke="#D9D4CC" stroke-width="1.5"/>')

# ============================== PLAN VIEW ===============================================
text(60, 166, "PLAN VIEW", size=18, weight=700)
DESC_WRAP = 70              # view descriptions: characters per line, at least


def wrap_desc(t):
    """Wrap a view description at ~70-76 characters, taking the first width that leaves no stub last line."""
    for w in range(DESC_WRAP, DESC_WRAP + 7):
        lines = textwrap.wrap(t, w)
        if len(lines[-1]) >= 15:
            return lines
    return textwrap.wrap(t, DESC_WRAP)


for _i, _ln in enumerate(wrap_desc(
        "Seen from behind you, looking at the pack's front panel. The belt is one piece, hidden behind the pack in "
        "the middle; its wings are unwrapped flat to each side, outside face toward you. Your left is on the left.")):
    text(60, 188 + 18 * _i, _ln, size=14, fill=MUTED)
PX = 30                     # px per inch
CX, BY = 900, 380           # center, belt centerline
WEBH = 1.5 * PX             # 38 mm webbing
PACK_HALF = 5.5 * PX
WING_L = 7.0 * PX           # past the pack edge: 25 in end to end, sized to the wearer
W_BACK, W_FRONT = 2.0 * PX, 1.5 * PX     # half-heights: ~4 in at the back, ~3 in at the front
ANCH = (PACK_HALF + 0.35 * PX, PACK_HALF + 1.85 * PX)    # belt webbing anchor, near the back of the wing
KP = PX / 25.4                            # px per mm
HOOK_OUT = PACK_HALF + WING_L - 0.5 * PX  # hook's outer edge, ~1/2 in inside the wing's front edge
HOOK_IN = HOOK_OUT - GH_W * KP            # its inboard edge
TAB_X = HOOK_IN - 1.0 * PX                # its 38 mm loop is sewn on from here, wrapping the middle bar
BUCKLE_X = PACK_HALF + WING_L + 6.0 * PX


def belt():
    """The one-piece belt: 4 in tall across the back (behind the pack), tapering to 3 at the rounded tips."""
    xb, xf = PACK_HALF, PACK_HALF + WING_L - W_FRONT
    d = (f"M{CX - xb:.1f},{BY - W_BACK:.1f} L{CX + xb:.1f},{BY - W_BACK:.1f} L{CX + xf:.1f},{BY - W_FRONT:.1f} "
         f"A{W_FRONT:.1f},{W_FRONT:.1f} 0 0 1 {CX + xf:.1f},{BY + W_FRONT:.1f} L{CX + xb:.1f},{BY + W_BACK:.1f} "
         f"L{CX - xb:.1f},{BY + W_BACK:.1f} L{CX - xf:.1f},{BY + W_FRONT:.1f} "
         f"A{W_FRONT:.1f},{W_FRONT:.1f} 0 0 1 {CX - xf:.1f},{BY - W_FRONT:.1f} Z")
    with tag(1):
        add(f'<path d="{d}" fill="url(#chili30)" stroke="{BODY_EDGE}" stroke-width="2.2"/>')
    ins = 7
    for s in (-1, 1):
        sw = 1 if s > 0 else 0
        d2 = (f"M{CX + s * xb:.1f},{BY - W_BACK + ins:.1f} L{CX + s * xf:.1f},{BY - W_FRONT + ins:.1f} "
              f"A{W_FRONT - ins:.1f},{W_FRONT - ins:.1f} 0 0 {sw} {CX + s * xf:.1f},{BY + W_FRONT - ins:.1f} "
              f"L{CX + s * xb:.1f},{BY + W_BACK - ins:.1f}")
        with tag(1, "seams", note="Gaps between the three pads: the wings pivot here, just outside the stays."):
            add(f'<path d="{d2}" fill="none" stroke="#6E7278" stroke-width="1.2" stroke-dasharray="5 4"/>')


belt()
for s in (-1, 1):
    xa, xb = sorted((CX + s * ANCH[0], CX + s * ANCH[1]))
    xhi, xbk = CX + s * HOOK_IN, CX + s * BUCKLE_X
    # belt webbing: from the anchor, free over the wing, under the hook's outer bar, to the buckle
    x0w, x1w = sorted((CX + s * ANCH[0], xbk))
    with tag(2, "webbing"):
        add(f'<rect x="{x0w:.1f}" y="{BY - WEBH / 2:.1f}" width="{x1w - x0w:.1f}" height="{WEBH:.1f}" fill="{WEB}"/>')
    with tag(3, "hardware"):
        g_hook(xhi, BY, KP, s)
    # ...but over the hook's body: only its outer bar and the frame edges show
    xo0, xo1 = sorted((CX + s * ANCH[0], gh_xy(xhi, BY, KP, s, 29, 0)[0]))
    with tag(2, "webbing"):
        add(f'<rect x="{xo0:.1f}" y="{BY - WEBH / 2:.1f}" width="{xo1 - xo0:.1f}" height="{WEBH:.1f}" fill="{WEB}"/>')
    with tag(7, "seams"):
        box_x(xa, BY - WEBH / 2 + 4, xb, BY + WEBH / 2 - 4)
    xt0, xt1 = sorted((CX + s * TAB_X, gh_xy(xhi, BY, KP, s, 18, 0)[0]))
    with tag(3, "webbing", note="The hook's own loop of 38 mm webbing, under the belt webbing."):
        add(f'<rect x="{xt0:.1f}" y="{BY - WEBH / 2 + 3:.1f}" width="{xt1 - xt0:.1f}" height="{WEBH - 6:.1f}" fill="none" '
            f'stroke="{STITCH}" stroke-width="1.2" stroke-dasharray="4 3"/>')      # hook's loop, under the webbing
    # buckle halves and tails
    bw = 2.1 * PX
    xq = xbk if s > 0 else xbk - bw
    with tag(5, "hardware"):
        add(f'<rect x="{xq:.1f}" y="{BY - 1.0 * PX:.1f}" width="{bw:.1f}" height="{2.0 * PX:.1f}" rx="6" fill="{HW}" '
            f'stroke="#2A2C30" stroke-width="1.6"/>')
        add(f'<line x1="{xq + bw / 2:.1f}" y1="{BY - 0.75 * PX:.1f}" x2="{xq + bw / 2:.1f}" y2="{BY + 0.75 * PX:.1f}" '
            f'stroke="#2A2C30" stroke-width="1.2"/>')
    xt = xbk + s * bw
    tail = f"M{xt:.1f},{BY + 0.2 * PX:.1f} q{s * 1.2 * PX:.1f},{0.3 * PX:.1f} {s * 1.6 * PX:.1f},{1.6 * PX:.1f}"
    with tag(2, "webbing"):
        add(f'<path d="{tail}" fill="none" stroke="{WEB}" stroke-width="{WEBH * 0.9:.1f}" stroke-linecap="butt"/>')

# the pack over the belt's middle (belt centered ~3 in up its back)
PB = BY + 3.0 * PX
pt = BY - 5.2 * PX
zz = " ".join(f"{CX - PACK_HALF + k * 15:.1f},{pt + (5 if k % 2 else -5):.1f}" for k in range(int(2 * PACK_HALF / 15) + 1))
_att = tag(6, note="The pack: the belt is sewn to its exterior lumbar panel, hidden behind it here.")
_att.__enter__()
add(f'<path d="M{CX - PACK_HALF:.1f},{pt:.1f} L{zz.split(" ")[0]} L{" L".join(zz.split(" "))} '
    f'L{CX + PACK_HALF:.1f},{pt:.1f} L{CX + PACK_HALF:.1f},{PB - 14:.1f} Q{CX + PACK_HALF:.1f},{PB:.1f} '
    f'{CX + PACK_HALF - 14:.1f},{PB:.1f} L{CX - PACK_HALF + 14:.1f},{PB:.1f} Q{CX - PACK_HALF:.1f},{PB:.1f} '
    f'{CX - PACK_HALF:.1f},{PB - 14:.1f} Z" fill="{BODY}" stroke="{BODY_EDGE}" stroke-width="2.2"/>')
add(f'<path d="M{CX - PACK_HALF:.1f},{PB - 2 * PX:.1f} L{CX + PACK_HALF:.1f},{PB - 2 * PX:.1f} L{CX + PACK_HALF:.1f},{PB - 14:.1f} '
    f'Q{CX + PACK_HALF:.1f},{PB:.1f} {CX + PACK_HALF - 14:.1f},{PB:.1f} L{CX - PACK_HALF + 14:.1f},{PB:.1f} '
    f'Q{CX - PACK_HALF:.1f},{PB:.1f} {CX - PACK_HALF:.1f},{PB - 14:.1f} Z" fill="{BOTTOM}" stroke="{BODY_EDGE}" '
    f'stroke-width="2.2"/>')                                       # Cordura, 2 in up the front
_zc, _zr = PB - 8.5 * PX, 4.5 * PX                              # bottom of the front U-zip
_a0 = math.asin(max(-1.0, min(1.0, (pt + 6 - _zc) / _zr)))
_zp = [(CX + _zr * math.cos(t), _zc + _zr * math.sin(t))
       for t in (_a0 + (math.pi - 2 * _a0) * k / 40 for k in range(41))]
add(f'<path d="M{" L".join(f"{x_:.1f},{y_:.1f}" for x_, y_ in _zp)}" fill="none" stroke="#151515" stroke-width="6"/>')
add(f'<path d="M{" L".join(f"{x_:.1f},{y_:.1f}" for x_, y_ in _zp)}" fill="none" stroke="#5A5A5A" stroke-width="6" '
    f'stroke-dasharray="2 3"/>')
text(CX, BY - 2.6 * PX, "PACK", size=15, weight=700, fill="#D9D4CC", anchor="middle")
text(CX, BY - 2.6 * PX + 19, "front panel", size=13, fill="#C9C4BC", anchor="middle")
_att.__exit__(None, None, None)

# bottle sleeve on the right wing: it hangs from a 1 in belt loop sewn down its back, so the sleeve sits in front
# of the belt, top just above it; the loop (behind the belt) stops at the hook's loop
sx1 = CX + TAB_X - 0.1 * PX
sx0 = sx1 - 1.0 * PX
bxm = (sx0 + sx1) / 2
SL_W, SL_H = 4.0 * PX, 9.5 * PX
sl_top = BY - WEBH / 2 - 1.0 * PX
with tag(4, "items"):
    add(f'<rect x="{sx0:.1f}" y="{sl_top + 0.7 * PX:.1f}" width="{sx1 - sx0:.1f}" height="{SL_H - 1.4 * PX:.1f}" rx="4" '
        f'fill="none" stroke="#B7BCC3" stroke-width="1.4" stroke-dasharray="3 3"/>')           # its loop, hidden
    add(f'<rect x="{bxm - SL_W / 2:.1f}" y="{sl_top:.1f}" width="{SL_W:.1f}" height="{SL_H:.1f}" rx="{1.3 * PX:.1f}" '
        f'fill="none" stroke="{GHOST}" stroke-width="2.2" stroke-dasharray="7 4"/>')
    add(f'<line x1="{bxm - SL_W / 2:.1f}" y1="{sl_top + 0.42 * SL_H:.1f}" x2="{bxm + SL_W / 2:.1f}" '
        f'y2="{sl_top + 0.42 * SL_H:.1f}" stroke="{GHOST}" stroke-width="1.6" stroke-dasharray="4 3"/>')
    text(bxm, sl_top + SL_H + 22, "bottle sleeve, 32 oz (carried; either side)", size=13, fill=GHOST,
         anchor="middle", italic=True)

# labels and dimensions
xl0, xl1 = CX - PACK_HALF - WING_L, CX - PACK_HALF
with tag(layer="dims"):
    dim_h(xl0, xl1, BY + W_BACK + 34, "7 in past the pack's edge (25 in end to end), to the side of the hip")
    dim_v(CX - (HOOK_OUT + BUCKLE_X) / 2, BY - WEBH / 2, BY + WEBH / 2, "38 mm", left=True)
with tag(2):
    for s_ in (-1, 1):
        text(CX + s_ * (HOOK_OUT + BUCKLE_X) / 2, BY + WEBH / 2 + 22, "bare webbing across", size=13, fill=MUTED,
             anchor="middle", italic=True)
        text(CX + s_ * (HOOK_OUT + BUCKLE_X) / 2, BY + WEBH / 2 + 39, "the front of the hips", size=13, fill=MUTED,
             anchor="middle", italic=True)

callout(1, CX - PACK_HALF - 0.45 * WING_L, BY - 3.6 * PX, [(CX - PACK_HALF - 0.45 * WING_L, BY - W_BACK + 12)])
callout(2, CX + PACK_HALF + 0.42 * WING_L, BY - 3.6 * PX, [(CX + PACK_HALF + 0.42 * WING_L, BY - 8)])
callout(3, CX + HOOK_OUT + 2.4 * PX, BY - 3.6 * PX, [gh_xy(CX + HOOK_IN, BY, KP, 1, 32, 3)])
callout(4, CX + HOOK_OUT + 1.4 * PX, BY + 6.6 * PX, [(bxm, BY + 2.4 * PX), (bxm + SL_W / 2 - 1, BY + 4.6 * PX)])
callout(5, CX - BUCKLE_X - 1.0 * PX, BY - 3.6 * PX, [(CX - BUCKLE_X - 1.0 * PX, BY - 1.0 * PX)])
callout(6, CX - 1.3 * PX, BY + 6.6 * PX, [(CX - 1.3 * PX, PB - 6)])
callout(7, CX + PACK_HALF + 0.3 * PX, BY + 6.6 * PX, [((CX + ANCH[0] + CX + ANCH[1]) / 2, BY + 10)])

# ============================== G-HOOK CLOSE-UP ========================================
Y2 = 780
add(f'<line x1="60" y1="{Y2 - 40}" x2="{W - 60}" y2="{Y2 - 40}" stroke="#D9D4CC" stroke-width="1.5"/>')
text(60, Y2, "G-HOOK, CLOSE UP", size=18, weight=700)
_desc = wrap_desc(
    "Front end of the right wing, outside face, larger. The hook locks a water bottle's sleeve on the hip "
    "and stops it sliding forward into the hip crease. The hook never moves; the belt webbing lifts in and out of it.")
for _i, _ln in enumerate(_desc):
    text(60, Y2 + 22 + 18 * _i, _ln, size=14, fill=MUTED)
Y2D = Y2 + 18 * len(_desc)  # the details start a line below the description, however many lines it wraps to
DS = 80
YD = Y2D + 340


def detail(x0, seated, title, sub):
    text(x0, Y2D + 70, title, size=15, weight=700)
    text(x0, Y2D + 90, sub, size=13, fill=MUTED)
    k = DS / 25.4
    # wing front end, broken off on the left
    xp, rr = x0 + 2.8 * DS, 1.5 * DS
    front = xp + rr
    zz = " L".join(f"{x0 + (6 if q % 2 else -6):.1f},{YD - rr + q * 15:.1f}" for q in range(int(2 * rr / 15) + 1))
    with tag(1):
        add(f'<path d="M{x0 - 6:.1f},{YD - rr:.1f} L{xp:.1f},{YD - rr:.1f} A{rr:.1f},{rr:.1f} 0 0 1 {xp:.1f},{YD + rr:.1f} '
            f'L{x0 - 6:.1f},{YD + rr:.1f} L{zz} Z" fill="url(#chili80)" stroke="{BODY_EDGE}" stroke-width="2.2"/>')
    xi = front - 0.5 * DS - GH_W * k           # hook's outer edge ~1/2 in inside the pad's front
    xt0 = xi - 0.8 * DS                        # 38 mm loop, sewn on here, wrapping the middle bar
    xt1 = xt0 + 0.6 * DS
    th = 38 * k
    xmid_out = gh_xy(xi, YD, k, 1, 18, 0)[0]
    wy0 = YD - th / 2 + (0 if seated else -(GH_H / 2 * k + th / 2 + 16))
    if not seated:
        with tag(3, "webbing", note="The hook's own loop of 38 mm webbing, wrapped round its middle bar."):
            add(f'<rect x="{xt0:.1f}" y="{YD - th / 2:.1f}" width="{xmid_out - xt0:.1f}" height="{th:.1f}" fill="{TAB}"/>')
        with tag(3, "hardware"):
            g_hook(xi, YD, k)
            gh_rect(xi, YD, k, 1, 7.6, 25 - 19, 14.4, 25 + 19, fill="#34363A", stroke="#5C5F64", stroke_width=1.2,
                    rx=3)                                                                       # wrapped over the middle bar
        with tag(3, "seams"):
            box_x(xt0 + 5, YD - th / 2 + 5, xt1, YD + th / 2 - 5)
        with tag(2, "webbing"):
            add(f'<rect x="{x0 - 6:.1f}" y="{wy0:.1f}" width="{7.2 * DS:.1f}" height="{th:.1f}" fill="{WEB}"/>')
    else:
        with tag(2, "webbing"):
            add(f'<rect x="{x0 - 6:.1f}" y="{wy0:.1f}" width="{7.2 * DS:.1f}" height="{th:.1f}" fill="{WEB}"/>')
        with tag(3, "hardware"):
            g_hook(xi, YD, k)
        xs = gh_xy(xi, YD, k, 1, 29, 0)[0]     # webbing rides over the hook's body, down through the hook slot
        with tag(2, "webbing"):
            add(f'<rect x="{x0 - 6:.1f}" y="{wy0:.1f}" width="{xs - x0 + 6:.1f}" height="{th:.1f}" fill="{WEB}"/>')
        with tag(3, note="Dashed: the hook's body and its loop, under the webbing."):
            add(f'<rect x="{xt0:.1f}" y="{YD - th / 2 + 4:.1f}" width="{xmid_out - xt0:.1f}" height="{th - 8:.1f}" fill="none" '
                f'stroke="{STITCH}" stroke-width="1.4" stroke-dasharray="5 4"/>')
            box_x(xt0 + 5, YD - th / 2 + 9, xt1, YD + th / 2 - 9)
            gh_rect(xi, YD, k, 1, 0, 0, 22, GH_H, fill="none", stroke=STITCH, stroke_width=1.2, stroke_dasharray="3 3")
    # the sleeve's 1 in belt loop, around the webbing and on down the sleeve's back
    lx1 = xt0 - 5 if seated else front + 0.7 * DS
    lx0 = lx1 - 1.0 * DS
    tail = 0.72 * DS if seated else 0.45 * DS
    with tag(4, "items"):
        add(f'<path d="M{lx0:.1f},{wy0 + th + tail:.1f} L{lx0:.1f},{wy0 - 9:.1f} Q{lx0:.1f},{wy0 - 14:.1f} {lx0 + 5:.1f},{wy0 - 14:.1f} '
            f'L{lx1 - 5:.1f},{wy0 - 14:.1f} Q{lx1:.1f},{wy0 - 14:.1f} {lx1:.1f},{wy0 - 9:.1f} L{lx1:.1f},{wy0 + th + tail:.1f}" '
            f'fill="none" stroke="{GHOST}" stroke-width="2.2" stroke-dasharray="7 4"/>')
        text((lx0 + lx1) / 2, wy0 - 22, "sleeve's belt loop", size=12, fill=GHOST, anchor="middle", italic=True)
    gx, gy = gh_xy(xi, YD, k, 1, 24, 0)          # the opening
    if not seated:
        arrow(gx, gy - 4, gx, wy0 + th + 8)
        tx_ = front + 0.25 * DS
        text(tx_, YD - 0.25 * DS, "1. lift the webbing up and out", size=13)
        text(tx_, YD - 0.25 * DS + 17, "through the hook's opening", size=13)
        arrow(lx0 - 8, wy0 + th / 2, gx - 0.6 * DS, wy0 + th / 2, color=GHOST, w=2)
        text(tx_, YD + 0.55 * DS, "2. thread the sleeve on and slide it", size=13)
        text(tx_, YD + 0.55 * DS + 17, "back past the hook, onto the wing", size=13)
        text(tx_, YD + 0.55 * DS + 42, "3. seat the webbing in the hook again", size=13)
        text((xt0 + xi + GH_W * k) / 2, YD + rr + 24, "38 mm loop around the middle bar, sewn on", size=13,
             anchor="middle")
    else:
        arrow(x0 + 5.6 * DS, YD + 1.05 * DS, x0 + 6.8 * DS, YD + 1.05 * DS)
        text(x0 + 5.6 * DS, YD + 1.05 * DS + 20, "belt pull, to the buckle", size=13)
        add(f'<path d="M{lx1 + 3:.1f},{YD + 0.95 * DS:.1f} l11,-8 l0,16 Z" fill="#E4E7EB"/>')
        text((lx0 + lx1) / 2, YD + rr + 24, "the sleeve stops at the hook's loop", size=13, anchor="middle")
        text(gx + 0.45 * DS, gy - 0.3 * DS, "opening faces up", size=13)
        arrow(gx + 0.42 * DS, gy - 0.3 * DS - 5, gx + 3, gy - 3)
        text((xt0 + xi + GH_W * k) / 2 + 40, YD + rr + 46,
             "dashed: the hook's body and loop, under the webbing", size=13, anchor="middle", fill=MUTED)


detail(150, False, "MOUNTING THE SLEEVE", "Belt slack. Done rarely: the sleeve stays on; only the bottle comes out.")
detail(990, True, "CINCHED", "The webbing rides over the hook's body, down through its slot and under its outer bar.")

def _write():
    add("</svg>")
    open(OUT, "w", encoding="utf-8", newline="\n").write("\n".join(out))


if INTERACTIVE:                 # the site renders the key in HTML
    _write()
    sys.exit()

# ============================== KEY =====================================================
Y3 = 1400
add(f'<line x1="60" y1="{Y3 - 40}" x2="{W - 60}" y2="{Y3 - 40}" stroke="#D9D4CC" stroke-width="1.5"/>')
# Short labels for the key items, as terse as the spec's own key; the site's key shows these, with the full
# key text below in its drawer.
labels = [
    (1, "One-piece padded belt, 25 in end to end."),
    (2, "38 mm belt webbing, riding free over the wings."),
    (3, "Flat metal G-hook on each wing."),
    (4, "Bottle sleeve on either wing (carried gear)."),
    (5, "Adjustable buckle at the front."),
    (6, "Sewn to the exterior back's Cordura lumbar panel."),
    (7, "Belt webbing anchored near the back of each wing."),
]
key = [
    (1, "One-piece padded belt, 25 in end to end, sized to the wearer: one layer of ~1/2 in closed-cell foam in "
        "three pads, one across the back covering both stays and one in each wing, about 4 in tall at the back "
        "tapering to 3 in at the front. The wings pivot at the gaps between the pads, just outside the stays. Each "
        "ends at the side of the hip, so the front of the hips is bare webbing and climbing range of motion stays free."),
    (2, "38 mm belt webbing, riding free over each wing's outer face, not sewn along it."),
    (3, "Flat metal G-hook on each wing, on its own ~2 in loop of 38 mm webbing wrapped around the hook's middle "
        "bar, which keeps it flat and hard to knock loose. Its outer edge sits about 1/2 in inside the wing's front "
        "edge, so the metal stays on the pad, off your body. The belt webbing sits in its opening; both openings face "
        "up (the left hook is the same flat part turned over), so a bottle's weight keeps the webbing seated."),
    (4, "Bottle sleeve (carried gear), either side: lift the webbing out of the hook, thread the sleeve on, slide it "
        "back onto the wing, seat the webbing again. Cinched, the hook and its loop stop the sleeve from sliding "
        "forward into the hip crease."),
    (5, "Buckle at the front, adjustable, usable in heavy gloves."),
    (6, "Permanently attached to the exterior back's Cordura lumbar panel, centered ~3 in up it: sewn on along a "
        "line just outside each stay, where the wings pivot, and along its top and bottom edges across the middle; "
        "never through the interior back. Free past the pivots."),
    (7, "Belt webbing anchored near the back of each wing."),
]
wrapped = [(n, textwrap.wrap(d, 66)) for n, d in key]
hs = [18 * len(l_) + 14 for _, l_ in wrapped]
kk = min(range(1, len(key)), key=lambda k: max(sum(hs[:k]), sum(hs[k:])))
for x0, items in ((60, wrapped[:kk]), (640, wrapped[kk:])):
    y = Y3
    for n, lines in items:
        add(f'<circle cx="{x0 + 12}" cy="{y - 5}" r="12" fill="#FFFFFF" stroke="{INK}" stroke-width="1.5"/>')
        text(x0 + 12, y, str(n), size=12, weight=700, anchor="middle")
        for i, ln in enumerate(lines):
            text(x0 + 34, y + i * 18, ln, size=14)
        y += 18 * len(lines) + 14
sx0 = 1240
text(sx0, Y3 - 4, "SPEC", size=14, weight=700, fill=MUTED)
spec = [
    ("Shell", "UltraGrid, Dark Chili, over a black stretch woven lining"),
    ("Webbing", "38 mm"),
    ("Padding", "one layer of closed-cell foam, ~1/2 in, in three pads with gaps at the pivots"),
    ("Hooks", "2 flat metal G-hooks for 38 mm webbing; the left one turned over"),
    ("Weight", "~3 1/2 oz for the belt and hooks (estimate)"),
    ("Leave off", "hip pockets, gear loops"),
]
y = Y3 + 22
for k, v in spec:
    text(sx0, y, k, size=14, weight=600)
    lines = textwrap.wrap(v, 34)
    for i, ln in enumerate(lines):
        text(sx0 + 92, y + i * 18, ln, size=14)
    y += 18 * len(lines) + 8

add("</svg>")
open(OUT, "w", encoding="utf-8", newline="\n").write("\n".join(out))
print("wrote", OUT, "key ends", max(Y3 + sum(hs[:kk]), Y3 + sum(hs[kk:])))
