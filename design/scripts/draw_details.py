"""Detail drawings for the sewing steps: small views of how a step goes together. Writes one SVG per step.

    python design/scripts/draw_details.py design/drawings/details

Each file is step-NN.svg. Panels a, b, c follow the step's sub-steps in order. Materials are drawn in their real
colors (black Ultra, UltraGrid in Dark Chili, black stretch woven, light foam, black webbing); text, leaders and
dimensions are in the drawings' ink. Parts are grouped by spec feature (data-f), so the site can highlight them.

Measurements come from pattern.py and the construction notes; sections exaggerate fabric thickness so the layers
read. Not to scale unless a scale is given.
"""
import math
import sys
from pathlib import Path

OUT_DIR = Path(sys.argv[1] if len(sys.argv) > 1 else "details")
FONT = "Inter, 'DejaVu Sans', Helvetica, Arial, sans-serif"
PAPER, INK, MUTED = "#FAF8F5", "#1F2328", "#6B6F76"
ULTRA, ULTRA_E = "#4A4D53", "#1C1D20"          # Challenge Ultra 200X, black
STRETCH, STRETCH_E = "#34363A", "#151515"      # stretch woven backing / lining, black
STAY, STAY_E = "#4F86B8", "#24476A"               # aluminum stay, in section
HOOK = "#D4A62A"                                    # hook-and-loop, in section
FOAM, FOAM_E = "#BFC3C9", "#80848A"            # closed-cell foam
WEB, WEB_E = "#262626", "#5A5A5A"              # 16 mm webbing, black
GRID_E = "#24120D"                             # UltraGrid's grid lines
THREAD = "#C9CDD3"                             # stitching, drawn over the fabric
HW = "#9A9EA4"                                 # metal
RIGIL = "#9FB8CC"                              # Rigilene
CORDURA = "#96402F"                            # 1000D Cordura, brick red

# from pattern.py
SA = 0.5
SSD_L = 2.75                    # snowshoe daisy chains: this long, just behind the front corner
WID, DEP = 11.0, 8.0
BELT_TIP, WING_HF = 12.5, 3.0   # hipbelt tips this far each side of center, tapering to this
BELT_PIV, BELT_GAP = 3.625, 0.5
BELT_LH = 2.375                 # bottom edge stitch line across the middle (step 18): the opening sits inside it
FOAM_IN = 0.25
FLAP = 0.875                    # storm flap: its fold, this far past the door's zip line
FLAP_IN = 0.625                 # its rolled edge, this far inside it, over the door's fold
FLAP_CH = 0.625                 # its Rigilene channel, this far in from the fold
ZIP_STOPS = 36.0                # the zip, stop to stop: as pattern.py, which sets the U from it
STOP_UP = 0.125                 # its end stops, this far above the hinge line (under the front)
FLAP_TACK = 0.375               # the storm flap's end tacks, this far above the hinge line, over bare tape
ZX, ZT = 4.5, 19.25             # zip centerline: half-width, and top (the hinge seam)
ZR = ZX
ZC = ZT - (ZIP_STOPS - 2 * STOP_UP - math.pi * ZR) / 2    # where the U's straight sides meet its half-circle
ZB = ZC - ZR
ZFOLD = 0.375                   # zip edges are cut on the zip line and fold this far under onto the tape
FLARE = 0.375                   # round the curve the door's cut line flares out this much, the front's narrows in
SLV_FIN_H = 1.0                 # roll-top sleeve, finished height
PKT_HW, PKT_H = 3.5, 4.0        # door pocket, finished (the zip's stops 1/2 inside the side seams): this far each side of center, this tall
PK_HEM, PK_ZIP, PK_GAP, PK_TOPA, PKZ = 0.375, 0.75, 0.1875, 0.0, 6.0
PK_TUCK = 0.25                  # door pocket: each end's raw edge tucks back this far inside its fold
ZIP_TAPE = 0.625                # #10 zip: tape this far each side of the teeth's center
TEETH = 0.14                    # and the teeth this far

out = []


def add(s):
    out.append(s)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, s, size=13, weight=400, fill=INK, anchor="start", italic=False):
    st = ' font-style="italic"' if italic else ""
    add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
        f'fill="{fill}" text-anchor="{anchor}"{st}>{esc(s)}</text>')


def lines(x, y, rows, size=12.5, fill=MUTED, anchor="start", lh=None):
    for i, r in enumerate(rows):
        text(x, y + i * (lh or size * 1.3), r, size=size, fill=fill, anchor=anchor)


def panel(x, y, letter, title):
    """A panel's heading: its letter in a circle and a short title."""
    add(f'<circle cx="{x + 11:.1f}" cy="{y - 5:.1f}" r="11" fill="#FFFFFF" stroke="{INK}" stroke-width="1.5"/>')
    text(x + 11, y - 0.5, letter, size=12.5, weight=700, anchor="middle")
    text(x + 30, y, title, size=14, weight=600)


def leader(x0, y0, x1, y1, label, anchor="start", rows=None, dy=4):
    """A leader from (x0, y0), on the part, to (x1, y1), where the label sits."""
    add(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{INK}" stroke-width="1"/>')
    add(f'<circle cx="{x0:.1f}" cy="{y0:.1f}" r="2.4" fill="{INK}"/>')
    gap = {"start": 5, "end": -5}.get(anchor, 0)
    if rows:
        lines(x1 + gap, y1 + dy, rows, size=12.5, fill=INK, anchor=anchor)
    else:
        text(x1 + gap, y1 + dy, label, size=12.5, anchor=anchor)


def arrow(x0, y0, x1, y1, color=INK, w=1.6, head=9):
    add(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{color}" stroke-width="{w}"/>')
    a = math.atan2(y1 - y0, x1 - x0)
    p = [(x1, y1), (x1 - head * math.cos(a) + head * 0.45 * math.sin(a), y1 - head * math.sin(a) - head * 0.45 * math.cos(a)),
         (x1 - head * math.cos(a) - head * 0.45 * math.sin(a), y1 - head * math.sin(a) + head * 0.45 * math.cos(a))]
    add(f'<path d="M{p[0][0]:.1f},{p[0][1]:.1f} L{p[1][0]:.1f},{p[1][1]:.1f} L{p[2][0]:.1f},{p[2][1]:.1f} Z" fill="{color}"/>')


def dim_h(x0, x1, y, label, below=True):
    add(f'<line x1="{x0:.1f}" y1="{y:.1f}" x2="{x1:.1f}" y2="{y:.1f}" stroke="{INK}" stroke-width="1"/>')
    for xq in (x0, x1):
        add(f'<line x1="{xq:.1f}" y1="{y - 5:.1f}" x2="{xq:.1f}" y2="{y + 5:.1f}" stroke="{INK}" stroke-width="1"/>')
    text((x0 + x1) / 2, y + (16 if below else -7), label, size=12, anchor="middle")


def path(pts, close=True):
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + (" Z" if close else "")


def stitch(d, color=THREAD, w=1.4, dash="5 3"):
    add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-dasharray="{dash}"/>')


def thread_through(x, y0, y1):
    """A stitch seen in section: thread straight through the layers, outlined so it reads on any color."""
    add(f'<line x1="{x:.1f}" y1="{y0:.1f}" x2="{x:.1f}" y2="{y1:.1f}" stroke="{INK}" stroke-width="3.4"/>')
    add(f'<line x1="{x:.1f}" y1="{y0:.1f}" x2="{x:.1f}" y2="{y1:.1f}" stroke="{THREAD}" stroke-width="1.6"/>')


def flare_at(h):
    """Share of the door's flare at height h: none at the hinge, all of it from the start of the curve down."""
    return min(max((ZT - h) / (ZT - ZC), 0.0), 1.0)


def u_pts(a, top, flare=0.0, n=60, steps=30):
    """pattern.py's U around the zip: sides at half-width a from `top` down to ZC, widening by `flare`, then one
    half-circle. Pack coordinates (x from center, height), left top to right top."""
    left = [(-(a + flare * flare_at(h)), h) for h in (top + (ZC - top) * k / steps for k in range(steps + 1))]
    A = a + flare
    arc = [(A * math.cos(t), ZC + A * math.sin(t)) for t in (math.pi + math.pi * k / n for k in range(1, n))]
    return left + arc + [(-x, h) for x, h in reversed(left)]


def zip_path(d, w=None):
    """A #10 molded zip along path d: tape, then the teeth."""
    w = w or 2 * ZIP_TAPE
    add(f'<path d="{d}" fill="none" stroke="#2A2C30" stroke-width="{w:.1f}" stroke-linejoin="round"/>')
    add(f'<path d="{d}" fill="none" stroke="{HW}" stroke-width="{w * 0.28:.1f}" stroke-dasharray="2 1.6" stroke-linejoin="round"/>')


def zip_section(x, y, k, tape_l=True, tape_r=True):
    """A zip in section, teeth centered at x: the tapes (lines) and the molded teeth (a block)."""
    if tape_l:
        add(f'<line x1="{x - ZIP_TAPE * k:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="{y:.1f}" stroke="#2A2C30" stroke-width="3"/>')
    if tape_r:
        add(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x + ZIP_TAPE * k:.1f}" y2="{y:.1f}" stroke="#2A2C30" stroke-width="3"/>')
    add(f'<rect x="{x - TEETH * k:.1f}" y="{y - 6:.1f}" width="{2 * TEETH * k:.1f}" height="12" rx="3" fill="{HW}" '
        f'stroke="#2A2C30" stroke-width="1"/>')


def layer(d, fill, edge, t):
    """A layer of cloth in section along path d, t px thick."""
    add(f'<path d="{d}" fill="none" stroke="{edge}" stroke-width="{t + 2}" stroke-linejoin="round"/>')
    add(f'<path d="{d}" fill="none" stroke="{fill}" stroke-width="{t}" stroke-linejoin="round"/>')


def rpath(pts, r=4.0):
    """A polyline with its corners rounded (radius r, less on short legs)."""
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(1, len(pts) - 1):
        (x0, y0), (x1, y1), (x2, y2) = pts[i - 1], pts[i], pts[i + 1]
        l1, l2 = math.hypot(x1 - x0, y1 - y0), math.hypot(x2 - x1, y2 - y1)
        rr = min(r, l1 / 2, l2 / 2)
        a = (x1 - (x1 - x0) / l1 * rr, y1 - (y1 - y0) / l1 * rr)
        b = (x1 + (x2 - x1) / l2 * rr, y1 + (y2 - y1) / l2 * rr)
        d += f" L{a[0]:.1f},{a[1]:.1f} Q{x1:.1f},{y1:.1f} {b[0]:.1f},{b[1]:.1f}"
    return d + f" L{pts[-1][0]:.1f},{pts[-1][1]:.1f}"


def felled(ox, oy, s=1.0, rot=0, flip=False, sy=None, a_len=90, b_len=90, t=6, a_fills=(ULTRA,), b_fill="#5A5D63",
           pocket=False, web=False, loop=False, wrap=False, hang_b=False, ga=None, gb=None):
    """The double-welt seam, in section, as the user drew it: piece A comes in on top, turns round its fold and back,
    its raw edge hooked inside; piece B comes in underneath, folds back on itself and runs on inside A's fold. Row 1,
    the plain seam, goes through A's return and B; row 2 through A, B's allowance and B, three layers. Drawn in
    local units with A off to the left (-x), B to the right (+x) and A's outside face up (-y); rot (degrees) and
    flip place it. a_fills: A's layers, innermost first (the backs are two). pocket: a pocket's top fold slid in
    between A and the folds, from A's side, caught by row 2 only. web / loop: webbing (or a loop's two legs) caught
    in the plain seam, coming out on B's outside face. wrap: webbing taken in to the raw edges and rolled up with the
    allowances, round A's hooked edge, so both rows catch it; outside, it comes out past A's fold and turns back
    over A, or with hang_b, hangs on along B's outside face. Returns at(name): a named point, on the page."""
    p, q = 11.0, 8.0                           # layer pitch; between A's own layers
    n = len(a_fills)
    xBf, xR2, xEnd, xR1, xPf = 0.0, 14.0, 80.0, 86.0, 60.0
    xAc, xAf = 24.0 + (n - 1) * q, 96.0
    yBa = 0.0
    yP = (-p, -2 * p) if pocket else ()
    yA = -3 * p if pocket else -p              # A's innermost layer, on top
    yAc = yBa + p + (n - 1) * q + (9 if wrap else 0)   # its hooked raw edge
    yAr = yAc + p                              # its return, under the folds
    yBm = yAr + (n - 1) * q + p + (8 if web else 0) + (16 if loop else 0) + (9 if wrap else 0)
    xBe = xAf + (n - 1) * q + b_len            # B's far end
    sx = -1 if flip else 1
    sy = s if sy is None else sy               # the scale across the layers
    c, sn = math.cos(math.radians(rot)), math.sin(math.radians(rot))

    def P(x, y):
        X, Y = x * s * sx, y * sy
        return ox + X * c - Y * sn, oy + X * sn + Y * c

    L = lambda pts: rpath([(x * s, y * sy) for x, y in pts], r=0.9 * p * min(s, sy))
    tf = f'<g transform="translate({ox:.1f},{oy:.1f}) rotate({rot}) scale({sx},1)">'

    def group(f):                              # a highlight group stays outside the transform: the site's highlight
        add("</g>")                            # filter's region is in the group's own user space, from (0, 0)
        add(f'<g data-f="{f}">')
        add(tf)

    def end():
        add("</g></g>")
        add(tf)

    add(tf)
    if gb is not None:
        group(gb)
    layer(L([(xBe, yBm), (xBf, yBm), (xBf, yBa), (xEnd + 2, yBa)]), b_fill, ULTRA_E, t)
    if gb is not None:
        end()
    if web:
        group(8)
        web_line(L([(xBe - 0.15 * b_len, yBm - 8), (xEnd - 24, yBm - 8)]), 4)
        end()
    if loop:
        group(19)
        xl = xAf + (n - 1) * q + 0.55 * b_len
        web_line(L([(xEnd - 24, yBm - 7), (xl, yBm - 7), (xl, yBm - 16), (xEnd - 24, yBm - 16)]), 4)
        end()
    if ga is not None:
        group(ga)
    for i in reversed(range(n)):
        o = i * q
        layer(L([(-a_len, yA - o), (xAf + o, yA - o), (xAf + o, yAr + o), (xAc - o, yAr + o), (xAc - o, yAc - o), (xEnd, yAc - o)]),
              a_fills[i], ULTRA_E, t)
    if ga is not None:
        end()
    ym1, ym2 = (yBa + yAc - (n - 1) * q) / 2, yBm - 9.5     # wrap: over A's hook, then under A's return
    if wrap:
        group(19)
        dw = L([(62, ym1), (10, ym1), (10, ym2), (xAf + (n - 1) * q + 0.7 * b_len, ym2)] if hang_b else
               [(62, ym1), (10, ym1), (10, ym2), (xAf + 18, ym2), (xAf + 18, yA - (n - 1) * q - 14),
                (-0.55 * a_len, yA - (n - 1) * q - 14)])
        add(f'<path d="{dw}" fill="none" stroke="#B9B2A8" stroke-width="9" stroke-linejoin="round"/>')   # reads in dark mode
        web_line(dw, 4)
        end()
    if pocket:
        group(16)
        layer(L([(-0.95 * a_len, yP[1]), (xPf, yP[1]), (xPf, yP[0]), (-0.95 * a_len, yP[0])]), "#5A5D63", ULTRA_E, t)
        end()
    top = yA - (n - 1) * q
    for x_, y0_, y1_ in ((xR2, top - 7, yBm + 7), (xR1, yAr - 5, yBm + 7)):
        for w_, col in ((3.4, INK), (1.6, THREAD)):
            add(f'<line x1="{x_ * s:.1f}" y1="{y0_ * sy:.1f}" x2="{x_ * s:.1f}" y2="{y1_ * sy:.1f}" stroke="{col}" stroke-width="{w_}"/>')
    add("</g>")
    pts = {"A": (-0.6 * a_len, top), "Ain": (-0.6 * a_len, yA), "B": (xAf + 0.5 * b_len, yBm), "Afold": (xAf + (n - 1) * q, (yA + yAr) / 2),
           "Bfold": (xBf, (yBa + yBm) / 2), "Barm": (50, yBa), "curl": (xAc, (yAc + yAr) / 2), "row1": (xR1, yBm + 7),
           "row1top": (xR1, yAr - 5), "row2": (xR2, yBm + 7), "row2top": (xR2, top - 7), "Aret": (55, yAr + (n - 1) * q),
           "pocket": (-0.6 * a_len, yP[0] if pocket else 0), "pfold": (xPf, -1.5 * p), "web": (xBe - 0.3 * b_len, yBm - 8),
           "loop": (xAf + (n - 1) * q + 0.55 * b_len, yBm - 11.5), "Bout": (xAf + 0.5 * b_len, yBm - 5),
           "wrap": (45, ym2), "wrapin": (45, ym1),
           "hang": (xAf + (n - 1) * q + 0.5 * b_len, ym2) if hang_b else (-0.35 * a_len, yA - (n - 1) * q - 12)}
    return lambda name: P(*pts[name])


def group(f):
    add(f'<g data-f="{f}">')


def end():
    add("</g>")


def bar_tack(cx, cy, w, h, ang=0.0):
    """A bar tack: a dense zigzag, w across, h along the webbing, turned by ang (radians)."""
    ca, sa = math.cos(ang), math.sin(ang)
    P = lambda u, v: (cx + u * ca - v * sa, cy + u * sa + v * ca)
    pts = [P(-w / 2 + w * k / 14, (h / 2 if k % 2 else -h / 2)) for k in range(15)]
    add(f'<path d="{path([P(-w / 2, -h / 2), P(w / 2, -h / 2), P(w / 2, h / 2), P(-w / 2, h / 2)])}" fill="{INK}" '
        f'fill-opacity="0.55"/>')
    add(f'<path d="{path(pts, close=False)}" fill="none" stroke="{THREAD}" stroke-width="1.1"/>')


def cut_line(a, b, view, letter="A"):
    """A cross section's cut, marked on the whole view: a chain line from a to b, its ends on clear paper, with an
    arrow at each end pointing the way the section looks and the section's letter beyond it."""
    d = f"M{a[0]:.1f},{a[1]:.1f} L{b[0]:.1f},{b[1]:.1f}"
    add(f'<path d="{d}" fill="none" stroke="{PAPER}" stroke-width="3.6" stroke-opacity="0.55"/>')
    add(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="1.5" stroke-dasharray="16 4 3 4"/>')
    n = math.hypot(*view)
    vx, vy = view[0] / n, view[1] / n
    for x, y in (a, b):
        arrow(x, y, x + vx * 22, y + vy * 22, w=1.8, head=8)
        text(x + vx * 34, y + vy * 34 + 5, letter, size=14, weight=700, anchor="middle")


def start(w, h, label):
    out.clear()
    add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
        f'aria-label="{esc(label)}">')
    # UltraGrid, Dark Chili: the spec sheet's grid (5 mm double grid, to scale at 22 px/in)
    add('<defs><pattern id="chiliD" width="4.33" height="4.33" patternUnits="userSpaceOnUse"><rect width="4.33" '
        'height="4.33" fill="#93402A"/><path d="M0,0.35 H4.33 M0,0.95 H4.33 M0.35,0 V4.33 M0.95,0 V4.33" '
        f'stroke="{GRID_E}" stroke-width="0.28" fill="none"/></pattern></defs>')
    add(f'<rect width="{w}" height="{h}" fill="{PAPER}"/>')


def finish(step):
    add("</svg>")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / f"step-{step:02d}.svg").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")


# ---- shoulder strap outline: the S-curve from pattern.py (centerline from the spec's back view) ------------------
_SP = [(76.5, 440), (68.9, 483.3), (129.8, 514.8), (127.6, 585.2), (125.6, 651.2), (99, 737), (116.6, 834)]
_SP = [(x / 22, (880 - y) / 22) for x, y in _SP]


def _cub(a, b, c, d, t):
    u = 1 - t
    return (u ** 3 * a[0] + 3 * u * u * t * b[0] + 3 * u * t * t * c[0] + t ** 3 * d[0],
            u ** 3 * a[1] + 3 * u * u * t * b[1] + 3 * u * t * t * c[1] + t ** 3 * d[1])


STRAP_CL = []
for seg in ((0, 1, 2, 3), (3, 4, 5, 6)):
    a, b, c, d = [_SP[i] for i in seg]
    for i in range(41):
        q = _cub(a, b, c, d, i / 40)
        if not STRAP_CL or math.dist(q, STRAP_CL[-1]) > 1e-9:
            STRAP_CL.append(q)
CUM = [0.0]
for i in range(len(STRAP_CL) - 1):
    CUM.append(CUM[-1] + math.dist(STRAP_CL[i], STRAP_CL[i + 1]))
STRAP_LEN = CUM[-1]
HW0, HW1 = 1.5, 1.0
S_CAP = STRAP_LEN - HW1


def strap_hw(s):
    return HW0 + (HW1 - HW0) * min(max(s, 0.0), S_CAP) / S_CAP


def strap_pt(sv):
    for i in range(len(CUM) - 1):
        if CUM[i] <= sv <= CUM[i + 1] or i == len(CUM) - 2:
            a, b = STRAP_CL[i], STRAP_CL[i + 1]
            t = (sv - CUM[i]) / (CUM[i + 1] - CUM[i])
            n = math.dist(a, b)
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), ((b[0] - a[0]) / n, (b[1] - a[1]) / n)


def strap_side(off, s0, s1, sign):
    """One edge of the strap, `off` outside its finished edge, from s0 to s1."""
    pts = []
    n = max(2, int((s1 - s0) / 0.25))
    for k in range(n + 1):
        sv = s0 + (s1 - s0) * k / n
        (qx, qy), (tx, ty) = strap_pt(sv)
        d = (strap_hw(sv) + off) * sign
        pts.append((qx - ty * d, qy + tx * d))
    return pts


def strap_outline(off=0.0, s0=0.0):
    L, R = strap_side(off, s0, S_CAP, 1), strap_side(off, s0, S_CAP, -1)
    (qx, qy), (tx, ty) = strap_pt(S_CAP)
    r = HW1 + off
    arc = [(qx + r * (-ty * math.cos(math.pi * k / 24) + tx * math.sin(math.pi * k / 24)),
            qy + r * (tx * math.cos(math.pi * k / 24) + ty * math.sin(math.pi * k / 24))) for k in range(1, 24)]
    return L + arc + R[::-1]


def strap_xy(ox, oy, k):
    """Strap coords (in, pack height up) to drawing px: x from the strap's top, y down."""
    (x0, y0), _ = strap_pt(0.0)
    return lambda p: (ox + (p[0] - x0) * k, oy + (y0 - p[1]) * k)


# ============================== STEP 1: shoulder straps ===========================================================
def step1():
    W, H = 900, 520
    start(W, H, "Step 1: shoulder straps. a, baste the daisy chain onto the shell with a few short tacks where the bar tacks will go; b, sew the backing on, top end "
                "open, and slide the foam in; c, bar tack through everything, backing side up.")
    K = 19.0
    top = 108

    def strap_web(T, s0, s1, w=0.625 * K):
        """Webbing down the centerline from s0 to s1; before the strap's top (s < 0) it runs straight on."""
        (qx, qy), (tx, ty) = strap_pt(0.0)
        pts = [T((qx + tx * s0, qy + ty * s0)), T((qx, qy))]
        pts += [T(strap_pt(s1 * i / 60)[0]) for i in range(1, 61)]
        add(f'<path d="{path(pts, False)}" fill="none" stroke="{WEB_E}" stroke-width="{w + 2:.1f}" stroke-linecap="butt"/>')
        add(f'<path d="{path(pts, False)}" fill="none" stroke="{WEB}" stroke-width="{w:.1f}" stroke-linecap="butt"/>')
        return pts

    # a: the shell, outer face up, with the daisy chain basted down its middle
    ax = 70
    panel(20, 40, "a", "Baste the daisy chain on")
    lines(50, 60, ["shell, outer face up"])
    T = strap_xy(ax, top, K)
    group(12)
    add(f'<path d="{path([T(p) for p in strap_outline()])}" fill="url(#chiliD)" stroke="{ULTRA_E}" stroke-width="1.4"/>')
    pts = strap_web(T, -1.2, S_CAP - 0.3)
    # short basting tacks, only where the bar tacks will go (step c): seven, spaced down the strap
    marks = []
    for i in range(7):
        sv = 1.2 + (S_CAP - 2.2) * i / 6
        (px, py), (tx, ty) = strap_pt(sv)
        zz = [T((px + ty * u - tx * v, py - tx * u - ty * v))
              for u, v in [(-0.45 + 0.9 * j / 12, 0.09 if j % 2 else -0.09) for j in range(13)]]
        add(f'<path d="{path(zz, False)}" fill="none" stroke="{THREAD}" stroke-width="1.8" stroke-linejoin="round"/>')
        marks.append(T((px, py)))
    end()
    leader(*T(strap_pt(1.2)[0]), ax + 120, top + 10, "", rows=["daisy chain,", "on past the top", "(the load lifter)"])
    leader(*marks[3], ax + 150, marks[3][1] - 4, "", rows=["basting: a few", "stitches at each", "bar tack's place (7)"])
    leader(*T(strap_side(0, 13.5, 13.6, -1)[0]), ax + 150, top + 330, "", rows=["UltraGrid shell"])

    sv = 1.2 + (S_CAP - 2.2) * 4 / 6
    (px, py), (tx, ty) = strap_pt(sv)
    hw_ = strap_hw(sv) + 0.8
    c0, c1 = T((px, py)), T((px + tx, py + ty))
    cut_line(T((px + ty * hw_, py - tx * hw_)), T((px - ty * hw_, py + tx * hw_)), (c1[0] - c0[0], c1[1] - c0[1]))

    # b: backing on around the edge, the wide top end left open; the foam slides in from there
    bx = 360
    panel(320, 40, "b", "Backing on; foam in from the top")
    lines(350, 60, ["backing face up"])
    T = strap_xy(bx, top + 40, K)
    group(12)
    add(f'<path d="{path([T(p) for p in strap_outline()])}" fill="{STRETCH}" stroke="{STRETCH_E}" stroke-width="1.4"/>')
    seam = [T(p) for p in strap_side(-0.2, 0.0, S_CAP, 1)]
    (qx, qy), (tx, ty) = strap_pt(S_CAP)
    r = HW1 - 0.2
    seam += [T((qx + r * (-ty * math.cos(math.pi * k / 24) + tx * math.sin(math.pi * k / 24)),
                qy + r * (tx * math.cos(math.pi * k / 24) + ty * math.sin(math.pi * k / 24)))) for k in range(1, 24)]
    seam += [T(p) for p in strap_side(-0.2, 0.0, S_CAP, -1)][::-1]
    stitch(path(seam, False))
    # the foam, in place inside: it stops 1/2 in short of the top end
    foam = strap_outline(-0.45, 0.5)
    add(f'<path d="{path([T(p) for p in foam])}" fill="{FOAM}" fill-opacity="0.5" stroke="{FOAM_E}" '
        f'stroke-width="1.2" stroke-dasharray="6 3"/>')
    end()
    (qx, qy), (tx, ty) = strap_pt(0.0)
    f0, f1 = T((qx - tx * 2.4, qy - ty * 2.4)), T((qx + tx * 0.9, qy + ty * 0.9))
    arrow(f0[0] - 26, f0[1], f1[0] - 4, f1[1] - 6, w=2, head=12)
    text(f0[0] - 30, f0[1] - 6, "foam in", size=12.5, anchor="middle")
    e0, e1 = T(strap_side(0, 0, 0.01, 1)[0]), T(strap_side(0, 0, 0.01, -1)[0])
    leader((e0[0] + e1[0]) / 2 + 14, (e0[1] + e1[1]) / 2 + 4, bx + 128, top + 30, "", rows=["top end open:", "it goes into", "the strap seam"])
    leader(*T(strap_pt(7.0)[0]), bx + 150, top + 175, "", rows=["foam, 1/2 in closed-cell,", "slid in from the top"])
    leader(*seam[70], bx + 150, top + 300, "", rows=["seam around", "the edge"])

    # c: section across the strap at a bar tack, backing side up
    cx, cy, k = 745, 250, 84.0
    panel(620, 40, "c", "Cross section A–A: bar tack")
    lines(650, 60, ["backing side up"])
    hw = 1.25 * k          # 2 1/2 in across, about halfway down
    t_back, t_foam, t_shell, t_web = 7, 0.5 * k * 0.8, 7, 8
    y_back = cy - t_foam / 2 - t_back
    y_foam = cy - t_foam / 2
    y_shell = cy + t_foam / 2
    y_web = y_shell + t_shell
    tack = 0.5 * k          # bar tack 1 in across
    dip = 9                 # the tack pulls the backing in: the dimples
    group(12)
    # backing, dimpled where the tack pulls it in
    bk = [(cx - hw, y_back + t_back), (cx - tack, y_back + t_back), (cx - tack * 0.6, y_back + t_back + dip),
          (cx + tack * 0.6, y_back + t_back + dip), (cx + tack, y_back + t_back), (cx + hw, y_back + t_back)]
    top_ = [(x, y - t_back) for x, y in bk]
    add(f'<path d="{path(top_ + bk[::-1])}" fill="{STRETCH}" stroke="{STRETCH_E}" stroke-width="1"/>')
    foam_top = bk
    foam_bot = [(cx - hw, y_shell), (cx - tack, y_shell), (cx + tack, y_shell), (cx + hw, y_shell)]
    add(f'<path d="{path(foam_top + foam_bot[::-1])}" fill="{FOAM}" stroke="{FOAM_E}" stroke-width="1"/>')
    add(f'<rect x="{cx - hw:.1f}" y="{y_shell:.1f}" width="{2 * hw:.1f}" height="{t_shell}" fill="url(#chiliD)" '
        f'stroke="{ULTRA_E}" stroke-width="1"/>')
    # the edges: shell and backing meet beyond the foam
    for s in (-1, 1):
        xe = cx + s * hw
        add(f'<path d="M{xe:.1f},{y_back:.1f} Q{xe + s * 22:.1f},{cy:.1f} {xe:.1f},{y_shell + t_shell:.1f}" fill="none" '
            f'stroke="{STRETCH_E}" stroke-width="2.2"/>')
    wx = 0.3125 * k
    add(f'<rect x="{cx - wx:.1f}" y="{y_web:.1f}" width="{2 * wx:.1f}" height="{t_web}" fill="{WEB}" stroke="{WEB_E}" stroke-width="1"/>')
    for x in (cx - tack * 0.85, cx - tack * 0.3, cx + tack * 0.3, cx + tack * 0.85):
        yb = y_back + t_back + (dip if abs(x - cx) < tack * 0.6 else dip * 0.5)
        thread_through(x, yb - t_back - 2, y_web + t_web + 2)
    end()
    dim_h(cx - tack, cx + tack, y_back - 22, "bar tack, 1 in", below=False)
    dim_h(cx - wx, cx + wx, y_web + t_web + 18, "webbing, 5/8 in")
    leader(cx - hw + 30, y_back + 2, cx - hw - 10, y_back - 92, "", anchor="start", rows=["backing: the body side;", "the tacks dimple it"])
    leader(cx + hw - 40, cy - 4, cx + hw - 20, cy - 76, "", anchor="start", rows=["foam"])
    leader(cx - hw + 40, y_shell + 3, cx - hw - 10, y_shell + 54, "", anchor="start", rows=["shell"])
    leader(cx + wx - 4, y_web + t_web - 1, cx + hw - 50, y_web + 62, "", anchor="start", rows=["daisy chain"])
    lines(620, y_web + 120, ["Section across the strap at a tack,",
                             "sewn from the backing side, about",
                             "1 in wide."], fill=MUTED)
    finish(1)


# ============================== STEP 2: hipbelt ===================================================================
def belt_outline(off, n=24):
    a, b = WID / 2, BELT_TIP - WING_HF / 2
    r = WING_HF / 2 + off
    lo = [(-b, -r), (-a, -(2.0 + off)), (a, -(2.0 + off)), (b, -r)]
    arc_r = [(b + r * math.sin(math.pi * k / n), -r * math.cos(math.pi * k / n)) for k in range(1, n)]
    hi = [(b, r), (a, 2.0 + off), (-a, 2.0 + off), (-b, r)]
    arc_l = [(-b - r * math.sin(math.pi * k / n), r * math.cos(math.pi * k / n)) for k in range(1, n)]
    return lo + arc_r + hi + arc_l


def wing_foam(n=24):
    u0, a, b = BELT_PIV + BELT_GAP / 2, WID / 2, BELT_TIP - WING_HF / 2
    r, hv = WING_HF / 2 - FOAM_IN, 2.0 - FOAM_IN
    return ([(u0, -hv), (a, -hv), (b, -r)] + [(b + r * math.sin(math.pi * k / n), -r * math.cos(math.pi * k / n))
                                              for k in range(1, n)] + [(b, r), (a, hv), (u0, hv)])


def step2():
    W, H = 900, 730
    start(W, H, "Step 2: hipbelt. a, sew the lining to the shell all around, leaving an opening along the bottom edge "
                "of the middle; b, slide the three pads in, the wing pads out to the wings; c, fold the opening's "
                "edges in and hold them with basting tape.")
    K = 30.0
    cxm = W / 2

    def belt(oy, face):
        T = lambda p: (cxm + p[0] * K, oy - p[1] * K)
        group(14)
        fill = "url(#chiliD)" if face == "shell" else STRETCH
        add(f'<path d="{path([T(p) for p in belt_outline(0.0)])}" fill="{fill}" stroke="{ULTRA_E}" stroke-width="1.4"/>')
        end()
        return T

    def seam_with_gap(T):
        """The seam all around, inside the edge, open along the bottom of the middle."""
        ring = belt_outline(-0.2, 48)
        # start just right of the opening on the bottom edge, go round, stop just left of it
        bottom_y = -(2.0 - 0.2)
        pts = [(BELT_LH, bottom_y), (WID / 2, bottom_y)] + ring[3:] + ring[:2] + [(-WID / 2, bottom_y), (-BELT_LH, bottom_y)]
        stitch(path([T(p) for p in pts], False))

    # a: lining on, seam all round, the opening along the bottom of the middle
    ay = 140
    panel(20, 40, "a", "Lining to shell all around, an opening left")
    T = belt(ay, "lining")
    seam_with_gap(T)
    o0, o1 = T((-BELT_LH, -2.0)), T((BELT_LH, -2.0))
    dim_h(o0[0], o1[0], o0[1] + 22, "opening, within the L stitch lines (4 3/4)")
    sx_, sy_ = T((8.0, 1.6))
    leader(sx_, sy_, sx_ + 60, ay - 84, "seam, all around", anchor="start")

    # b: the pads in through the opening, the wing pads pushed out to the wings
    by = 380
    panel(20, 262, "b", "Three pads in through the opening")
    T = belt(by, "lining")
    seam_with_gap(T)
    fc = BELT_PIV - BELT_GAP / 2
    group(14)
    pads = [[(-fc, -2 + FOAM_IN), (fc, -2 + FOAM_IN), (fc, 2 - FOAM_IN), (-fc, 2 - FOAM_IN)]]
    pads += [[(s * u, v) for u, v in wing_foam()] for s in (-1, 1)]
    for pd in pads:
        add(f'<path d="{path([T(p) for p in pd])}" fill="{FOAM}" fill-opacity="0.8" stroke="{FOAM_E}" '
            f'stroke-width="1.2" stroke-dasharray="6 3"/>')
    end()
    for s in (-1, 1):
        x0, y0 = T((s * 1.4, 0))
        x1, _ = T((s * 7.0, 0))
        arrow(x0, y0, x1, y0)
        p0, p1 = T((s * BELT_PIV, 2.0)), T((s * BELT_PIV, -2.0))
        add(f'<line x1="{p0[0]:.1f}" y1="{p0[1] - 8:.1f}" x2="{p1[0]:.1f}" y2="{p1[1] + 8:.1f}" stroke="{INK}" '
            f'stroke-width="1" stroke-dasharray="8 3 2 3"/>')
    ox, oy_ = T((0, -2.0))
    arrow(ox, oy_ + 44, ox, oy_ - 12)
    text(ox, oy_ + 60, "in through the opening", size=12.5, anchor="middle")
    hx, hy = T((BELT_PIV, 2.0))
    leader(hx, hy - 8, hx + 30, by - 96, "", rows=["H: 1/2 in gap at each pivot; not sewn", "now: stitched later, in step 18"])
    wx_, wy_ = T((9.5, -0.4))
    leader(wx_, wy_, wx_ + 20, by + 96, "", anchor="end", rows=["wing pad, out to the tip"])
    leader(*T((-1.8, 1.2)), T((-1.8, 1.2))[0] - 60, by - 84, "", anchor="end", rows=["center pad"])

    cut_line(T((-1.0, 2.7)), T((-1.0, -2.7)), (-1, 0))

    # c: section at the opening: both edges turned in like a hem, basting tape between
    cx, cy = 170, 650
    panel(20, 520, "c", "Cross section A–A: the opening's edges in, basting tape between")
    k = 8.0
    t = 6
    foam_h = 60
    # vertical section through the belt's bottom edge: shell on the left (outside), lining on the right (body side)
    xs, xl = cx - 34, cx + 34
    group(14)
    add(f'<rect x="{xs + t:.1f}" y="{cy - foam_h - 30:.1f}" width="{xl - xs - 2 * t:.1f}" height="{foam_h:.1f}" '
        f'fill="{FOAM}" stroke="{FOAM_E}" stroke-width="1"/>')
    # shell: down the outside, then folded in (up) at the edge
    add(f'<path d="M{xs:.1f},{cy - 100:.1f} L{xs:.1f},{cy + 20:.1f} Q{xs:.1f},{cy + 26:.1f} {xs + t:.1f},{cy + 26:.1f} '
        f'L{xs + t + 2:.1f},{cy + 26:.1f} L{xs + t + 2:.1f},{cy - 6:.1f}" fill="none" stroke="#93402A" stroke-width="{t}"/>')
    add(f'<path d="M{xl:.1f},{cy - 100:.1f} L{xl:.1f},{cy + 20:.1f} Q{xl:.1f},{cy + 26:.1f} {xl - t:.1f},{cy + 26:.1f} '
        f'L{xl - t - 2:.1f},{cy + 26:.1f} L{xl - t - 2:.1f},{cy - 6:.1f}" fill="none" stroke="{STRETCH}" stroke-width="{t}"/>')
    end()
    # basting tape between the turned-in edges
    add(f'<rect x="{xs + t + 6:.1f}" y="{cy - 4:.1f}" width="{xl - xs - 2 * t - 12:.1f}" height="24" fill="#E6D9A8" '
        f'stroke="{MUTED}" stroke-width="0.8"/>')
    leader(xs - 3, cy - 60, xs - 50, cy - 70, "", anchor="end", rows=["shell"])
    leader(xl + 3, cy - 80, xl + 60, cy - 96, "", rows=["lining"])
    leader(cx, cy + 8, xl + 60, cy + 10, "", rows=["basting tape between", "the folded-in edges"])
    leader(cx, cy - 60, xl + 60, cy - 54, "", rows=["foam"])
    lines(cx + 260, cy - 70, ["Section through the bottom edge at the opening.",
                              "Step 18's bottom-edge stitching, sewing the belt",
                              "onto the lumbar panel, catches the folded edges",
                              "and closes the opening."], fill=MUTED)
    finish(2)


# ============================== STEP 4: daisy chains onto their bases =============================================
def step4():
    W, H = 900, 500
    start(W, H, "Step 4: daisy chains onto their bases. a, the upper bases: a daisy chain at the front end; b, the "
                "long lower piece: a daisy chain just behind each front corner, the corners marked.")
    K = 29.0
    ww = 0.625 * K

    def webbing(x0, x1, y):
        add(f'<rect x="{x0:.1f}" y="{y - ww / 2:.1f}" width="{x1 - x0:.1f}" height="{ww:.1f}" fill="{WEB}" stroke="{WEB_E}" stroke-width="1"/>')

    def daisy(x0, y):
        """Three loops sewn taut onto the base, front end at x0 + SSD_L: four bar tacks."""
        x1 = x0 + SSD_L * K
        add(f'<rect x="{x0:.1f}" y="{y - ww / 2 + 2:.1f}" width="{x1 - x0:.1f}" height="{ww - 4:.1f}" fill="#3A3A3A" '
            f'stroke="{WEB_E}" stroke-width="1"/>')
        for i in range(4):
            bar_tack(x0 + (x1 - x0) * i / 3 + (4 if i == 0 else -4 if i == 3 else 0), y, ww + 6, 6)

    def seam_zone(x0, x1, y, label, below=True):
        add(f'<rect x="{x0:.1f}" y="{y - ww / 2 - 8:.1f}" width="{x1 - x0:.1f}" height="{ww + 16:.1f}" fill="{INK}" '
            f'fill-opacity="0.08" stroke="{MUTED}" stroke-width="0.8" stroke-dasharray="3 2"/>')
        lines((x0 + x1) / 2, y + (ww / 2 + 26 if below else -ww / 2 - 30), label, anchor="middle")

    # a: an upper base, back corner seam to front corner seam
    y = 120
    x0 = 60
    panel(20, 40, "a", "Upper bases (2): daisy chain at the front end")
    group(8)
    L = DEP + 2 * SA
    webbing(x0, x0 + L * K, y)
    daisy(x0 + (SA + DEP - SSD_L) * K, y)
    end()
    seam_zone(x0, x0 + SA * K, y, ["back corner", "seam"])
    seam_zone(x0 + (SA + DEP) * K, x0 + L * K, y, ["front corner", "seam (21 in)"])
    dim_h(x0 + (SA + DEP - SSD_L) * K, x0 + (SA + DEP) * K, y - ww / 2 - 22, "2 3/4: 3 loops", below=False)
    dim_h(x0 + SA * K, x0 + (SA + DEP) * K, y + ww / 2 + 66, "8 across the side panel")
    # side view of the daisy chain: loops lie flat, sewn taut
    sx, sy = x0 + L * K + 70, y + 2
    add(f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{sx + SSD_L * K:.1f}" y2="{sy:.1f}" stroke="{WEB}" stroke-width="4"/>')
    for i in range(3):
        a0 = sx + SSD_L * K * i / 3
        a1 = sx + SSD_L * K * (i + 1) / 3
        add(f'<path d="M{a0:.1f},{sy - 2:.1f} Q{(a0 + a1) / 2:.1f},{sy - 10:.1f} {a1:.1f},{sy - 2:.1f}" fill="none" '
            f'stroke="{WEB}" stroke-width="3.4"/>')
    for i in range(4):
        tx_ = sx + SSD_L * K * i / 3
        add(f'<rect x="{tx_ - 2:.1f}" y="{sy - 7:.1f}" width="4" height="10" fill="{INK}" fill-opacity="0.6"/>')
    lines(sx + SSD_L * K / 2, sy + 22, ["edge on: flush loops,", "sewn taut"], anchor="middle")
    lines(sx - 20, sy + 70, ["Bar tack at each end and between", "the loops."], fill=MUTED)

    # b: the long lower piece, back corner seam to back corner seam, through both front corner seams
    y = 365
    x0 = 30
    panel(20, 282, "b", "Lower piece: a daisy chain behind each front corner")
    L = SA + DEP + WID + DEP + SA
    k2 = (W - 60) / L
    K_save = K
    K = k2

    def at(u):
        return x0 + u * K

    ww2 = 0.625 * K_save
    group(8)
    add(f'<rect x="{at(0):.1f}" y="{y - ww2 / 2:.1f}" width="{L * K:.1f}" height="{ww2:.1f}" fill="{WEB}" stroke="{WEB_E}" stroke-width="1"/>')
    for c in (SA + DEP, SA + DEP + WID):
        d0 = c - SSD_L if c == SA + DEP else c
        xa, xb = at(d0), at(d0 + SSD_L)
        add(f'<rect x="{xa:.1f}" y="{y - ww2 / 2 + 2:.1f}" width="{xb - xa:.1f}" height="{ww2 - 4:.1f}" fill="#3A3A3A" '
            f'stroke="{WEB_E}" stroke-width="1"/>')
        for i in range(4):
            bar_tack(xa + (xb - xa) * i / 3 + (4 if i == 0 else -4 if i == 3 else 0), y, ww2 + 6, 6)
    end()
    group(20)
    add(f'<rect x="{at(SA + DEP):.1f}" y="{y - ww2 / 2:.1f}" width="{WID * K:.1f}" height="{ww2:.1f}" fill="none" '
        f'stroke="{WEB_E}" stroke-width="1"/>')
    end()
    for c in (SA + DEP, SA + DEP + WID):
        xc = at(c)
        add(f'<line x1="{xc:.1f}" y1="{y - ww2 / 2 - 14:.1f}" x2="{xc:.1f}" y2="{y + ww2 / 2 + 14:.1f}" stroke="{INK}" stroke-width="1.6"/>')
        text(xc, y - ww2 / 2 - 20, "mark: front corner", size=12, anchor="middle")
    for u0, u1 in ((0, SA), (L - SA, L)):
        add(f'<rect x="{at(u0):.1f}" y="{y - ww2 / 2 - 8:.1f}" width="{(u1 - u0) * K:.1f}" height="{ww2 + 16:.1f}" '
            f'fill="{INK}" fill-opacity="0.08" stroke="{MUTED}" stroke-width="0.8" stroke-dasharray="3 2"/>')
    lines(at(SA / 2), y + ww2 / 2 + 26, ["back corner", "seam"], anchor="start")
    lines(at(L - SA / 2), y + ww2 / 2 + 26, ["back corner", "seam"], anchor="end")
    dim_h(at(SA), at(SA + DEP), y + ww2 / 2 + 66, "side, 8")
    dim_h(at(SA + DEP), at(SA + DEP + WID), y + ww2 / 2 + 30, "belly band: across the inside of the front, 11")
    dim_h(at(SA + DEP + WID), at(L - SA), y + ww2 / 2 + 66, "side, 8")
    lines(W / 2, H - 14, ["One piece, 28 in: the lower snowshoe straps' bases and the belly band (step 13 passes it through the front corner seams)."],
          anchor="middle")
    finish(4)


def flap_section(xr, E, y1, y2, rig=True, rig_dash=True):
    """The storm flap in section: folded at E (right), both raw edges rolled under together at xr (left), toward the
    side its bottom layer y2 faces; the Rigilene in its channel beside the fold."""
    s_ = 6.0
    t = 5
    d = (f"M{xr + 0.25 * (E - xr) / 1.5:.1f},{y2 + 2 * s_:.1f} L{xr:.1f},{y2 + 2 * s_:.1f} "
         f"A{(y2 + 2 * s_ - y1) / 2:.1f},{(y2 + 2 * s_ - y1) / 2:.1f} 0 0 1 {xr:.1f},{y1:.1f} "
         f"L{E - (y2 - y1) / 2:.1f},{y1:.1f} A{(y2 - y1) / 2:.1f},{(y2 - y1) / 2:.1f} 0 0 1 {E - (y2 - y1) / 2:.1f},{y2:.1f} "
         f"L{xr + 5:.1f},{y2:.1f} A{s_ / 2:.1f},{s_ / 2:.1f} 0 0 0 {xr + 5:.1f},{y2 + s_:.1f} "
         f"L{xr + 0.25 * (E - xr) / 1.5 - 4:.1f},{y2 + s_:.1f}")
    add(f'<path d="{d}" fill="none" stroke="{GRID_E}" stroke-width="{t + 2}" stroke-linejoin="round"/>')
    add(f'<path d="{d}" fill="none" stroke="#93402A" stroke-width="{t}" stroke-linejoin="round"/>')
    k_ = (E - xr) / (FLAP + FLAP_IN)
    xc = E - FLAP_CH * k_
    if rig:
        add(f'<rect x="{xc + 3:.1f}" y="{y1 + t / 2 + 1.5:.1f}" width="{E - (y2 - y1) / 2 - xc - 3:.1f}" '
            f'height="{y2 - y1 - t - 3:.1f}" rx="1.5" fill="{RIGIL}" '
            + (f'fill-opacity="0.35" stroke="{RIGIL}" stroke-dasharray="3 2"' if rig_dash else f'stroke="#56738A"') + '/>')
    return xc


# ============================== STEP 5: storm flap ================================================================
def step5():
    W, H = 900, 560
    start(W, H, "Step 5: storm flap. Fold the UltraGrid strip in half along its length and sew the Rigilene channel "
                "5/8 in from the fold, through both layers; press the raw edges 1/4 in under together. The Rigilene "
                "goes in at step 10.")
    # a: the strip, opened flat, broken in the middle
    K = 24.0
    x0, x1, yt = 60, 840, 110
    hh = 2 * (FLAP + FLAP_IN + 0.25) * K                                   # 3 1/2 in, cut
    xb = (x0 + x1) / 2
    panel(20, 40, "a", "The strip, opened flat (it runs ~36 in: broken here)")
    zz_t = f"L{xb - 6:.1f},{yt:.1f} L{xb + 2:.1f},{yt - 6:.1f} L{xb + 10:.1f},{yt:.1f}"
    zz_b = f"L{xb + 10:.1f},{yt + hh:.1f} L{xb + 2:.1f},{yt + hh + 6:.1f} L{xb - 6:.1f},{yt + hh:.1f}"
    add(f'<path d="M{x0:.1f},{yt:.1f} {zz_t} L{x1:.1f},{yt:.1f} L{x1:.1f},{yt + hh:.1f} {zz_b} L{x0:.1f},{yt + hh:.1f} Z" '
        f'fill="url(#chiliD)" stroke="{GRID_E}" stroke-width="1.4"/>')
    add(f'<rect x="{xb - 3:.1f}" y="{yt - 8:.1f}" width="10" height="{hh + 16:.1f}" fill="{PAPER}"/>')
    ym = yt + hh / 2
    for y_, dash in ((ym, "10 3 2 3"), (yt + 0.25 * K, "10 3 2 3"), (yt + hh - 0.25 * K, "10 3 2 3")):
        for xa, xz in ((x0, xb - 3), (xb + 7, x1)):
            add(f'<line x1="{xa:.1f}" y1="{y_:.1f}" x2="{xz:.1f}" y2="{y_:.1f}" stroke="{THREAD}" stroke-width="1.1" stroke-dasharray="{dash}"/>')
    for xe in (x0 + 0.5 * K, x1 - 0.5 * K):
        add(f'<line x1="{xe:.1f}" y1="{yt:.1f}" x2="{xe:.1f}" y2="{yt + hh:.1f}" stroke="{THREAD}" stroke-width="1.1" stroke-dasharray="10 3 2 3"/>')
    for y_ in (ym - FLAP_CH * K, ym + FLAP_CH * K):
        for xa, xz in ((x0 + 0.5 * K, xb - 3), (xb + 7, x1 - 0.5 * K)):
            stitch(f"M{xa:.1f},{y_:.1f} L{xz:.1f},{y_:.1f}", w=1.4)
    leader(x0 + 160, ym, x0 + 140, yt + hh + 50, "", rows=["fold: the flap's outer edge"])
    leader(x0 + 330, ym - FLAP_CH * K, x0 + 360, yt + hh + 50, "", rows=["channel, 5/8 each side of the fold:", "one line, sewn once it's folded"])
    leader(x1 - 150, yt + 0.25 * K, x1 - 170, yt - 34, "", anchor="end", rows=["raw edges: press 1/4 under, together"])
    leader(x1 - 0.5 * K, yt + hh - 10, x1 - 10, yt + hh + 50, "", anchor="end", rows=["ends: turn under 1/2", "at the tacks (step 11)"])

    # b: section, folded
    k = 150.0
    E, y1 = 640, 410
    xr = E - (FLAP + FLAP_IN) * k
    panel(20, 300, "b", "Cross section A\u2013A, folded")
    xc = flap_section(xr, E, y1, y1 + 18)
    thread_through(xc, y1 - 8, y1 + 26)
    dim_h(xr, E, y1 + 64, f"1 1/2 finished")
    leader(xc, y1 - 8, xc - 50, y1 - 60, "", anchor="end", rows=["channel stitch, 5/8 from", "the fold, both layers"])
    leader(E - 30, y1 + 9, E + 50, y1 + 50, "", rows=["Rigilene, 1/2 in:", "in at step 10 (dashed)"])
    leader(E, y1 + 9, E + 60, y1 - 30, "", rows=["fold: the outer edge"])
    leader(xr + 4, y1 + 26, xr - 30, y1 + 70, "", anchor="end", rows=["raw edges rolled 1/4", "under together; they", "lie on the door (step 8)"])
    lines(500, H - 30, ["Not to scale through the thickness."], fill=MUTED)
    finish(5)


# ============================== STEP 6: door pocket ===============================================================
def step6():
    W, H = 900, 660
    start(W, H, "Step 6: door pocket. a, the piece flat with its folds; b, cross section A\u2013A of it "
                "wrapped into a flat tube, each end's raw edge tucked back and folded under onto a zip tape, two rows "
                "on each; c, the finished pocket, the zip's stops 1/2 in inside the side seams; d, the side seams, sewn "
                "inside out with the zip open, then turned through the zip.")
    _up = PK_TOPA + PK_ZIP - PK_GAP
    _front = PKT_H - PK_ZIP - PK_GAP
    _end = PK_HEM + PK_TUCK
    PKW, PKH = 2 * PKT_HW + 2 * SA, 2 * _end + _up + (PK_TOPA + PKT_H) + _front
    ys = [_end, _end + _front, _end + _front + PK_TOPA + PKT_H, PKH - _end]   # fold onto zip, bottom fold, top fold, fold

    # a: flat
    K = 24.0
    x0, y0 = 50, 86
    Y = lambda v: y0 + (PKH - v) * K          # v up from the bottom cut end
    panel(20, 40, "a", "Flat: folds")
    group(16)
    add(f'<rect x="{x0}" y="{Y(PKH):.1f}" width="{PKW * K:.1f}" height="{PKH * K:.1f}" fill="{ULTRA}" stroke="{ULTRA_E}" stroke-width="1.4"/>')
    end()
    for xs in (x0 + SA * K, x0 + (PKW - SA) * K):
        stitch(f"M{xs:.1f},{Y(PKH):.1f} L{xs:.1f},{Y(0):.1f}", color=THREAD, dash="2 3", w=1)
    for v, lab in ((ys[1], ["bottom fold"]), (ys[2], ["top fold: in the", "hinge seam"])):
        add(f'<line x1="{x0 - 8}" y1="{Y(v):.1f}" x2="{x0 + PKW * K + 8:.1f}" y2="{Y(v):.1f}" stroke="{INK}" '
            f'stroke-width="1.1" stroke-dasharray="10 3 2 3"/>')
        lines(x0 + PKW * K + 12, Y(v) + 4, lab, size=12.5, fill=INK)
    for v in (ys[0], ys[3]):
        add(f'<line x1="{x0 + (PKW - PKZ) / 2 * K:.1f}" y1="{Y(v):.1f}" x2="{x0 + (PKW + PKZ) / 2 * K:.1f}" y2="{Y(v):.1f}" '
            f'stroke="{THREAD}" stroke-width="1.6" stroke-dasharray="3 2"/>')
    for v in (PK_TUCK, PKH - PK_TUCK):         # each raw edge tucks back first
        add(f'<line x1="{x0 + SA * K:.1f}" y1="{Y(v):.1f}" x2="{x0 + (PKW - SA) * K:.1f}" y2="{Y(v):.1f}" stroke="{INK}" '
            f'stroke-width="0.9" stroke-dasharray="6 3 2 3"/>')
    leader(x0 + PKW * K - 26, Y(ys[3]), x0 + PKW * K + 12, Y(ys[3]) - 40, "", rows=["ends: tuck 1/4, then", "fold 3/8 onto the zip"])
    leader(x0 + PKW * K - 26, Y(ys[0]), x0 + PKW * K + 12, Y(ys[0]) + 16, "", rows=["ends: tuck 1/4, then", "fold 3/8 onto the zip"])
    lines(x0 + 2, Y(0) + 22, ["side seams: dotted, 1/2 in"], fill=MUTED)

    # b: cross section A-A, through the wrapped pocket: the cut ends meet on the front face at the zip, each folded
    # 3/8 under (to the inside) and laid on its tape, two rows of topstitching through fold, allowance and tape
    k = 52.0
    panel(330, 40, "b", "Cross section A\u2013A, wrapped")
    gap = 44                                   # between the back and front faces, for clarity
    xb = 400
    xf = xb + gap
    top_y = 92
    hinge_y = top_y + PK_TOPA * k
    bot_y = hinge_y + PKT_H * k
    zy = hinge_y + PK_ZIP * k                 # the zip, 3/4 below the hinge seam
    eu, el = zy - PK_GAP * k, zy + PK_GAP * k # the folded edges either side of the teeth
    t = 6
    r = gap / 2
    lp = t + 3                                 # layer pitch: face, tucked raw edge, turned-under allowance
    xm = xf - lp                               # the tucked raw edges, between the face and the allowance
    xa = xf - 2 * lp                           # the turned-under allowances
    fr, fr2 = lp, lp / 2
    group(16)                                  # the zip first: its tapes inside the allowances, its teeth in the gap
    xt = xa - t / 2 - 2.5
    add(f'<line x1="{xt:.1f}" y1="{zy - ZIP_TAPE * k:.1f}" x2="{xt:.1f}" y2="{zy + ZIP_TAPE * k:.1f}" stroke="#2A2C30" stroke-width="3"/>')
    add(f'<rect x="{xt - 3:.1f}" y="{zy - TEETH * k:.1f}" width="{xf + t / 2 - xt + 3:.1f}" height="{2 * TEETH * k:.1f}" rx="3" '
        f'fill="{HW}" stroke="#2A2C30"/>')
    end()
    group(16)
    d1 = (f"M{xm:.1f},{el + (ZFOLD - PK_TUCK) * k:.1f} L{xm:.1f},{el + ZFOLD * k:.1f} "
          f"A{fr2:.1f},{fr2:.1f} 0 0 1 {xa:.1f},{el + ZFOLD * k:.1f} "
          f"L{xa:.1f},{el:.1f} A{fr:.1f},{fr:.1f} 0 0 1 {xf:.1f},{el:.1f} "
          f"L{xf:.1f},{bot_y - r:.1f} A{r:.1f},{r:.1f} 0 0 1 {xb:.1f},{bot_y - r:.1f} "
          f"L{xb:.1f},{top_y + r:.1f} A{r:.1f},{r:.1f} 0 0 1 {xf:.1f},{top_y + r:.1f} "
          f"L{xf:.1f},{eu:.1f} A{fr:.1f},{fr:.1f} 0 0 1 {xa:.1f},{eu:.1f} L{xa:.1f},{eu - ZFOLD * k:.1f} "
          f"A{fr2:.1f},{fr2:.1f} 0 0 1 {xm:.1f},{eu - ZFOLD * k:.1f} L{xm:.1f},{eu - (ZFOLD - PK_TUCK) * k:.1f}")
    layer(d1, ULTRA, ULTRA_E, t)
    end()
    rows_y = [eu - 0.1875 * k, eu - 0.3125 * k, el + 0.1875 * k, el + 0.3125 * k]   # two rows on each tape, on the tuck
    for ys_ in rows_y:
        add(f'<line x1="{xt - 5:.1f}" y1="{ys_:.1f}" x2="{xf + t / 2 + 4:.1f}" y2="{ys_:.1f}" stroke="{INK}" stroke-width="3.4"/>')
        add(f'<line x1="{xt - 5:.1f}" y1="{ys_:.1f}" x2="{xf + t / 2 + 4:.1f}" y2="{ys_:.1f}" stroke="{THREAD}" stroke-width="1.6"/>')
    add(f'<line x1="{xb - 30:.1f}" y1="{hinge_y:.1f}" x2="{xf + 30:.1f}" y2="{hinge_y:.1f}" stroke="{INK}" stroke-width="1" stroke-dasharray="10 3 2 3"/>')
    text(xb - 34, hinge_y - 6, "hinge seam", size=12, anchor="end")
    dvx = xb - 18                              # 3/4 from the hinge seam down to the zip
    add(f'<line x1="{dvx:.1f}" y1="{hinge_y:.1f}" x2="{dvx:.1f}" y2="{zy:.1f}" stroke="{INK}" stroke-width="1"/>')
    for yq in (hinge_y, zy):
        add(f'<line x1="{dvx - 5:.1f}" y1="{yq:.1f}" x2="{dvx + 5:.1f}" y2="{yq:.1f}" stroke="{INK}" stroke-width="1"/>')
    text(dvx - 8, (hinge_y + zy) / 2 + 8, "3/4", size=12, anchor="end")
    leader(xf + t / 2 + 2, zy, xf + 50, zy - 40, "", rows=["zip, 6 in"])
    leader(xf + t / 2 + 4, rows_y[3], xf + 50, rows_y[3] + 34, "", rows=["raw edges tucked 1/4,", "folded 3/8 onto the", "tapes; two rows each"])
    leader(xb, (hinge_y + bot_y) / 2 + 40, xb - 6, bot_y + 54, "", anchor="end", rows=["back face,", "on the door"])
    leader(xf, bot_y - 30, xf + 24, bot_y + 30, "", rows=["front face"])

    # c: finished, front face: side seams close both ends, the zip's stops just inside them
    K = 27.0
    cx0, cy0 = 640, 110
    panel(620, 40, "c", "Finished, right side out")
    group(16)
    add(f'<rect x="{cx0}" y="{cy0}" width="{2 * PKT_HW * K:.1f}" height="{PKT_H * K:.1f}" fill="{ULTRA}" stroke="{ULTRA_E}" stroke-width="1.4"/>')
    zyc = cy0 + PK_ZIP * K
    sL, sR = cx0 + 0.5 * K, cx0 + (2 * PKT_HW - 0.5) * K       # the stops, 1/2 in inside the side seams
    add(f'<line x1="{cx0:.1f}" y1="{zyc:.1f}" x2="{cx0 + 2 * PKT_HW * K:.1f}" y2="{zyc:.1f}" stroke="#2A2C30" stroke-width="12"/>')
    add(f'<line x1="{sL:.1f}" y1="{zyc:.1f}" x2="{sR:.1f}" y2="{zyc:.1f}" stroke="{HW}" stroke-width="3.4" stroke-dasharray="2 1.6"/>')
    for xs in (sL, sR):
        add(f'<rect x="{xs - 3:.1f}" y="{zyc - 7:.1f}" width="6" height="14" fill="{HW}" stroke="#2A2C30"/>')
    end()
    text(cx0 + 1.6 * K, cy0 - 8, "top fold", size=12, anchor="middle", fill=MUTED)
    xc_ = cx0 + 4.6 * K                        # the section's cut, through the pocket's face and the zip
    cut_line((xc_, cy0 - 14), (xc_, cy0 + PKT_H * K + 14), (1, 0))
    dim_h(cx0, cx0 + 2 * PKT_HW * K, cy0 + PKT_H * K + 44, f"{frac(2 * PKT_HW)} x {frac(PKT_H)}")
    leader(sL, zyc + 7, cx0 + 20, cy0 + PKT_H * K + 90, "", rows=["zip stops 1/2 inside", "the side seams"])
    leader(cx0 + 0.2 * K, zyc + 4, cx0 + 20, cy0 + PKT_H * K + 138, "",
           rows=["bare tape tails run on", "into the seams"])

    # d: the side seams, sewn inside out, the zip open to turn it through
    K = 30.0
    dx0, dy0 = 90, 480
    panel(20, 430, "d", "Side seams: inside out, the zip open")
    dw, dh = (2 * PKT_HW + 2 * SA) * K, PKT_H * K
    cc = 0.35 * K                               # corners clipped
    outline = [(dx0 + cc, dy0), (dx0 + dw - cc, dy0), (dx0 + dw, dy0 + cc), (dx0 + dw, dy0 + dh - cc), (dx0 + dw - cc, dy0 + dh),
               (dx0 + cc, dy0 + dh), (dx0, dy0 + dh - cc), (dx0, dy0 + cc)]
    group(16)
    add(f'<path d="{path(outline)}" fill="#5A5D63" stroke="{ULTRA_E}" stroke-width="1.4"/>')
    zyd = dy0 + PK_ZIP * K
    add(f'<line x1="{dx0 + 0.25 * K:.1f}" y1="{zyd:.1f}" x2="{dx0 + dw - 0.25 * K:.1f}" y2="{zyd:.1f}" stroke="#2A2C30" stroke-width="12"/>')
    dL, dR = dx0 + (SA + 0.5) * K, dx0 + dw - (SA + 0.5) * K
    xsl = dL + 0.45 * (dR - dL)                 # the slider, pulled part way: open from it to the far stop
    add(f'<line x1="{dL:.1f}" y1="{zyd:.1f}" x2="{xsl:.1f}" y2="{zyd:.1f}" stroke="{HW}" stroke-width="3.4" stroke-dasharray="2 1.6"/>')
    add(f'<path d="M{xsl:.1f},{zyd:.1f} L{dR:.1f},{zyd - 5:.1f} L{dR:.1f},{zyd + 5:.1f} Z" fill="{PAPER}" stroke="#2A2C30"/>')
    for yy_ in (zyd - 4, zyd + 4):
        add(f'<line x1="{xsl + 10:.1f}" y1="{yy_:.1f}" x2="{dR:.1f}" y2="{yy_ + (2 if yy_ > zyd else -2):.1f}" stroke="{HW}" stroke-width="2" stroke-dasharray="2 1.6"/>')
    add(f'<rect x="{xsl - 12:.1f}" y="{zyd - 8:.1f}" width="14" height="16" rx="2" fill="#2E2E2E" stroke="#000"/>')
    for xs in (dL, dR):
        add(f'<rect x="{xs - 3:.1f}" y="{zyd - 7:.1f}" width="6" height="14" fill="{HW}" stroke="#2A2C30"/>')
    for x_ in (SA, SA - 0.125, 2 * PKT_HW + SA, 2 * PKT_HW + SA + 0.125):   # two rows each side: 1/2 and 3/8 from the edge
        stitch(f"M{dx0 + x_ * K:.1f},{dy0 + 4:.1f} L{dx0 + x_ * K:.1f},{dy0 + dh - 4:.1f}", w=1.4)
    end()
    text(dx0 + dw / 2, dy0 - 8, "top fold", size=12, anchor="middle", fill=MUTED)
    text(dx0 + dw / 2, dy0 + dh + 18, "bottom fold", size=12, anchor="middle", fill=MUTED)
    rx_ = dx0 + dw + 30
    leader(dx0 + dw - SA * K, dy0 + dh - 20, rx_, dy0 + dh - 10, "", rows=["side seams: a plain seam at 1/2, a", "second row 1/8 outside it; the tape", "tails caught, no teeth or stops"])
    leader(xsl + 40, zyd + 3, rx_, dy0 + 20, "", rows=["open the zip first"])
    leader(dx0 + dw - cc / 2, dy0 + cc / 2, rx_ + 250, dy0 - 10, "", rows=["corners clipped,", "allowances trimmed"])
    lines(rx_ + 210, dy0 + 56, ["Then turn it right side out", "through the zip and push the", "corners out."], fill=MUTED)
    finish(6)


# ============================== STEP 7: zip onto the front's opening ==============================================
FRONT_LO, FRONT_HI = 2.0 - SA, 22.0 + SA        # the front's cut edges: the Cordura seam and the band seam


def match_mark(x, y):
    """A match mark: drawn on the fabric, not cut."""
    add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{INK}" stroke="{PAPER}" stroke-width="1"/>')


def front_opening(T, fill=ULTRA):
    """The front panel, cut, with its U opening: cut on the zip line, narrowing 3/8 round the curve, closed SA below
    the hinge line."""
    xw = WID / 2 + SA
    outer = [T((-xw, FRONT_HI)), T((xw, FRONT_HI)), T((xw, FRONT_LO)), T((-xw, FRONT_LO))]
    hole = [T(p) for p in u_pts(ZX, ZT - SA, flare=-FLARE)]
    add(f'<path d="{path(outer)} {path(hole)}" fill="{fill}" fill-rule="evenodd" stroke="{ULTRA_E}" stroke-width="1.4"/>')


def front_finished(T, x_half, h_top, h_bot, fill="#5A5D63"):
    """The front after step 7, cropped: its edge folded onto the zip, so the opening is the zip line, closed at the
    hinge line; with the hinge line marked across."""
    outer = [T((-x_half, h_top)), T((x_half, h_top)), T((x_half, h_bot)), T((-x_half, h_bot))]
    hole = [T(p) for p in u_pts(ZX, ZT)]
    group(17)
    add(f'<path d="{path(outer)} {path(hole)}" fill="{fill}" fill-rule="evenodd" stroke="{ULTRA_E}" stroke-width="1.2"/>')
    end()


def hinge_mark(T, x_half):
    y_ = T((0, ZT))[1]
    add(f'<line x1="{T((-x_half, 0))[0]:.1f}" y1="{y_:.1f}" x2="{T((x_half, 0))[0]:.1f}" y2="{y_:.1f}" stroke="{THREAD}" '
        f'stroke-width="1.1" stroke-dasharray="10 3 2 3"/>')
    return y_


def step7():
    W, H = 900, 520
    start(W, H, "Step 7: zip onto the front's opening. a, the zip along the U opening, the front's edge folded 3/8 "
                "under onto the tape, its fold meeting the teeth round the curve; b, cross section across the edge.")
    K = 19.0
    ox, oy = 190, 66
    T = lambda p: (ox + p[0] * K, oy + (FRONT_HI - p[1]) * K)
    panel(20, 40, "a", "The front's edge onto the zip")
    group(3)
    zip_path(path([T(p) for p in u_pts(ZX, ZT)], close=False), w=2 * ZIP_TAPE * K)
    end()
    group(17)
    front_opening(T)
    stitch(path([T(p) for p in u_pts(ZX + ZFOLD + 0.08, ZT, flare=-FLARE)], close=False))
    end()
    add(f'<path d="{path([T(p) for p in u_pts(ZX + ZFOLD, ZT, flare=-FLARE)], close=False)}" fill="none" stroke="{THREAD}" '
        f'stroke-width="1" stroke-dasharray="10 3 2 3"/>')
    for sg in (-1, 1):
        match_mark(*T((sg * (ZX - FLARE + 0.2), ZC)))
    nx, ny = T((-(ZX - FLARE + 0.2), ZC))
    leader(nx + 2, ny, nx + 40, ny - 50, "", rows=["match mark:", "the curve starts"])
    ax, ay = T((ZX, 14.0))
    leader(ax - 6, ay, ox, ay - 40, "", anchor="middle", rows=["zip, 36 in, closed", "end, #10 molded"], dy=-24)
    fx, fy = T((ZX + ZFOLD + 0.08 - FLARE * flare_at(11.0), 11.0))
    leader(fx, fy, fx + 70, fy + 10, "", rows=["fold 3/8 under", "and topstitch"])
    bx_, by_ = T((0.7 * ZR, ZC - 0.71 * ZR))
    lx_, ly_ = T((0, 7.4))
    leader(bx_ - 4, by_ - 4, lx_ + 52, ly_ + 34, "")
    lines(lx_, ly_, ["cut narrows 3/8 here:", "fold meets the teeth,", "zip on edge"], size=12.5, fill=INK, anchor="middle")
    h0, h1 = T((-ZX - 0.4, ZT)), T((ZX + 0.4, ZT))
    add(f'<line x1="{h0[0]:.1f}" y1="{h0[1]:.1f}" x2="{h1[0]:.1f}" y2="{h1[1]:.1f}" stroke="{THREAD}" stroke-width="1" stroke-dasharray="10 3 2 3"/>')
    leader(h1[0] - 4, h1[1], T((WID / 2 + SA, 0))[0] + 18, h1[1] - 22, "", rows=["hinge line [19 1/4]:", "the zip ends here"])

    cut_line(T((ZX - 1.2, 12.5)), T((WID / 2 + SA + 0.9, 12.5)), (0, 1))

    # b: section across the opening's edge
    k = 170.0
    sx, sy = 600, 230                      # the teeth
    panel(470, 40, "b", "Cross section A\u2013A, across the edge")
    t = 8
    zip_section(sx, sy + 12, k, tape_l=True, tape_r=True)
    group(17)
    xf = sx + ZFOLD * k                    # the fold
    d = (f"M{sx + 1.6 * k:.1f},{sy:.1f} L{xf:.1f},{sy:.1f} A{t / 2 + 1:.1f},{t / 2 + 1:.1f} 0 0 0 {xf:.1f},{sy + t + 2:.1f} "
         f"L{xf + ZFOLD * k:.1f},{sy + t + 2:.1f}")
    layer(d, ULTRA, ULTRA_E, t)
    end()
    thread_through(xf + 0.12 * k, sy - t, sy + 22)
    dim_h(sx, xf, sy - 34, "3/8", below=False)
    leader(sx + 1.2 * k, sy, sx + 0.7 * k, sy - 70, "", rows=["front, outer face up"])
    leader(xf + 0.12 * k, sy + 22, xf + 60, sy + 80, "", rows=["topstitch through the fold", "and the tape"])
    leader(sx, sy + 18, sx - 30, sy + 80, "", anchor="end", rows=["teeth: the zip line;", "the edge was cut here"])
    leader(sx - ZIP_TAPE * k + 10, sy + 12, sx - ZIP_TAPE * k - 10, sy - 40, "", anchor="end", rows=["other tape: the door", "and storm flap (step 8)"])
    lines(470, sy + 170, ["The door goes on the other tape (step 8). The zip's end", "stops sit 1/8 above the hinge line.", "",
                          "Down the sides, as here, the zip lies flat. Round the", "curve the front's fold comes in to the teeth and the zip",
                          "turns up on edge: the fold is the zip's length, so", "nothing is eased."], fill=MUTED)
    finish(7)


# ============================== STEP 8: door and storm flap onto the zip ==========================================
def step8():
    W, H = 900, 560
    start(W, H, "Step 8: door and storm flap onto the zip's other tape, in one seam. a, the door's flare: its fold "
                "the zip's length, the match marks lined up, the flap laid over its edge; b, cross section: the door folded 3/8 under onto the "
                "tape, the flap's rolled edge over the door's fold, two rows through all three.")
    K = 19.0
    ox, oy = 210, 70
    T = lambda p: (ox + p[0] * K, oy + (ZT + 0.8 - p[1]) * K)
    panel(20, 40, "a", "The door's flare: line up the match marks, no easing")
    front_finished(T, ZX + 1.3, ZT + 0.75, ZB - 1.0)
    group(3)
    door = [T(p) for p in u_pts(ZX - ZFOLD, ZT + SA, flare=FLARE)]
    add(f'<path d="{path(door)}" fill="{ULTRA}" stroke="{ULTRA_E}" stroke-width="1.4"/>')
    end()
    group(5)
    FT8 = ZT + FLAP_TACK + 0.125                # the flap runs on above the hinge line, to its tacks (step 11)
    band = [T(p) for p in u_pts(ZX + FLAP, FT8, flare=FLARE)] + [T(p) for p in u_pts(ZX - FLAP_IN, FT8, flare=FLARE)][::-1]
    add(f'<path d="{path(band)}" fill="url(#chiliD)" fill-opacity="0.85" stroke="{GRID_E}" stroke-width="1.2"/>')
    stitch(path([T(p) for p in u_pts(ZX - ZFOLD - 0.1, ZT, flare=FLARE)], close=False))
    stitch(path([T(p) for p in u_pts(ZX - ZFOLD - 0.2, ZT, flare=FLARE)], close=False))
    end()
    add(f'<path d="{path([T(p) for p in u_pts(ZX, ZT)], close=False)}" fill="none" stroke="{THREAD}" stroke-width="1.2" '
        f'stroke-dasharray="10 3 2 3"/>')
    for sg in (-1, 1):
        match_mark(*T((sg * (ZX + FLAP + FLARE * flare_at(ZC) + 0.3), ZC)))
    R_ = ZX + FLARE + FLAP + 0.45
    arc = [T((R_ * math.cos(t), ZC + R_ * math.sin(t))) for t in (math.pi + math.pi * k / 40 for k in range(0, 41))]
    add(f'<path d="{path(arc, close=False)}" fill="none" stroke="{INK}" stroke-width="1.4"/>')
    bx_, by_ = arc[28]
    leader(bx_, by_, bx_ + 60, by_ + 26, "", rows=["mark to mark the zip turns", "on edge; the door stands", "proud round the curve"])
    nx, ny = T((ZX + FLAP + FLARE * flare_at(ZC) + 0.3, ZC))
    leader(nx + 4, ny, nx + 40, ny + 30, "", rows=["match mark"])
    sx_, sy_ = T((ZX + 0.25, 15.0))
    leader(sx_, sy_, sx_ + 90, sy_ - 30, "", rows=["storm flap, over the door's", "edge and out over the zip"])
    dx_, dy_ = T((-1.5, 13.0))
    text(dx_ + 28, dy_, "DOOR", size=12.5, weight=700, anchor="middle", fill=THREAD)
    zx_, zy_ = T((ZX, 17.5))
    leader(zx_, zy_, zx_ + 90, zy_ - 56, "", rows=["the zip line, on the", "teeth (no flare)"])
    hy8 = hinge_mark(T, ZX + 1.3)
    leader(*T((-(ZX + 1.1), ZT)), T((-(ZX + 1.3), 0))[0] - 6, hy8 + 40, "", anchor="end", rows=["hinge line;", "the flap runs", "on past it to", "its tacks", "(step 11)"])

    cut_line(T((-(ZX + FLAP + 1.0), 12.5)), T((ZX + FLAP + 1.0, 12.5)), (0, 1))

    # b: section across the door's side of the zip, the front (step 7) beyond the teeth
    k = 150.0
    sx, sy = 690, 270
    panel(500, 40, "b", "Cross section A\u2013A, at the door's edge")
    t = 8
    zip_section(sx, sy + 24, k)
    xf = sx + ZFOLD * k
    df = (f"M{sx + 1.05 * k:.1f},{sy + 12:.1f} L{xf:.1f},{sy + 12:.1f} A{t / 2 + 1:.1f},{t / 2 + 1:.1f} 0 0 0 {xf:.1f},{sy + t + 14:.1f} "
          f"L{xf + ZFOLD * k:.1f},{sy + t + 14:.1f}")
    add(f'<g opacity="0.45">')
    layer(df, ULTRA, ULTRA_E, t)
    add("</g>")
    group(3)
    xd = sx - ZFOLD * k                    # the door's fold
    yd = sy + 6
    dd = (f"M{sx - 1.25 * k:.1f},{yd:.1f} L{xd:.1f},{yd:.1f} A{t / 2 + 1:.1f},{t / 2 + 1:.1f} 0 0 1 {xd:.1f},{yd + t + 2:.1f} "
          f"L{xd - ZFOLD * k:.1f},{yd + t + 2:.1f}")
    layer(dd, ULTRA, ULTRA_E, t)
    end()
    group(5)                               # the flap on top: rolled edge over the door's fold, out over the zip
    yb = yd - t / 2 - 18
    flap_section(sx - FLAP_IN * k, sx + FLAP * k, yb - 18, yb)
    end()
    for xs_ in (sx - 0.45 * k, sx - 0.58 * k):
        thread_through(xs_, yb - 26, sy + 32)
    leader(sx - 1.1 * k, yd, sx - 1.25 * k, yd + 70, "", rows=["door, folded", "3/8 under"])
    leader(sx + 0.3 * k, yb - 18, W - 15, yb - 96, "", anchor="end", rows=["storm flap, lying out over the zip"])
    leader(sx + (FLAP - 0.3) * k, yb - 9, W - 15, yb - 56, "", anchor="end", rows=["Rigilene channel:", "in at step 10"])
    leader(sx - 0.66 * k, yb + 6, sx - 1.25 * k, yb - 60, "", anchor="end", rows=["flap's rolled edge,", "over the door's fold"])
    leader(sx - 0.52 * k, sy + 32, sx - 0.15 * k, sy + 80, "", rows=["two rows: flap,", "door and tape"])
    leader(sx + 0.85 * k, sy + 18, sx + 0.7 * k, sy + 110, "", rows=["front (step 7)"])
    lines(500, H - 52, ["Along the sides the flap lies out over the zip, as here.", "Round the bottom, where the zip stands on edge, it",
                        "hangs down over it, or pops up for access."], fill=MUTED)
    finish(8)


# ============================== STEP 9: hinge seam ================================================================
def step9():
    W, H = 900, 560
    start(W, H, "Step 9: hinge seam, double-welted with the door as A. a, inside view: the pocket hangs from the seam's "
                "second row; b, cross section: the plain seam, the allowances rolled down onto the door, the pocket's top "
                "fold slid up under them, and the second row through the door, the pocket and the roll.")
    K = 20.0
    ox, oy = 210, 76
    T = lambda p: (ox + p[0] * K, oy + (FRONT_HI - p[1]) * K)
    panel(20, 40, "a", "Inside view: the pocket on the hinge seam")
    lines(50, 60, ["seen from inside the pack, door closed"])
    group(17)
    front_opening(T)
    end()
    zip_path(path([T(p) for p in u_pts(ZX, ZT)], close=False), w=2 * ZIP_TAPE * K)
    group(3)
    door = [T(p) for p in u_pts(ZX - ZFOLD, ZT, flare=FLARE)]
    add(f'<path d="{path(door)}" fill="#3A3D42" stroke="{ULTRA_E}" stroke-width="1.4"/>')
    end()
    group(16)
    add(f'<rect x="{T((-PKT_HW, 0))[0]:.1f}" y="{T((0, ZT))[1]:.1f}" width="{2 * PKT_HW * K:.1f}" height="{PKT_H * K:.1f}" '
        f'fill="{ULTRA}" stroke="{ULTRA_E}" stroke-width="1.4"/>')
    zy = T((0, ZT - PK_ZIP))[1]
    hw_ = ZX - ZFOLD                           # the seam runs between the door's folds
    add(f'<rect x="{T((-hw_, 0))[0]:.1f}" y="{T((0, ZT))[1]:.1f}" width="{2 * hw_ * K:.1f}" height="{0.3125 * K:.1f}" fill="#5A5D63" '
        f'stroke="{ULTRA_E}"/>')               # the front's allowance, rolled down over the pocket's top
    stitch(f"M{T((-hw_, 0))[0]:.1f},{T((0, ZT - 0.25))[1]:.1f} L{T((hw_, 0))[0]:.1f},{T((0, ZT - 0.25))[1]:.1f}", w=1.4, dash="3 2")
    add(f'<line x1="{T((-PKT_HW, 0))[0]:.1f}" y1="{zy:.1f}" x2="{T((PKT_HW, 0))[0]:.1f}" y2="{zy:.1f}" stroke="#2A2C30" stroke-width="10"/>')
    add(f'<line x1="{T((-PKT_HW + 0.5, 0))[0]:.1f}" y1="{zy:.1f}" x2="{T((PKT_HW - 0.5, 0))[0]:.1f}" y2="{zy:.1f}" stroke="{HW}" '
        f'stroke-width="2.8" stroke-dasharray="2 1.6"/>')                # teeth stop 1/2 in short of the side seams
    end()
    hy = T((0, ZT))[1]
    stitch(f"M{T((-ZX - 0.6, 0))[0]:.1f},{hy:.1f} L{T((ZX + 0.6, 0))[0]:.1f},{hy:.1f}", w=1.8)
    leader(T((PKT_HW + 0.8, 0))[0], hy, T((PKT_HW + 0.8, 0))[0] + 70, hy - 40, "", rows=["hinge seam [19 1/4]"])
    leader(T((hw_ - 0.6, 0))[0], T((0, ZT - 0.25))[1], T((PKT_HW + 0.8, 0))[0] + 70, hy + 30, "",
           rows=["the roll, and row 2", "across the pocket"])
    leader(T((-1.0, 0))[0], hy + 30, T((-ZX - 2, 0))[0] + 10, hy + 70, "", anchor="end", rows=["pocket, zip", "facing you"])
    leader(T((-2.0, 0))[0], T((0, 9))[1], T((-ZX - 2, 0))[0] - 6, T((0, 9))[1] + 20, "", anchor="end", rows=["door"])

    cut_line(T((1.5, FRONT_HI + 0.4)), T((1.5, FRONT_LO - 0.4)), (1, 0))

    # b: section through the hinge seam at the center: the user's double welt, turned so the door (A) runs down and
    # the front (B) up, outside on the left
    panel(470, 40, "b", "Cross section A\u2013A, at the hinge seam")
    at = felled(640, 340, s=2.2, sy=1.5, rot=-90, a_len=62, b_len=25, t=7, a_fills=("#3A3D42",), b_fill=ULTRA, pocket=True, ga=3, gb=17)
    text(560, 76, "outside", size=12.5, fill=MUTED, anchor="middle")
    text(740, 76, "inside", size=12.5, fill=MUTED, anchor="middle")
    leader(*at("A"), at("A")[0] - 50, at("A")[1], "", anchor="end", rows=["door (A)"])
    leader(*at("B"), at("B")[0] + 40, at("B")[1] + 4, "", rows=["front, above the", "opening (B)"])
    leader(*at("Afold"), at("Afold")[0] - 50, at("Afold")[1] - 10, "", anchor="end", rows=["the door's fold"])
    leader(*at("row1"), at("row1")[0] + 30, at("row1")[1] + 16, "", rows=["1: plain seam [19 1/4]"])
    leader(*at("row2"), at("row2")[0] + 30, at("row2")[1] + 14, "", rows=["2: second row, 1/4 below,", "from outside: the door,", "pocket and the front's", "allowance"])
    leader(*at("pfold"), at("pfold")[0] - 70, at("pfold")[1] + 30, "", anchor="end", rows=["pocket's top fold,", "slid up under the roll"])
    leader(*at("pocket"), at("pocket")[0] + 70, at("pocket")[1] + 30, "", rows=["pocket, hanging", "inside the door"])
    lines(470, H - 34, ["Sew 1 from inside with the door closed. Roll the allowances down onto the door, slide the",
                        "pocket's top fold up under them, tape-baste, then sew 2 from outside."], fill=MUTED)
    finish(9)


# ============================== STEP 3: webbing parts =============================================================
def web_line(d, w=7.0):
    """16 mm webbing seen edge on (or narrow), along path d."""
    add(f'<path d="{d}" fill="none" stroke="{WEB_E}" stroke-width="{w + 2:.1f}" stroke-linejoin="round" stroke-linecap="butt"/>')
    add(f'<path d="{d}" fill="none" stroke="{WEB}" stroke-width="{w:.1f}" stroke-linejoin="round" stroke-linecap="butt"/>')


def edge_line(x0, x1, y, label):
    """The seam or folded edge a part's ends go into: a dash-dot line, labelled."""
    add(f'<line x1="{x0:.1f}" y1="{y:.1f}" x2="{x1:.1f}" y2="{y:.1f}" stroke="{INK}" stroke-width="1" stroke-dasharray="10 3 2 3"/>')
    text(x1 + 6, y + 4, label, size=12, fill=MUTED)


def ladder(cx, cy, w=30, h=16):
    """A plastic buckle / ladder lock, face on."""
    add(f'<rect x="{cx - w / 2:.1f}" y="{cy - h / 2:.1f}" width="{w}" height="{h}" rx="3" fill="{HW}" stroke="#2A2C30" stroke-width="1.2"/>')
    add(f'<rect x="{cx - w / 2 + 4:.1f}" y="{cy - h / 2 + 4:.1f}" width="{w - 8}" height="{h - 8}" fill="{PAPER}" stroke="#2A2C30" stroke-width="0.8"/>')


def step3():
    W, H = 900, 690
    start(W, H, "Step 3: webbing parts, each ready to sew in: snowshoe tabs, lifter tab loops with their buckles, the "
                "grab handle, the short loops, the lower strap webbing in its wedge, and the stay sleeves with their "
                "hook-and-loop.")
    K = 44.0
    ww = 0.625 * K

    def loop(x, y, up, tuck, f=None):
        """A loop of 16 mm webbing face on: folded, standing `up` above the edge line at y, its ends `tuck` below."""
        add(f'<path d="M{x - ww / 2:.1f},{y + tuck * K:.1f} L{x - ww / 2:.1f},{y - up * K + 5:.1f} Q{x - ww / 2:.1f},{y - up * K:.1f} '
            f'{x - ww / 2 + 5:.1f},{y - up * K:.1f} L{x + ww / 2 - 5:.1f},{y - up * K:.1f} Q{x + ww / 2:.1f},{y - up * K:.1f} '
            f'{x + ww / 2:.1f},{y - up * K + 5:.1f} L{x + ww / 2:.1f},{y + tuck * K:.1f} Z" fill="{WEB}" stroke="{WEB_E}" stroke-width="1"/>')
        add(f'<rect x="{x - ww / 2:.1f}" y="{y:.1f}" width="{ww:.1f}" height="{tuck * K:.1f}" fill="{PAPER}" fill-opacity="0.45"/>')

    def edge(x0, x1, y, label=None):
        add(f'<line x1="{x0:.1f}" y1="{y:.1f}" x2="{x1:.1f}" y2="{y:.1f}" stroke="{INK}" stroke-width="1" stroke-dasharray="10 3 2 3"/>')
        if label:
            text(x1 + 6, y + 4, label, size=12, fill=MUTED)

    # 1: snowshoe tabs, lying flat: folded in half, ends together
    panel(20, 40, "a", "Snowshoe tabs (4)")
    x0, y = 50, 118
    group(8)
    L = 2.6 * K
    sp = 0.75 * K                              # each end this far from the base's center: one above it, one below
    add(f'<rect x="{x0 - 6:.1f}" y="{y - ww / 2:.1f}" width="{L + 26:.1f}" height="{ww:.1f}" fill="none" stroke="{MUTED}" '
        f'stroke-width="1" stroke-dasharray="4 3"/>')                                     # where the base will lie
    for sg in (-1, 1):
        for w_, c_ in ((ww + 1.6, WEB_E), (ww, WEB)):
            add(f'<line x1="{x0:.1f}" y1="{y + sg * sp:.1f}" x2="{x0 + L:.1f}" y2="{y + sg * 2:.1f}" stroke="{c_}" stroke-width="{w_:.1f}"/>')
    add(f'<circle cx="{x0 + L:.1f}" cy="{y:.1f}" r="{ww / 2 + 2:.1f}" fill="{WEB}" stroke="{WEB_E}"/>')
    end()
    add(f'<line x1="{x0 + SA * K:.1f}" y1="{y - 34:.1f}" x2="{x0 + SA * K:.1f}" y2="{y + 34:.1f}" stroke="{INK}" stroke-width="1" stroke-dasharray="10 3 2 3"/>')
    add(f'<line x1="{x0 + SA * K:.1f}" y1="{y - 40:.1f}" x2="{x0 + SA * K:.1f}" y2="{y + 40:.1f}" stroke="{INK}" stroke-width="1" stroke-dasharray="10 3 2 3"/>')
    text(x0 + L + 30, y - 10, "fold", size=12, fill=MUTED)
    text(x0 + L + 30, y + 10, "base (dashed)", size=11, fill=MUTED)
    lines(x0 - 10, y + 66, ["a loop: its ends 1/2 into the back", "corner seam (S), one just above and", "one just below the base's end; no",
                            "hardware sewn in. The strap's G-hook", "clips on after (step 29)."], fill=INK)

    # 2: lifter tab loops with their buckles
    panel(320, 40, "b", "Lifter tab loops (2)")
    x, y = 380, 160
    group(11)
    loop(x, y, 1.0, 0.5)
    add(f'<rect x="{x - 26:.1f}" y="{y - 1.0 * K - 8:.1f}" width="52" height="20" rx="4" fill="{HW}" stroke="#2A2C30" stroke-width="1.2"/>')
    add(f'<rect x="{x - 20:.1f}" y="{y - 1.0 * K - 3:.1f}" width="40" height="5" fill="{PAPER}" stroke="#2A2C30" stroke-width="0.8"/>')
    end()
    edge(x - 40, x + 40, y)
    lines(x + 48, y - 40, ["buckle on the loop;", "stands 1 above the edge"], fill=INK)
    lines(x + 48, y + 10, ["ends tuck 1/2 under", "the exterior's top fold"], fill=INK)

    # 3: grab handle
    panel(620, 40, "c", "Grab handle (1)")
    x, y = 730, 170
    hx = 1.875 * K
    group(13)
    for sg in (-1, 1):
        add(f'<rect x="{x + sg * hx - ww / 2:.1f}" y="{y - 26:.1f}" width="{ww:.1f}" height="{26 + 0.5 * K:.1f}" fill="{WEB}" stroke="{WEB_E}"/>')
    add(f'<path d="M{x - hx:.1f},{y - 24:.1f} C{x - hx:.1f},{y - 120:.1f} {x + hx:.1f},{y - 120:.1f} {x + hx:.1f},{y - 24:.1f}" '
        f'fill="none" stroke="{WEB_E}" stroke-width="{ww + 2:.1f}"/>')
    add(f'<path d="M{x - hx:.1f},{y - 24:.1f} C{x - hx:.1f},{y - 120:.1f} {x + hx:.1f},{y - 120:.1f} {x + hx:.1f},{y - 24:.1f}" '
        f'fill="none" stroke="{WEB}" stroke-width="{ww:.1f}"/>')
    end()
    edge(x - hx - 30, x + hx + 30, y)
    dim_h(x - hx, x + hx, y + 0.5 * K + 16, "3 3/4 apart, on center")
    lines(x - hx - 30, y + 0.5 * K + 54, ["a full-hand loop; the ends tuck", "1/2 under the top edge's fold"])

    # 4: short loops
    panel(20, 300, "d", "Short loops (6)")
    y = 400
    groups = (((80, 140), 2, ["back top-strap", "loops (2)"]), ((220, 280), 2, ["front top-strap", "loops (2)"]),
              ((360, 420), 19, ["axe shaft", "loops (2)"]))
    for xs, f, lab in groups:
        group(f)
        for x in xs:
            loop(x, y, 0.75, 0.5)
        end()
        lines(sum(xs) / 2, y + 0.5 * K + 22, lab, anchor="middle", fill=INK)
    edge(50, 450, y)
    lines(30, y + 98, ["Each stands 3/4 above its edge. The back pair tuck 1/2",
                       "under the exterior's top fold (step 23); the front pair",
                       "and the axe loops sit in the band seam's allowance (15)."])

    # e: lower strap webbing in its wedge; both ends cut at 45 deg, into the back corner seam together
    panel(500, 300, "e", "Lower strap webbing in its wedge (2)")
    WG_L, WG_W0, WG_W1 = 5.5, 1.75, 1.25          # the pattern's: along the fold, width at the 45 end and at the tip
    k5 = 40.0
    x0, yf = 540, 428                              # the fold's corner at the 45 end; the fold runs along the bottom
    r2 = math.sqrt(2)
    A, B = (x0, yf), (x0 + WG_W0 * k5, yf - WG_W0 * k5)
    C, D = (x0 + WG_L * k5, yf - WG_W1 * k5), (x0 + WG_L * k5, yf)
    wc, ww = yf - WG_W1 * k5 / 2, 0.625 * k5       # the webbing's centerline and width
    web = lambda x1: [(x0 + (yf - (wc - ww / 2)), wc - ww / 2), (x1, wc - ww / 2), (x1, wc + ww / 2), (x0 + (yf - (wc + ww / 2)), wc + ww / 2)]
    group(12)
    add(f'<path d="{path(web(D[0] + 90))}" fill="{WEB}" stroke="{WEB_E}"/>')
    add(f'<path d="{path([A, B, C, D])}" fill="url(#chiliD)" fill-opacity="0.92" stroke="{ULTRA_E}" stroke-width="1.4"/>')
    stitch(path([(B[0] + 7, B[1] + 5), (C[0] - 5, C[1] + 4), (D[0] - 5, D[1] - 4)], close=False))
    add(f'<path d="{path(web(D[0]))}" fill="none" stroke="{THREAD}" stroke-width="1" stroke-dasharray="3 3"/>')
    # the box stitch, no X: round the webbing's edges through the wedge, from the tip to just outside the seam (its
    # near end parallel to the seam line, 1/8 past it)
    by0, by1 = wc - ww / 2 + 2.5, wc + ww / 2 - 2.5
    xs = lambda y: x0 + (yf - y) + 0.625 * k5 * r2
    bx1 = D[0] - 0.125 * k5
    box = [(xs(by0), by0), (bx1, by0), (bx1, by1), (xs(by1), by1)]
    add(f'<path d="{path(box)}" fill="none" stroke="{THREAD}" stroke-width="1.5"/>')
    end()
    sx = x0 + 0.5 * k5 * r2                        # the seam line: 1/2 in from the 45 end, square to it
    sl = f'x1="{sx - 22:.1f}" y1="{yf + 22:.1f}" x2="{sx + WG_W0 * k5 + 22:.1f}" y2="{yf - WG_W0 * k5 - 22:.1f}"'
    add(f'<line {sl} stroke="{PAPER}" stroke-width="3.4" stroke-opacity="0.55"/>')
    add(f'<line {sl} stroke="{INK}" stroke-width="1.2" stroke-dasharray="10 3 2 3"/>')
    add(f'<path d="M{x0 + 46:.1f},{yf - 3:.1f} A46,46 0 0 0 {x0 + 46 / r2 + 2:.1f},{yf - 46 / r2 + 1:.1f}" fill="none" stroke="{THREAD}" stroke-width="1"/>')
    text(x0 + 52, yf - 2, "45\u00b0", size=11, fill=THREAD)
    leader(x0 + 14, yf - 16, x0 - 18, yf + 40, "", anchor="start",
           rows=["45\u00b0 end: 1/2 into the back corner", "seam, the webbing's end with it"])
    leader(bx1 - 30, by0, D[0] - 40, 312, "", anchor="start", rows=["box stitch round the webbing,", "tip to just outside the seam"])
    lines(D[0] + 6, yf + 14, ["webbing out of the tip"], fill=INK)
    lines(x0 - 20, yf + 96, ["Fold it along its long edge over the webbing; cut both ends", "at 45\u00b0. Box-stitch round the webbing, tip to just outside",
                             "the seam, no X; stitch the open edges (dashed); flip it for",
                             "the other corner."])

    # f: stay sleeves
    panel(20, 580, "f", "Stay sleeves (2): hook-and-loop")
    x, y = 60, 640
    group(10)
    add(f'<rect x="{x}" y="{y - 0.5 * K:.1f}" width="{6 * K:.1f}" height="{1.0 * K:.1f}" fill="{WEB}" stroke="{WEB_E}"/>')
    add(f'<rect x="{x + 3 * K:.1f}" y="{y - 0.5 * K + 4:.1f}" width="{3 * K - 4:.1f}" height="{1.0 * K - 8:.1f}" fill="{HW}" '
        f'fill-opacity="0.65" stroke="#2A2C30" stroke-dasharray="2 2"/>')
    end()
    lines(x + 6 * K + 14, y - 6, ["1 in webbing; 3 in of hook-and-loop at the sleeve's top end, and the mating", "3 in on its top flap: a strip whose tail tucks 1 1/2 under the sleeve's top",
                                          "(step 20) and which the top seam catches (step 23)."], fill=INK)
    finish(3)


# ============================== STEP 10: Rigilene into the storm flap =============================================
def frac(v):
    """Inches to the nearest 1/8, written the way a sewist reads a ruler."""
    whole, rem = divmod(round(v * 8), 8)
    if rem == 0:
        return f"{whole}"
    g = math.gcd(rem, 8)
    return (f"{whole} " if whole else "") + f"{rem // g}/{8 // g}"


def _ulen(pts):
    return sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))


def step10():
    W, H = 900, 520
    rl = round((_ulen(u_pts(ZX - ZFOLD, ZT, flare=FLARE)) + 2 * FLAP_TACK) * 4) / 4
    start(W, H, f"Step 10: the Rigilene into the storm flap's channel: cut it to run tack to tack, about {frac(rl)} in, "
                "seal its cut ends, and slide it in from one end of the flap.")
    K = 19.0
    ox, oy = 240, 84
    T = lambda p: (ox + p[0] * K, oy + (ZT + 0.8 - p[1]) * K)
    panel(20, 40, "a", "From outside: the flap round the door, the Rigilene in its channel")
    front_finished(T, ZX + 2.0, ZT + 0.75, ZB - 1.2)
    group(3)
    add(f'<path d="{path([T(p) for p in u_pts(ZX - ZFOLD, ZT, flare=FLARE)])}" fill="{ULTRA}" stroke="{ULTRA_E}" stroke-width="1.4"/>')
    end()
    group(5)
    FT = ZT + FLAP_TACK + 0.125           # the flap's ends, past the tacks above the hinge line
    band = [T(p) for p in u_pts(ZX + FLAP, FT, flare=FLARE)] + [T(p) for p in u_pts(ZX - FLAP_IN, FT, flare=FLARE)][::-1]
    add(f'<path d="{path(band)}" fill="url(#chiliD)" fill-opacity="0.85" stroke="{GRID_E}" stroke-width="1.2"/>')
    end()
    rig = [T(p) for p in u_pts(ZX + FLAP - 0.3, ZT + FLAP_TACK, flare=FLARE)]
    add(f'<path d="{path(rig, close=False)}" fill="none" stroke="{RIGIL}" stroke-opacity="0.7" stroke-width="{0.5 * K:.1f}"/>')
    add(f'<path d="{path(rig, close=False)}" fill="none" stroke="#56738A" stroke-width="1" stroke-dasharray="4 3"/>')
    for sg in (-1, 1):
        ty_ = T((0, ZT + FLAP_TACK))[1]
        xa, xb = T((sg * (ZX - FLAP_IN + 0.1), 0))[0], T((sg * (ZX + FLAP - 0.1), 0))[0]
        add(f'<line x1="{xa:.1f}" y1="{ty_:.1f}" x2="{xb:.1f}" y2="{ty_:.1f}" stroke="{INK}" stroke-width="1.2" stroke-dasharray="4 3"/>')
    hx, hy = T((ZX + FLAP - 0.3, 12.0))
    leader(hx + 4, hy, hx + 110, hy - 30, "", rows=[f"Rigilene, 1/2 in, ~{frac(rl)} in:", "in the channel by the fold"])
    tx, ty = T((ZX + FLAP, ZT + FLAP_TACK))
    leader(tx, ty, tx + 110, ty - 20, "", rows=["tack lines, 3/8 above the hinge", "(step 11): it runs from one", "to the other"])
    hy10 = hinge_mark(T, ZX + 2.0)
    leader(*T((-(ZX + 1.6), ZT)), T((-(ZX + 2.0), 0))[0] - 6, hy10 + 24, "", anchor="end", rows=["hinge line: the", "door's top"])
    bx, by = T((0, ZB - FLARE - FLAP + 0.3))
    leader(bx, by, bx + 150, by + 40, "", rows=["it bends round the U on its", "flat face, the way the zip does"])
    lines(600, 330, ["Seal each cut end: melt it, or cap it.",
                     "", "Slide it in from one top end of the flap,", "with the flap lying flat."], fill=INK)
    finish(10)


# ============================== STEP 11: tack the storm flap over the zip ends ====================================
def step11():
    W, H = 900, 470
    start(W, H, "Step 11: tack the storm flap's top ends down 3/8 in above the hinge line, past the zip's end stops, "
                "through the flap's turned-under end, the Rigilene's end and the zip's bare tape tail under the front, the tail trimmed "
                "just past the tack.")
    K = 60.0
    ox, oy = 380, 190                         # the hinge line, at the right-hand zip end
    T = lambda p: (ox + (p[0] - ZX) * K, oy + (ZT - p[1]) * K)
    panel(20, 40, "a", "One top corner, from outside (both sides alike)")
    group(17)
    add(f'<rect x="{T((ZX - 1.6, 0))[0]:.1f}" y="{T((0, ZT + 1.5))[1]:.1f}" width="{4.2 * K:.1f}" height="{4.7 * K:.1f}" fill="{ULTRA}" stroke="{ULTRA_E}"/>')
    end()
    zip_path(f"M{T((ZX, ZT))[0]:.1f},{T((0, ZT))[1]:.1f} L{T((ZX, ZT - 3.2))[0]:.1f},{T((0, ZT - 3.2))[1]:.1f}", w=2 * ZIP_TAPE * K * 0.6)
    group(3)
    add(f'<rect x="{T((ZX - 1.6, 0))[0]:.1f}" y="{T((0, ZT))[1]:.1f}" width="{(1.6 - ZFOLD) * K:.1f}" height="{3.2 * K:.1f}" fill="#3A3D42" stroke="{ULTRA_E}"/>')
    end()
    tw = 2 * ZIP_TAPE * K * 0.6
    xz = T((ZX, 0))[0]
    y_h, y_s, y_t = T((0, ZT))[1], T((0, ZT + STOP_UP))[1], T((0, ZT + FLAP_TACK + 0.125))[1]   # tail trimmed past the tack
    group(5)
    FT = ZT + FLAP_TACK + 0.125               # the flap's end, past its tack
    fx0, fx1 = T((ZX - FLAP_IN, 0))[0], T((ZX + FLAP, 0))[0]
    yf = T((0, FT))[1]
    add(f'<rect x="{fx0:.1f}" y="{yf:.1f}" width="{fx1 - fx0:.1f}" height="{T((0, ZT - 3.2))[1] - yf:.1f}" fill="url(#chiliD)" '
        f'fill-opacity="0.9" stroke="{GRID_E}" stroke-width="1.4"/>')
    ye = T((0, FT - 0.5))[1]                  # its end, turned under 1/2 (hidden)
    add(f'<line x1="{fx0:.1f}" y1="{ye:.1f}" x2="{fx1:.1f}" y2="{ye:.1f}" stroke="{THREAD}" stroke-width="1" stroke-dasharray="4 3"/>')
    ty = T((0, ZT + FLAP_TACK))[1]
    rx0, rx1 = T((ZX + FLAP - 0.5 - 0.05, 0))[0], T((ZX + FLAP - 0.05, 0))[0]
    add(f'<rect x="{rx0:.1f}" y="{ty:.1f}" width="{rx1 - rx0:.1f}" height="{T((0, ZT - 3.2))[1] - ty:.1f}" fill="{RIGIL}" '
        f'fill-opacity="0.45" stroke="#56738A" stroke-dasharray="4 3"/>')
    tx0, tx1 = T((ZX - FLAP_IN + 0.1, 0))[0], T((ZX + FLAP - 0.1, 0))[0]
    bar_tack((tx0 + tx1) / 2, ty, tx1 - tx0, 7)
    end()
    # above the hinge line the zip runs on under the front: its end stop and its bare tape tail (hidden, dashed)
    add(f'<rect x="{xz - tw / 2:.1f}" y="{y_t:.1f}" width="{tw:.1f}" height="{y_h - y_t:.1f}" fill="none" stroke="#F0EDE8" '
        f'stroke-width="1.2" stroke-dasharray="4 3"/>')
    add(f'<rect x="{xz - 9:.1f}" y="{y_s:.1f}" width="18" height="{0.2 * K:.1f}" fill="none" stroke="#F0EDE8" stroke-width="1.4" '
        f'stroke-dasharray="3 2"/>')
    add(f'<line x1="{T((ZX - 1.8, 0))[0]:.1f}" y1="{y_h:.1f}" x2="{T((ZX + 2.8, 0))[0]:.1f}" y2="{y_h:.1f}" stroke="{THREAD}" stroke-width="1" stroke-dasharray="10 3 2 3"/>')
    leader(tx1, ty, tx1 + 120, ty - 70, "", rows=["tack across the flap, 3/8 above", "the hinge line: its end, the", "Rigilene's, and the zip's tape tail"])
    leader(T((ZX + 2.4, 0))[0], y_h, T((ZX + 2.8, 0))[0] + 10, y_h + 8, "", rows=["hinge line [19 1/4]"])
    leader(xz + 9, y_s + 6, T((ZX + 2.8, 0))[0] + 10, y_s - 30, "", rows=["zip's end stop, 1/8 above (hidden,", "under the front): teeth to the hinge"])
    leader(xz - tw / 2, y_t + 4, T((ZX - 1.6, 0))[0] - 20, y_t - 30, "", anchor="end", rows=["bare tape tail (hidden),", "trimmed just past the", "tack if it runs on"])
    leader((rx0 + rx1) / 2, ty + 120, fx1 + 120, ty + 110, "", rows=["Rigilene (hidden), its", "end under the tack"])
    leader(fx0 + 8, ye, T((ZX - 1.6, 0))[0] - 20, ye + 40, "", anchor="end", rows=["flap's end, turned", "under 1/2 (hidden)"])
    leader(T((ZX - 1.2, 0))[0], y_h + 120, T((ZX - 1.6, 0))[0] - 20, y_h + 150, "", anchor="end", rows=["door"])
    leader(T((ZX + 2.2, 0))[0], y_h + 150, T((ZX + 2.8, 0))[0] + 10, y_h + 160, "", rows=["front"])
    lines(560, 400, ["Tack on bare tape, past the stop. The hinge", "seam (step 9) stops at the door's folds,",
                     "clear of the teeth."], fill=MUTED)
    finish(11)


# ============================== STEP 12: front to the Cordura, the axe loop caught ================================
def step12():
    W, H = 900, 470
    start(W, H, "Step 12: the front to the Cordura's front edge, double-welted with the front as A, the roll turned "
                "up; the axe loop's ends go in to the raw edges and roll up with the allowances, caught by both rows.")
    CORD_UP, AXL_X = 2.0, 0.8125
    K = 34.0
    ox, oy = 230, 90
    T = lambda p: (ox + p[0] * K, oy + (6.5 - p[1]) * K)
    panel(20, 40, "a", "From outside: the loop over the Cordura")
    group(17)
    add(f'<rect x="{T((-5.5, 0))[0]:.1f}" y="{T((0, 6.5))[1]:.1f}" width="{11 * K:.1f}" height="{4.5 * K:.1f}" fill="{ULTRA}" stroke="{ULTRA_E}"/>')
    end()
    group(18)
    add(f'<rect x="{T((-5.5, 0))[0]:.1f}" y="{T((0, CORD_UP))[1]:.1f}" width="{11 * K:.1f}" height="{CORD_UP * K:.1f}" fill="{CORDURA}" stroke="{ULTRA_E}"/>')
    end()
    sy_ = T((0, CORD_UP))[1]
    add(f'<line x1="{T((-5.5, 0))[0]:.1f}" y1="{sy_:.1f}" x2="{T((5.5, 0))[0]:.1f}" y2="{sy_:.1f}" stroke="{ULTRA_E}" stroke-width="2.4"/>')
    stitch(f"M{T((-5.5, 0))[0]:.1f},{T((0, CORD_UP + 0.25))[1]:.1f} L{T((5.5, 0))[0]:.1f},{T((0, CORD_UP + 0.25))[1]:.1f}", w=1.3, dash="3 3")
    group(19)
    lx = AXL_X * K
    d = (f"M{ox - lx:.1f},{sy_:.1f} L{ox - lx:.1f},{sy_ + 1.4 * K:.1f} A{lx:.1f},{lx:.1f} 0 0 0 {ox + lx:.1f},{sy_ + 1.4 * K:.1f} "
         f"L{ox + lx:.1f},{sy_:.1f}")
    add(f'<path d="{d}" fill="none" stroke="{WEB_E}" stroke-width="{0.625 * K + 2:.1f}"/>')
    add(f'<path d="{d}" fill="none" stroke="{WEB}" stroke-width="{0.625 * K:.1f}"/>')
    end()
    dim_h(ox - lx - 0.3125 * K, ox + lx + 0.3125 * K, sy_ - 34, "", below=False)
    text(ox - lx - 0.3125 * K - 8, sy_ - 30, "ends 1 in apart (P)", size=12, anchor="end")
    leader(T((4.6, 0))[0], sy_, T((5.5, 0))[0] + 20, sy_ + 12, "", rows=["Cordura seam [2]: the", "front's fold over it"])
    leader(T((4.2, 0))[0], T((0, CORD_UP + 0.25))[1], T((5.5, 0))[0] + 20, T((0, CORD_UP + 0.25))[1] - 30, "", rows=["row 2, 1/4 above,", "on the front"])
    leader(T((3, 4.5))[0], T((3, 4.5))[1], T((5.5, 0))[0] + 20, T((0, 4.5))[1], "", rows=["front"])
    leader(T((3, 1.0))[0], T((3, 1.0))[1], T((5.5, 0))[0] + 20, sy_ + 66, "", rows=["Cordura bottom,", "2 in up the front"])
    leader(ox + lx, sy_ + 1.6 * K, ox + lx + 60, sy_ + 3.0 * K, "", rows=["axe loop, about 5-6 in", "around, hanging free"])

    cut_line((ox + lx, T((0, 6.9))[1]), (ox + lx, sy_ + 2.6 * K), (1, 0))

    # b: section at one of the loop's ends: the user's double welt, the front (A) up, the Cordura (B) down, outside on
    # the left; the loop's end taken in to the raw edges and rolled up with the allowances, so both rows catch it,
    # coming out from under the front's fold and hanging down over the Cordura
    panel(560, 40, "b", "Cross section A\u2013A, at the loop")
    at = felled(660, 160, s=1.6, sy=1.3, rot=-90, flip=True, a_len=40, b_len=70, t=6, a_fills=(ULTRA,), b_fill=CORDURA,
                wrap=True, hang_b=True, ga=17, gb=18)
    text(600, 76, "outside", size=12.5, fill=MUTED, anchor="middle")
    text(800, 76, "inside", size=12.5, fill=MUTED, anchor="middle")
    leader(*at("B"), at("B")[0] + 40, at("B")[1], "", rows=["Cordura (B)"])
    leader(*at("A"), at("A")[0] + 40, at("A")[1] + 10, "", rows=["front (A)"])
    leader(*at("hang"), at("hang")[0] - 40, at("hang")[1] + 10, "", anchor="end", rows=["loop, out from", "under the front's", "fold, hanging down", "over the Cordura"])
    leader(*at("wrapin"), at("wrapin")[0] + 80, at("wrapin")[1] - 4, "", rows=["its end, in to the", "raw edges, rolled", "up with the", "allowances"])
    leader(*at("row1"), at("row1")[0] + 40, at("row1")[1] + 30, "", rows=["1: Cordura seam"])
    leader(*at("row2"), at("row2")[0] + 30, at("row2")[1] - 24, "", rows=["2: second row, on", "the front"])
    finish(12)


# ============================== STEP 13: front corner seams =======================================================
def step13():
    W, H = 900, 640
    start(W, H, "Step 13: front corner seams, one side at a time. a, the side's front edge to the front and the "
                "Cordura's wrap-up, from the dot at the Cordura's fold up, catching the upper base at 21 in and passing "
                "the belly band through at 9 in; the side's bottom edge stays open until step 26. b, the seam "
                "double-welted with the front as A, the roll unbroken past the band.")
    K = 17.0
    # a: the corner opened flat: the side panel on the left, the front on the right, the base hanging below the front
    cx, gy = 230, 470                          # the corner line, and the ground (the Cordura's fold)
    T = lambda u, h: (cx + u * K, gy - h * K)  # u: across, + toward the front's center; h: up
    panel(20, 40, "a", "The corner, opened out")
    group(9)
    add(f'<path d="{path([T(-DEP, 0), T(0, 0), T(0, 22), T(-DEP, 22)])}" fill="{ULTRA}" stroke="{ULTRA_E}" stroke-width="1.4"/>')
    end()
    group(17)
    add(f'<path d="{path([T(0, 2), T(5.5, 2), T(5.5, 22), T(0, 22)])}" fill="{ULTRA}" stroke="{ULTRA_E}" stroke-width="1.4"/>')
    end()
    group(18)
    add(f'<path d="{path([T(0, 0), T(5.5, 0), T(5.5, 2), T(0, 2)])}" fill="{CORDURA}" stroke="{ULTRA_E}" stroke-width="1.4"/>')
    add(f'<path d="{path([T(0, 0), T(5.5, 0), T(5.5, -2.2), T(0, -2.2)])}" fill="{CORDURA}" stroke="{ULTRA_E}" stroke-width="1.4"/>')
    end()
    # the seam: up the corner from the dot on the Cordura's fold; the side's bottom edge stays open
    stitch(path([T(0, 0), T(0, 22)], close=False), w=2.2, dash="7 4")
    add(f'<circle cx="{T(0, 0)[0]:.1f}" cy="{T(0, 0)[1]:.1f}" r="4.5" fill="{INK}" stroke="{PAPER}" stroke-width="1"/>')
    group(8)
    for h, ln in ((21.0, -2.75), (9.0, -2.75)):
        add(f'<rect x="{T(-DEP - 0.2, 0)[0]:.1f}" y="{T(0, h + 0.3125)[1]:.1f}" width="{(DEP + 0.2) * K:.1f}" height="{0.625 * K:.1f}" fill="{WEB}" stroke="{WEB_E}"/>')
        add(f'<rect x="{T(ln, 0)[0]:.1f}" y="{T(0, h + 0.3125)[1] + 2:.1f}" width="{2.75 * K:.1f}" height="{0.625 * K - 4:.1f}" fill="#3A3A3A" stroke="{WEB_E}"/>')
    end()
    group(20)
    add(f'<rect x="{T(0, 0)[0]:.1f}" y="{T(0, 9.3125)[1]:.1f}" width="{5.5 * K:.1f}" height="{0.625 * K:.1f}" fill="{WEB}" '
        f'fill-opacity="0.35" stroke="{WEB_E}" stroke-dasharray="4 3"/>')
    end()
    leader(T(0, 21)[0], T(0, 21)[1], T(5.5, 0)[0] + 20, T(0, 21.6)[1], "", rows=["upper base's front end,", "caught at 21"])
    leader(T(2.5, 9)[0], T(2.5, 9)[1], T(5.5, 0)[0] + 20, T(0, 9.6)[1], "", rows=["belly band: passes", "through, across the", "inside of the front"])
    leader(T(0, 15)[0], T(0, 15)[1], T(5.5, 0)[0] + 20, T(0, 15)[1], "", rows=["front corner seam"])
    leader(T(0, 0)[0], T(0, 0)[1], T(5.5, 0)[0] + 20, T(0, 0.3)[1] + 10, "", rows=["start at the dot on", "the Cordura's fold"])
    leader(T(-DEP / 2, 0)[0], T(0, 0)[1], T(-DEP, 0)[0] - 6, T(0, -3.2)[1], "", anchor="start", rows=["side's bottom edge: open,", "to the base at step 26"])
    text(T(-DEP / 2, 0)[0], T(0, 18)[1], "SIDE", size=12.5, weight=700, anchor="middle", fill=THREAD)
    text(T(2.75, 0)[0], T(0, 18)[1], "FRONT", size=12.5, weight=700, anchor="middle", fill=THREAD)
    text(T(2.75, 0)[0], T(0, -1.3)[1], "base (Cordura)", size=11, anchor="middle", fill="#F3E7DD")

    cut_line(T(-DEP - 0.5, 9.0), T(6.0, 9.0), (0, 1))

    # b: double-welted, the front as A, the roll unbroken past the band
    panel(540, 40, "b", "Double-welt, the front as A, unbroken")
    t = 6
    k = 46.0
    text(560, 92, "1. The welt, rolled onto the front", size=13, weight=600)
    text(560, 110, "cross section, opened flat, outside up", size=12, fill=MUTED)
    at = felled(745, 200, s=1.5, flip=True, a_len=60, b_len=30, t=6, a_fills=("#5A5D63",), b_fill=ULTRA, ga=17, gb=9)
    leader(*at("A"), at("A")[0] + 10, 140, "", rows=["front (A)"])
    leader(*at("B"), at("B")[0] + 10, 140, "", anchor="end", rows=["side (B)"])
    leader(*at("row2"), at("row2")[0] + 20, 290, "", rows=["2: second row, ~1/4 in"])
    leader(*at("row1"), at("row1")[0] - 20, 290, "", anchor="end", rows=["1: plain seam"])

    # 2: from inside: the roll on the front, unbroken; at the band only the side's allowance is clipped, and that
    #    stretch lies flat over the band, which rolls in with the allowances and runs on across the front
    ox, oy = 655, 380
    text(560, 338, "2. At the band: clip the side's allowance only", size=13, weight=600)
    sh = 2.6 * k
    group(9)
    add(f'<rect x="{ox - 2.2 * k:.1f}" y="{oy:.1f}" width="{2.2 * k:.1f}" height="{sh:.1f}" fill="{ULTRA}" stroke="{ULTRA_E}"/>')
    end()
    group(17)
    add(f'<rect x="{ox:.1f}" y="{oy:.1f}" width="{2.0 * k:.1f}" height="{sh:.1f}" fill="#5A5D63" stroke="{ULTRA_E}"/>')
    end()
    by0, by1 = oy + sh / 2 - 0.3125 * k - 5, oy + sh / 2 + 0.3125 * k + 5
    a_ = 0.4 * k                               # the roll's width on the front
    group(20)                                   # the band: on the side's outside (hidden), then out across the front
    add(f'<rect x="{ox - 2.2 * k:.1f}" y="{oy + sh / 2 - 0.3125 * k:.1f}" width="{2.2 * k:.1f}" height="{0.625 * k:.1f}" '
        f'fill="none" stroke="{WEB_E}" stroke-dasharray="4 3"/>')
    add(f'<rect x="{ox:.1f}" y="{oy + sh / 2 - 0.3125 * k:.1f}" width="{2.0 * k:.1f}" height="{0.625 * k:.1f}" fill="{WEB}" stroke="{WEB_E}"/>')
    end()
    for y0_, y1_ in ((oy, by0), (by1, oy + sh)):           # the roll, the side's allowance wrapped round the front's
        add(f'<rect x="{ox:.1f}" y="{y0_:.1f}" width="{a_:.1f}" height="{y1_ - y0_:.1f}" rx="3" fill="#3A3D42" stroke="{ULTRA_E}"/>')
    add(f'<rect x="{ox:.1f}" y="{by0:.1f}" width="{a_:.1f}" height="{by1 - by0:.1f}" fill="#4A4D53" fill-opacity="0.8" '
        f'stroke="{ULTRA_E}"/>')                             # the clipped stretch of the side's allowance, flat over the band
    for yc in (by0, by1):
        add(f'<path d="M{ox + 2:.1f},{yc:.1f} L{ox + a_:.1f},{yc:.1f}" stroke="{INK}" stroke-width="2"/>')
    stitch(f"M{ox:.1f},{oy:.1f} L{ox:.1f},{oy + sh:.1f}", w=1.8)
    stitch(f"M{ox + a_ * 0.6:.1f},{oy:.1f} L{ox + a_ * 0.6:.1f},{oy + sh:.1f}", w=1.6)
    text(ox - 1.1 * k, oy - 8, "side", size=11.5, fill=MUTED, anchor="middle")
    text(ox + 1.0 * k, oy - 8, "front", size=11.5, fill=MUTED, anchor="middle")
    leader(ox + a_, by0, ox - 2.2 * k - 10, by0 - 22, "", anchor="end", rows=["clips: the side's", "allowance only"])
    add(f'<line x1="{ox + a_:.1f}" y1="{by1:.1f}" x2="{ox - 2.2 * k - 10:.1f}" y2="{by0 - 22:.1f}" stroke="{INK}" stroke-width="1"/>')
    leader(ox + a_ * 0.6, oy + 14, ox + 2.0 * k + 12, oy + 10, "", rows=["roll and row 2:", "unbroken"])
    leader(ox + 1.5 * k, oy + sh / 2, ox + 2.0 * k + 12, oy + sh / 2 + 22, "", rows=["band: rolled in,", "caught by both", "rows, then on", "across the front"])
    lines(560, oy + sh + 50, ["From inside. That clipped stretch lies flat over the band", "instead of wrapping; the roll and both rows run on."], fill=INK)
    finish(13)


def hstitch(x0, x1, y):
    """A stitch seen in section, running across (horizontal) through the layers."""
    add(f'<line x1="{x0:.1f}" y1="{y:.1f}" x2="{x1:.1f}" y2="{y:.1f}" stroke="{INK}" stroke-width="3.4"/>')
    add(f'<line x1="{x0:.1f}" y1="{y:.1f}" x2="{x1:.1f}" y2="{y:.1f}" stroke="{THREAD}" stroke-width="1.6"/>')


# ============================== STEP 14: top band: hem and front sleeve ==========================================
def step14():
    W, H = 900, 470
    start(W, H, "Step 14: the front roll-top sleeve, made first with its Rigilene channel sewn, then slipped over the "
                "top band's raw top edge, one leg each side, and sewn on with two rows through everything; ends left open.")
    # a: the band's front stretch from inside, the sleeve along the top
    K = 26.0
    ox, oy = 60, 110
    panel(20, 40, "a", "From inside: the front roll-top sleeve along the top")
    band_h = 32.0 - 22.0
    group(17)
    add(f'<rect x="{ox}" y="{oy}" width="{(WID + 2 * DEP) * K * 0.55:.1f}" height="{band_h * K * 0.55:.1f}" fill="{ULTRA}" stroke="{ULTRA_E}"/>')
    end()
    k1 = K * 0.55
    sx0, sx1 = ox + (WID + 2 * DEP) * k1 / 2 - 9.5 * k1, ox + (WID + 2 * DEP) * k1 / 2 + 9.5 * k1
    group(1)
    add(f'<rect x="{sx0:.1f}" y="{oy:.1f}" width="{sx1 - sx0:.1f}" height="{1.0 * K:.1f}" fill="#5A5D63" stroke="{ULTRA_E}"/>')
    for yy in (oy + 0.625 * K, oy + 0.8125 * K, oy + 0.9375 * K):
        stitch(f"M{sx0 + 4:.1f},{yy:.1f} L{sx1 - 4:.1f},{yy:.1f}", w=1.2)
    end()
    for xc in (ox + (WID + 2 * DEP) * k1 / 2 - 5.5 * k1, ox + (WID + 2 * DEP) * k1 / 2 + 5.5 * k1):
        add(f'<line x1="{xc:.1f}" y1="{oy - 8:.1f}" x2="{xc:.1f}" y2="{oy + band_h * k1 + 8:.1f}" stroke="{THREAD}" stroke-width="1" stroke-dasharray="10 3 2 3"/>')
    xc0 = ox + (WID + 2 * DEP) * k1 / 2 - 5.5 * k1
    text(xc0 - 4, oy + band_h * k1 + 22, "front corner folds", size=12, fill=MUTED, anchor="middle")
    leader(sx1 - 4, oy + 0.5 * K, sx1 - 40, oy + band_h * k1 + 30, "", rows=["ends open: the Rigilene", "goes in at step 28"])
    leader((sx0 + sx1) / 2, oy + 0.3 * K, (sx0 + sx1) / 2 + 40, oy - 30, "", rows=["front roll-top sleeve, 1 x 19:", "the Rigilene's channel"])
    lines(30, oy + band_h * k1 + 80, ["The back roll-top sleeve is made at step 19 and goes on at step 27."])

    cx14 = (sx0 + sx1) / 2 - 40
    cut_line((cx14, oy - 16), (cx14, oy + band_h * k1 + 12), (1, 0))

    # b: section through the top edge, as the user drew it: the sleeve, made first with its channel row, straddles
    # the band's raw top edge, each leg's edge turned in against the body; two rows through everything below the
    # channel row
    k = 150.0
    bx, by = 730, 100                          # the band's center line; the sleeve's top fold
    panel(520, 40, "b", "Cross section A\u2013A, at the top edge")
    t = 6
    lo, hi = 22, 11                            # legs, and their turned-in edges, off the band's center line
    yb = by + SLV_FIN_H * k                    # the sleeve's folded bottom edges
    group(17)
    layer(f"M{bx:.1f},{by + 2.5 * k:.1f} L{bx:.1f},{by + 0.66 * k:.1f}", ULTRA, ULTRA_E, t)   # band, raw edge up
    end()
    group(1)
    for sg in (-1, 1):                         # each leg down from the fold, its edge turned in and up
        xl, xh = bx + sg * lo, bx + sg * hi
        layer(f"M{bx:.1f},{by:.1f} Q{xl:.1f},{by:.1f} {xl:.1f},{by + lo:.1f} L{xl:.1f},{yb - 6:.1f} "
              f"Q{xl:.1f},{yb:.1f} {(xl + xh) / 2:.1f},{yb:.1f} Q{xh:.1f},{yb:.1f} {xh:.1f},{yb - 6:.1f} "
              f"L{xh:.1f},{yb - 0.25 * k:.1f}", "#5A5D63", ULTRA_E, 5)
    add(f'<rect x="{bx - 3:.1f}" y="{by + 0.08 * k:.1f}" width="6" height="{0.5 * k:.1f}" fill="{RIGIL}" fill-opacity="0.8" '
        f'stroke="#56738A"/>')                 # the Rigilene, in at step 28
    end()
    hstitch(bx - lo - 6, bx + lo + 6, by + 0.625 * k)               # the channel row: the sleeve alone
    for d_ in (0.8125, 0.9375):                                     # the two rows: leg, edge, band, edge, leg
        hstitch(bx - lo - 6, bx + lo + 6, by + d_ * k)
    text(bx - 90, by - 14, "outside", size=12.5, fill=MUTED, anchor="end")
    text(bx + 90, by - 14, "inside", size=12.5, fill=MUTED)
    leader(bx + lo + 6, by + 0.625 * k, bx + 50, by + 0.45 * k, "", rows=["channel row, 5/8:", "the sleeve alone,", "sewn first"])
    leader(bx + lo + 6, by + 0.8125 * k, bx + 50, by + 1.05 * k, "", rows=["two rows, 13/16", "and 15/16, through", "everything"])
    leader(bx, by + 0.3 * k, bx - 70, by + 0.25 * k, "", anchor="end", rows=["Rigilene's place,", "step 28"])
    leader(bx - hi, yb - 0.1 * k, bx - 70, yb + 24, "", anchor="end", rows=["each leg's edge", "turned in 1/4"])
    leader(bx, by + 0.66 * k, bx - 70, by + 0.66 * k, "", anchor="end", rows=["band's raw edge, up", "to the channel row"])
    leader(bx, by + 2.0 * k, bx - 40, by + 2.2 * k, "", anchor="end", rows=["top band"])
    dim_h(bx + lo + 40, bx + lo + 40, by, "")
    out.pop(); out.pop(); out.pop(); out.pop()
    finish(14)


# ============================== STEP 15: band seam ================================================================
def step15():
    W, H = 900, 480
    start(W, H, "Step 15: band seam. The top band to the side, front and side panels, catching the front top-strap "
                "loops and the axe shaft loops; double-welted with the front as A, the roll pressed down.")
    K = 26.0
    ox, oy = 250, 190                          # front center at the band seam
    T = lambda u, h: (ox + u * K, oy - (h - 22.0) * K)
    panel(20, 40, "a", "From outside: the front at the band seam")
    group(17)
    add(f'<rect x="{T(-7, 0)[0]:.1f}" y="{T(0, 24.5)[1]:.1f}" width="{14 * K:.1f}" height="{2.5 * K:.1f}" fill="{ULTRA}" stroke="{ULTRA_E}"/>')
    add(f'<rect x="{T(-7, 0)[0]:.1f}" y="{T(0, 22)[1]:.1f}" width="{14 * K:.1f}" height="{3.5 * K:.1f}" fill="#5A5D63" stroke="{ULTRA_E}"/>')
    end()
    for u in (-5.5, 5.5):
        add(f'<line x1="{T(u, 0)[0]:.1f}" y1="{T(0, 24.5)[1]:.1f}" x2="{T(u, 0)[0]:.1f}" y2="{T(0, 18.5)[1]:.1f}" stroke="{THREAD}" stroke-width="1" stroke-dasharray="10 3 2 3"/>')
    add(f'<line x1="{T(-7, 0)[0]:.1f}" y1="{T(0, 22)[1]:.1f}" x2="{T(7, 0)[0]:.1f}" y2="{T(0, 22)[1]:.1f}" stroke="{ULTRA_E}" stroke-width="2.4"/>')
    stitch(f"M{T(-7, 0)[0]:.1f},{T(0, 21.75)[1]:.1f} L{T(7, 0)[0]:.1f},{T(0, 21.75)[1]:.1f}", w=1.3, dash="3 3")   # row 2
    ww = 0.625 * K
    for u, f in ((-4.5, 2), (4.5, 2), (-0.5, 19), (0.5, 19)):
        group(f)
        x = T(u, 0)[0]
        add(f'<path d="M{x - ww / 2:.1f},{T(0, 22)[1]:.1f} L{x - ww / 2:.1f},{T(0, 22.75)[1] + 4:.1f} Q{x - ww / 2:.1f},{T(0, 22.75)[1]:.1f} '
            f'{x - ww / 2 + 4:.1f},{T(0, 22.75)[1]:.1f} L{x + ww / 2 - 4:.1f},{T(0, 22.75)[1]:.1f} Q{x + ww / 2:.1f},{T(0, 22.75)[1]:.1f} '
            f'{x + ww / 2:.1f},{T(0, 22.75)[1] + 4:.1f} L{x + ww / 2:.1f},{T(0, 22)[1]:.1f} Z" fill="{WEB}" stroke="{WEB_E}"/>')
        end()
    leader(*T(-4.5, 22.6), T(-7, 0)[0], T(0, 24.5)[1] - 36, "", anchor="start", rows=["M: front top-strap loops, over the zip ends"])
    leader(*T(0.5, 22.6), T(1.5, 0)[0], T(0, 24.5)[1] - 12, "", rows=["N: axe shaft loops"])
    leader(*T(6.5, 22), T(7, 0)[0] + 16, T(0, 22)[1] - 6, "", rows=["band seam [22]: the", "front's fold over it"])
    leader(*T(6.2, 21.75), T(7, 0)[0] + 16, T(0, 21.75)[1] + 34, "", rows=["row 2, 1/4 below"])
    text(T(2.5, 0)[0], T(0, 23.9)[1], "TOP BAND", size=12, weight=700, anchor="middle", fill=THREAD)
    text(T(-2.5, 0)[0], T(0, 19.6)[1], "FRONT", size=12, weight=700, anchor="middle", fill=THREAD)
    text(T(-5.5, 0)[0], T(0, 18.5)[1] + 34, "front corner", size=12, anchor="middle", fill=MUTED)
    cut_line(T(-4.5, 24.8), T(-4.5, 18.2), (1, 0))

    # b: section through a loop: the user's double welt, the front (A) down, the band (B) up, outside on the left
    panel(560, 40, "b", "Cross section A\u2013A, at a loop")
    at = felled(680, 370, s=1.7, sy=1.3, rot=-90, a_len=60, b_len=70, t=6, a_fills=("#5A5D63",), b_fill=ULTRA, loop=True, ga=17, gb=17)
    text(600, 76, "outside", size=12, fill=MUTED, anchor="middle")
    text(790, 76, "inside", size=12, fill=MUTED, anchor="middle")
    leader(*at("B"), at("B")[0] + 30, at("B")[1], "", rows=["top band (B)"])
    leader(*at("A"), at("A")[0] - 40, at("A")[1], "", anchor="end", rows=["front (A)"])
    leader(*at("loop"), at("loop")[0] - 60, at("loop")[1] - 10, "", anchor="end", rows=["loop, 3/4 up, its", "ends in the plain seam"])
    leader(*at("row1"), at("row1")[0] + 30, at("row1")[1] + 10, "", rows=["1: band seam"])
    leader(*at("row2"), at("row2")[0] + 30, at("row2")[1] + 10, "", rows=["2: second row, from", "outside; the roll", "pressed down"])
    finish(15)


# ============================== STEP 16: strap seam ===============================================================
FA_X, FA_H = 2.0, 20.204          # the strap's fold at the seam: A (inner) and B (outer), from pattern.py
FB_X, FB_H = 4.972, 19.796
PEAK_H, EDGE_H = 20.479, 19.723   # the strap seam: a peak at center, down to the edges


def step16():
    W, H = 900, 500
    start(W, H, "Step 16: strap seam. The upper and main exterior pieces, the strap ends sandwiched between them; the "
                "allowance bound with 1 in webbing and topstitched down.")
    K = 30.0
    ox, oy = 250, 250
    T = lambda u, h: (ox + u * K, oy - (h - 20.0) * K)
    panel(20, 40, "a", "From the harness side")
    group(15)
    add(f'<path d="{path([T(-5.5, EDGE_H), T(0, PEAK_H), T(5.5, EDGE_H), T(5.5, 23), T(-5.5, 23)])}" fill="{ULTRA}" stroke="{ULTRA_E}"/>')
    add(f'<path d="{path([T(-5.5, EDGE_H), T(0, PEAK_H), T(5.5, EDGE_H), T(5.5, 15.5), T(-5.5, 15.5)])}" fill="#5A5D63" stroke="{ULTRA_E}"/>')
    end()
    stitch(path([T(-5.5, EDGE_H), T(0, PEAK_H), T(5.5, EDGE_H)], close=False), w=1.6)
    stitch(path([T(-5.5, EDGE_H - 0.4), T(0, PEAK_H - 0.4), T(5.5, EDGE_H - 0.4)], close=False), w=1.2, dash="3 3")
    group(12)
    for sg in (-1, 1):
        a, b = T(sg * FA_X, FA_H), T(sg * FB_X, FB_H)
        # the strap hangs from the seam (only its top shown)
        dn = 3.6 * K
        add(f'<path d="M{a[0]:.1f},{a[1]:.1f} L{b[0]:.1f},{b[1]:.1f} L{b[0] + sg * 6:.1f},{b[1] + dn:.1f} L{a[0] + sg * 18:.1f},{a[1] + dn:.1f} Z" '
            f'fill="url(#chiliD)" stroke="{ULTRA_E}" stroke-width="1.2"/>')
    end()
    leader(*T(0, PEAK_H), T(5.5, 0)[0] + 16, T(0, 22.6)[1], "", rows=["strap seam: a peak", "at center [20 1/2]"])
    leader(*T(5.2, EDGE_H - 0.4), T(5.5, 0)[0] + 16, T(0, EDGE_H)[1] + 30, "", rows=["topstitch, holding the", "bound allowance down"])
    leader(*T(3.2, 18.4), T(5.5, 0)[0] + 16, T(0, 17.0)[1], "", rows=["shoulder strap, its end", "1/2 into the seam"])
    text(T(0, 0)[0], T(0, 22.2)[1] + 16, "UPPER", size=12, weight=700, anchor="middle", fill=THREAD)
    text(T(0, 0)[0], T(0, 16.6)[1], "MAIN", size=12, weight=700, anchor="middle", fill=THREAD)

    cut_line(T(-3.4, 23.5), T(-3.4, 15.0), (1, 0))

    # b: section through a strap
    k = 70.0
    sx, sy = 680, 220
    panel(560, 40, "b", "Cross section A–A, through a strap")
    t = 6
    group(15)
    layer(f"M{sx:.1f},{sy - 2.0 * k:.1f} L{sx:.1f},{sy:.1f} L{sx + SA * k:.1f},{sy:.1f}", ULTRA, ULTRA_E, t)
    layer(f"M{sx:.1f},{sy + 2.4 * k:.1f} L{sx:.1f},{sy + 20:.1f} L{sx + SA * k:.1f},{sy + 20:.1f}", "#5A5D63", ULTRA_E, t)
    end()
    group(12)
    layer(f"M{sx - 22:.1f},{sy + 1.9 * k:.1f} L{sx - 22:.1f},{sy + 18:.1f} Q{sx - 22:.1f},{sy + 10:.1f} {sx - 8:.1f},{sy + 10:.1f} L{sx + SA * k:.1f},{sy + 10:.1f}",
          "#93402A", ULTRA_E, 9)
    end()
    # 1 in webbing binding the raw edges, then folded down and topstitched to the main piece
    group(15)
    bx = sx + SA * k
    web_line(f"M{sx + 10:.1f},{sy - 8:.1f} L{bx + 6:.1f},{sy - 8:.1f} A14,14 0 0 1 {bx + 6:.1f},{sy + 28:.1f} L{sx + 10:.1f},{sy + 28:.1f}", 4)
    end()
    hstitch(sx - 30, bx + 4, sy + 10)
    hstitch(sx - 4, bx + 24, sy + 0.42 * k)
    text(sx - 70, sy - 1.7 * k, "harness side", size=12, fill=MUTED, anchor="end")
    text(sx + 60, sy - 1.7 * k, "inside", size=12, fill=MUTED)
    leader(sx, sy - 1.3 * k, sx - 40, sy - 1.4 * k, "", anchor="end", rows=["upper"])
    leader(sx, sy + 2.1 * k, sx - 40, sy + 2.2 * k, "", anchor="end", rows=["main"])
    leader(sx - 22, sy + 1.4 * k, sx - 46, sy + 1.2 * k, "", anchor="end", rows=["strap"])
    leader(bx + 18, sy + 10, bx + 40, sy - 40, "", rows=["1 in webbing", "binding"])
    leader(bx + 4, sy + 0.42 * k, bx + 40, sy + 0.9 * k, "", rows=["pressed down and", "topstitched: the strap", "pulls on two rows"])
    finish(16)


# ============================== STEP 17: lumbar seam ==============================================================
def step17():
    W, H = 900, 420
    start(W, H, "Step 17: the lumbar seam, the main exterior piece to the Cordura lumbar panel, double-welted with the "
                "main piece as A, the roll turned up: the second row on the main piece, clear of the hipbelt's top edge line.")
    K = 20.0
    ox, oy = 50, 90                            # the piece's left edge at [9]
    T = lambda u, h: (ox + u * K, oy + (9.0 - h) * K)
    panel(20, 40, "a", "From the harness side")
    group(15)
    add(f'<rect x="{T(0, 0)[0]:.1f}" y="{T(0, 9)[1]:.1f}" width="{WID * K:.1f}" height="{3.5 * K:.1f}" fill="#5A5D63" stroke="{ULTRA_E}"/>')
    end()
    group(18)
    add(f'<rect x="{T(0, 0)[0]:.1f}" y="{T(0, 5.5)[1]:.1f}" width="{WID * K:.1f}" height="{3.0 * K:.1f}" fill="{CORDURA}" stroke="{ULTRA_E}"/>')
    end()
    y55, y575, y5 = T(0, 5.5)[1], T(0, 5.75)[1], T(0, 5.0)[1]
    add(f'<line x1="{T(0, 0)[0]:.1f}" y1="{y55:.1f}" x2="{T(WID, 0)[0]:.1f}" y2="{y55:.1f}" stroke="{ULTRA_E}" stroke-width="2.6"/>')
    stitch(f"M{T(0, 0)[0]:.1f},{y575:.1f} L{T(WID, 0)[0]:.1f},{y575:.1f}", w=1.4, dash="4 3")
    add(f'<line x1="{T(0, 0)[0]:.1f}" y1="{y5:.1f}" x2="{T(WID, 0)[0]:.1f}" y2="{y5:.1f}" stroke="#F3E7DD" stroke-width="1.1" '
        f'stroke-dasharray="10 3 2 3"/>')
    R = T(WID, 0)[0] + 16
    leader(T(9.5, 0)[0], y575, R, y575 - 24, "", rows=["row 2, about 1/4 above,", "on the main piece [5 3/4]"])
    leader(T(8.5, 0)[0], y55, R, y55 + 8, "", rows=["lumbar seam [5 1/2]: the", "main piece's fold over it"])
    leader(T(7.5, 0)[0], y5, R, y5 + 40, "", rows=["hipbelt's top edge line", "(L) [5], step 18"])
    text(T(WID / 2, 0)[0], T(0, 7.4)[1], "main exterior piece (A)", size=12, anchor="middle", fill=THREAD)
    text(T(WID / 2, 0)[0], T(0, 3.6)[1], "lumbar panel, Cordura (B)", size=12, anchor="middle", fill="#F3E7DD")
    cut_line(T(1.1, 9.4), T(1.1, 2.6), (1, 0))

    # b: section: the main piece (A) up, the lumbar (B) down, the harness side on the left; the roll turned up
    panel(560, 40, "b", "Cross section A\u2013A: the welt turned up")
    at = felled(660, 160, s=1.6, sy=1.3, rot=-90, flip=True, a_len=40, b_len=45, t=6, a_fills=("#5A5D63",),
                b_fill=CORDURA, ga=15, gb=18)
    text(600, 76, "harness side", size=12.5, fill=MUTED, anchor="middle")
    text(800, 76, "foam side", size=12.5, fill=MUTED, anchor="middle")
    leader(*at("A"), at("A")[0] + 40, at("A")[1] + 10, "", rows=["main piece (A)"])
    leader(*at("B"), at("B")[0] + 40, at("B")[1], "", rows=["lumbar, Cordura (B)"])
    leader(*at("curl"), at("curl")[0] + 70, at("curl")[1] + 6, "", rows=["the roll, turned", "up onto the", "main piece"])
    leader(*at("row2"), at("row2")[0] + 30, at("row2")[1] - 24, "", rows=["2: second row,", "on the main piece"])
    leader(*at("row1"), at("row1")[0] + 40, at("row1")[1] + 30, "", rows=["1: plain seam, 1/2 in"])
    finish(17)


# ============================== STEP 18: hipbelt onto the lumbar panel ============================================
def step18():
    W, H = 900, 470
    start(W, H, "Step 18: the hipbelt onto the Cordura lumbar panel, through the exterior only: pivot lines (H) and "
                "edge lines (L) across the middle; the bottom edge line closes the belt's opening.")
    K = 30.0
    ox, oy = 450, 110
    T = lambda u, h: (ox + u * K, oy + (6.0 - h) * K)
    panel(20, 40, "a", "From the harness side, belt over the lumbar")
    group(18)
    add(f'<rect x="{T(-5.5, 0)[0]:.1f}" y="{T(0, 5.5)[1]:.1f}" width="{11 * K:.1f}" height="{5.5 * K:.1f}" fill="{CORDURA}" stroke="{ULTRA_E}"/>')
    end()
    group(15)
    add(f'<rect x="{T(-5.5, 0)[0]:.1f}" y="{T(0, 7.0)[1]:.1f}" width="{11 * K:.1f}" height="{1.5 * K:.1f}" fill="{ULTRA}" stroke="{ULTRA_E}"/>')
    end()
    group(14)
    belt = [(u, 3.0 + v) for u, v in belt_outline(0.0)]
    add(f'<path d="{path([T(u, h) for u, h in belt])}" fill="url(#chiliD)" fill-opacity="0.9" stroke="{ULTRA_E}" stroke-width="1.4"/>')
    for sg in (-1, 1):
        x = T(sg * BELT_PIV, 0)[0]
        bar = f"M{x:.1f},{T(0, 5.0)[1]:.1f} L{x:.1f},{T(0, 1.0)[1]:.1f}"
        add(f'<path d="{bar}" stroke="{INK}" stroke-width="3.4"/>')
        add(f'<path d="{bar}" stroke="{THREAD}" stroke-width="1.6"/>')
    for h in (1.125, 4.875):
        ln = f"M{T(-BELT_LH, 0)[0]:.1f},{T(0, h)[1]:.1f} L{T(BELT_LH, 0)[0]:.1f},{T(0, h)[1]:.1f}"
        add(f'<path d="{ln}" stroke="{INK}" stroke-width="3.4"/>')
        add(f'<path d="{ln}" stroke="{THREAD}" stroke-width="1.6"/>')
    end()
    for u in (-SLV_X1_, -SLV_X0_, SLV_X0_, SLV_X1_):
        x = T(u, 0)[0]
        add(f'<line x1="{x:.1f}" y1="{T(0, 6.8)[1]:.1f}" x2="{x:.1f}" y2="{T(0, 0)[1]:.1f}" stroke="{THREAD}" stroke-width="0.9" stroke-dasharray="3 3"/>')
    leader(*T(BELT_PIV, 4.2), T(BELT_PIV, 0)[0] + 150, T(0, 6.4)[1], "", rows=["H: pivot lines, in the foam", "gaps beside the stays"])
    leader(*T(-1.2, 1.125), T(-6.5, 0)[0], T(0, 0)[1] + 34, "", anchor="end", rows=["L: bottom edge line;", "closes the opening"])
    leader(*T(-1.2, 4.875), T(-6.5, 0)[0], T(0, 5.8)[1], "", anchor="end", rows=["L: top edge line"])
    leader(*T(SLV_X0_, 0.3), T(1.2, 0)[0], T(0, 0)[1] + 34, "", rows=["where the stay sleeves", "will sit: dotted"])
    leader(*T(8.5, 3.0), T(9.5, 0)[0], T(0, 0)[1] + 34, "", rows=["wings free past H"])
    lines(30, H - 40, ["Through the belt and the lumbar panel only. Keep the stitching off the foam."], fill=MUTED)
    finish(18)


SLV_X0_, SLV_X1_ = 2.5, 3.5
SLV_BOT_ = 0.375                # the sleeve's bottom fold, this far above the bottom seam line, clear of its roll


# ============================== STEP 20: stay sleeves onto the interior back =======================================
def step20():
    W, H = 900, 560
    start(W, H, "Step 20: stay sleeves onto the inside of the interior back, flat: each bottom end turned up 2 in under "
                "itself, its fold 3/8 above the bottom seam line, each top flap's tail under its top; both edges sewn.")
    K = 15.0
    ox, oy = 300, 505
    T = lambda u, h: (ox + u * K, oy - h * K)
    panel(20, 40, "a", "The interior back's inside face, laid flat")
    group(15)
    xl_, xr_, yt_ = T(-5.5, 0)[0], T(5.5, 0)[0], T(0, 28.3)[1]          # on up past the top seam: a break line, it carries on to [32]
    zz = " ".join(f"L{xr_ - i * (xr_ - xl_) / 10:.1f},{yt_ + (4 if i % 2 else -4):.1f}" for i in range(11))
    add(f'<path d="M{xl_:.1f},{T(0, -SA)[1]:.1f} L{xr_:.1f},{T(0, -SA)[1]:.1f} {zz} Z" fill="#5A5D63" stroke="{ULTRA_E}"/>')
    end()
    for h_ in (23, 0):
        add(f'<line x1="{xl_:.1f}" y1="{T(0, h_)[1]:.1f}" x2="{xr_:.1f}" y2="{T(0, h_)[1]:.1f}" stroke="{THREAD}" stroke-width="1" stroke-dasharray="10 3 2 3"/>')
    group(10)
    for sg in (-1, 1):
        x0, x1 = sorted((T(sg * SLV_X0_, 0)[0], T(sg * SLV_X1_, 0)[0]))
        add(f'<rect x="{x0:.1f}" y="{T(0, 22.5)[1]:.1f}" width="{x1 - x0:.1f}" height="{(22.5 - SLV_BOT_) * K:.1f}" fill="{WEB}" stroke="{WEB_E}"/>')
        add(f'<rect x="{x0 + 1:.1f}" y="{T(0, SLV_BOT_ + 2)[1]:.1f}" width="{x1 - x0 - 2:.1f}" height="{2 * K:.1f}" fill="none" '
            f'stroke="{WEB_E}" stroke-width="1" stroke-dasharray="2 2"/>')          # the turned-up end, under it
        for xx in (x0 + 2.5, x1 - 2.5):
            stitch(f"M{xx:.1f},{T(0, 22.3)[1]:.1f} L{xx:.1f},{T(0, SLV_BOT_ + 0.1)[1]:.1f}", w=1.2, dash="4 3")
        add(f'<rect x="{x0 + 2:.1f}" y="{T(0, 22.5)[1]:.1f}" width="{x1 - x0 - 4:.1f}" height="{3.0 * K:.1f}" fill="{HW}" fill-opacity="0.5"/>')
        # the top flap: its tail under the sleeve's top, caught only by the sleeve's edge stitching; the rest
        # points up, loose until the exterior's top seam catches it (step 23), then folds down over the sleeve's top
        add(f'<rect x="{x0:.1f}" y="{T(0, 27.0)[1]:.1f}" width="{x1 - x0:.1f}" height="{4.5 * K:.1f}" fill="{WEB}" stroke="{WEB_E}" '
            f'stroke-dasharray="3 2" fill-opacity="0.6"/>')
        add(f'<rect x="{x0:.1f}" y="{T(0, 22.5)[1]:.1f}" width="{x1 - x0:.1f}" height="{1.5 * K:.1f}" fill="none" stroke="{THREAD}" '
            f'stroke-width="1" stroke-dasharray="3 2"/>')
    end()
    xr = T(3.5, 0)[0]
    leader(xr - 2, T(0, 12)[1], xr_ + 30, T(0, 12)[1], "", rows=["both edges stitched, fold to", "the top of the webbing", "[22 1/2]; nothing across", "the sleeve itself"])
    leader(xr - 4, T(0, 21)[1], xr_ + 30, T(0, 21.4)[1], "", rows=["hook-and-loop, 3 in,", "at the sleeve's top"])
    leader(xr - 4, T(0, 25.5)[1], xr_ + 30, T(0, 26.6)[1], "", rows=["top flap, pointing up: loose", "until the top seam (23), then", "folds down over the sleeve"])
    leader(xr - 4, T(0, 1.5)[1], xr_ + 30, T(0, 4.6)[1], "", rows=["its end turned up 2 in", "under it, caught by both", "edge rows"])
    leader(T(-4.5, 0)[0], T(0, 23)[1], xl_ - 20, T(0, 23.6)[1], "", anchor="end", rows=["[23]: the exterior's", "top seam, step 23"])
    leader(T(-1.0, 0)[0], T(0, 27.2)[1], xl_ - 20, T(0, 28.0)[1], "", anchor="end", rows=["interior back, on", "up to the top [32]"])
    leader(T(-3.0, 0)[0], T(0, 21.75)[1], xl_ - 20, T(0, 20.6)[1], "", anchor="end",
           rows=["flap's tail, 1 1/2 under the", "sleeve's top, caught by the", "sleeve's edge stitching"])
    leader(T(-3.5, 0)[0] + 2, T(0, 8)[1], xl_ - 20, T(0, 8)[1], "", anchor="end", rows=["1 in webbing, edges", "2 1/2 and 3 1/2", "from center"])
    leader(T(-4.8, 0)[0], T(0, 0)[1], xl_ - 20, T(0, 1.8)[1], "", anchor="end", rows=["bottom seam line,", "1/2 above the cut edge;", "the fold 3/8 above it"])

    cut_line(T(-2.5, 29.2), T(-2.5, -1.6), (1, 0))

    # b: section along the left sleeve's edge row, as the user drew it
    k = 60.0
    bx = 790                                   # the interior back
    by = lambda h: 500 - (h + SA) * k
    panel(640, 40, "b", "Section A–A, along an edge row")
    group(15)
    layer(f"M{bx:.1f},{by(-SA):.1f} L{bx:.1f},{by(6.2):.1f}", "#5A5D63", ULTRA_E, 6)
    end()
    group(10)
    web_line(rpath([(bx - 22, by(6.2)), (bx - 22, by(SLV_BOT_)), (bx - 8, by(SLV_BOT_)), (bx - 8, by(SLV_BOT_ + 2))], r=6), 4)
    end()
    for i in range(12):
        h_ = SLV_BOT_ + 0.25 + i * 0.5
        add(f'<line x1="{bx - 30:.1f}" y1="{by(h_):.1f}" x2="{bx + 8:.1f}" y2="{by(h_):.1f}" stroke="#E79AA8" stroke-width="1.6"/>')
    add(f'<line x1="{bx - 40:.1f}" y1="{by(0):.1f}" x2="{bx + 20:.1f}" y2="{by(0):.1f}" stroke="{THREAD}" stroke-width="1" stroke-dasharray="10 3 2 3"/>')
    text(bx - 120, by(6.0), "inside", size=12, fill=MUTED)
    text(bx + 14, by(6.0), "harness", size=12, fill=MUTED)
    text(bx + 14, by(6.0) + 15, "side", size=12, fill=MUTED)
    leader(bx - 22, by(4.6), bx - 50, by(5.1), "", anchor="end", rows=["stay sleeve"])
    leader(bx - 8, by(1.6), bx - 50, by(3.6), "", anchor="end", rows=["turned-up", "end"])
    leader(bx - 26, by(0.62), bx - 50, by(1.9), "", anchor="end", rows=["edge row,", "every stitch", "through the", "end too"])
    leader(bx - 15, by(SLV_BOT_) + 4, bx - 50, by(0.5) + 16, "", anchor="end", rows=["fold"])
    leader(bx + 3, by(2.8), bx + 24, by(3.1), "", rows=["interior", "back"])
    leader(bx + 14, by(0), bx + 24, by(0.35), "", rows=["seam line"])
    lines(660, 525, ["The stay drops in later, between", "the sleeve and its turned-up end."], size=11.5)
    finish(20)


# ============================== STEP 21: bottom seam ===============================================================
def step21():
    W, H = 900, 540
    start(W, H, "Step 21: bottom seam, double-welted with the backs as A: the Cordura's back edge to the exterior and "
                "interior backs together, the roll turned up, under the stay sleeves; dot to dot, 1/2 in short of each end.")
    K = 26.0
    ox, oy = 300, 290
    T = lambda u, h: (ox + u * K, oy - h * K)
    panel(20, 40, "a", "From inside, the interior back laid down")
    group(15)
    add(f'<rect x="{T(-5.5 - SA, 0)[0]:.1f}" y="{T(0, 6)[1]:.1f}" width="{(WID + 2 * SA) * K:.1f}" height="{6 * K:.1f}" fill="#5A5D63" stroke="{ULTRA_E}"/>')
    end()
    group(18)
    add(f'<rect x="{T(-5.5 - SA, 0)[0]:.1f}" y="{T(0, 0)[1]:.1f}" width="{(WID + 2 * SA) * K:.1f}" height="{3 * K:.1f}" fill="{CORDURA}" stroke="{ULTRA_E}"/>')
    end()
    group(10)
    for sg in (-1, 1):
        x0, x1 = sorted((T(sg * SLV_X0_, 0)[0], T(sg * SLV_X1_, 0)[0]))
        add(f'<rect x="{x0:.1f}" y="{T(0, 6)[1]:.1f}" width="{x1 - x0:.1f}" height="{(6 - SA - SLV_BOT_) * K:.1f}" fill="{WEB}" stroke="{WEB_E}"/>')
        for xx in (x0 + 2.5, x1 - 2.5):
            stitch(f"M{xx:.1f},{T(0, 6)[1]:.1f} L{xx:.1f},{T(0, SA + SLV_BOT_ + 0.1)[1]:.1f}", w=1.2, dash="4 3")
    end()
    sy_ = T(0, 0)[1] - SA * K
    stitch(f"M{T(-5.5, 0)[0]:.1f},{sy_:.1f} L{T(5.5, 0)[0]:.1f},{sy_:.1f}", w=1.8, dash="7 4")
    for sg in (-1, 1):
        add(f'<circle cx="{T(sg * 5.5, 0)[0]:.1f}" cy="{sy_:.1f}" r="4.5" fill="{INK}" stroke="{PAPER}" stroke-width="1"/>')
    leader(T(5.5, 0)[0], sy_, T(4.0, 0)[0], T(0, -3)[1] + 30, "", rows=["dot: stop 1/2 from the end"])
    leader(*T(-3.0, 3.5), T(-5.5 - SA, 0)[0] - 10, T(0, 4.5)[1], "", anchor="end", rows=["stay sleeve (20):", "its fold 3/8", "above the seam"])
    leader(*T(-0.5, 1.5), T(-5.5 - SA, 0)[0] - 10, T(0, 1.6)[1], "", anchor="end", rows=["interior back"])
    leader(*T(-1.0, -1.8), T(-5.5 - SA, 0)[0] - 10, T(0, -2.0)[1], "", anchor="end", rows=["bottom", "(Cordura)"])
    lines(T(-6, 0)[0], T(0, -3)[1] + 60, ["The exterior back lies under the interior, face to the Cordura."])

    cut_line(T(-3.0, 6.4), T(-3.0, -3.4), (1, 0))

    # b: the double welt in section, A up, the harness side on the right; the bottom turns forward under it
    cx, cy, s_, sy2 = 735, 265, 1.5, 1.3
    panel(560, 40, "b", "Cross section A–A: a sleeve")
    at = felled(cx, cy, s=s_, sy=sy2, rot=90, a_len=110, b_len=14, t=6, a_fills=("#5A5D63", CORDURA), b_fill=CORDURA,
                ga=15, gb=18)
    xB, yB = at("B")
    xB = cx - 49 * sy2
    group(18)
    layer(rpath([(xB, cy + 116 * s_), (xB, cy + 136 * s_), (xB - 150, cy + 136 * s_)], r=12), CORDURA, ULTRA_E, 6)
    end()
    group(10)          # the sleeve, against the interior's inside face, its fold just above the roll
    xi, xo = cx + 6.5, cx - 8
    add(f'<rect x="{cx - 3:.1f}" y="{cy - 160:.1f}" width="5" height="{146:.1f}" fill="{HW}" stroke="#2A2C30" stroke-width="0.8"/>')
    web_line(rpath([(xo, cy - 168), (xo, cy - 11), (xi, cy - 11), (xi, cy - 80)], r=6), 4)
    end()
    text(cx - 175, cy - 180, "inside", size=12, fill=MUTED)
    text(cx + 40, cy - 180, "harness side", size=12, fill=MUTED)
    leader(*at("A"), cx + 40, cy - 140, "", rows=["exterior lumbar,", "Cordura (A)"])
    leader(cx + 14, cy - 50, cx + 40, cy - 80, "", rows=["interior", "back (A)"])
    leader(*at("row2"), cx + 40, cy + 30, "", rows=["2: from inside,", "along the roll's", "top edge, just", "under the", "sleeves' folds"])
    leader(*at("row1"), cx + 40, cy + 150, "", rows=["1: plain seam,", "1/2 in"])
    leader(xo, cy - 130, cx - 60, cy - 145, "", anchor="end", rows=["stay sleeve"])
    leader(cx - 0.5, cy - 105, cx - 60, cy - 105, "", anchor="end", rows=["stay, on the fold"])
    leader(xi, cy - 50, cx - 60, cy - 62, "", anchor="end", rows=["its end turned up"])
    leader(*at("curl"), cx - 100, cy + 70, "", anchor="end", rows=["the roll, turned up:", "the backs' allowances", "trimmed to 1/4, the", "bottom's wrapped", "round them"])
    leader(xB - 90, cy + 136 * s_, xB - 90, cy + 136 * s_ + 26, "", rows=["bottom, Cordura (B)"])
    finish(21)


# ============================== STEP 23: exterior top edge ========================================================
def step23():
    W, H = 900, 680
    start(W, H, "Step 23: the exterior back's top edge folds 1/2 in under, with the lifter tabs, grab handle and back "
                "top-strap loops tucked in; two rows through the interior and the sleeves' top flaps.")
    # a: from the harness side
    K = 26.0
    ox, oy = 280, 220
    T = lambda u, h: (ox + u * K, oy - (h - 23.0) * K)
    panel(20, 40, "a", "From the harness side")
    group(15)
    add(f'<rect x="{T(-5.5, 0)[0]:.1f}" y="{T(0, 23)[1]:.1f}" width="{WID * K:.1f}" height="{4.0 * K:.1f}" fill="{ULTRA}" stroke="{ULTRA_E}"/>')
    end()
    for h in (22.85, 22.6):
        stitch(f"M{T(-5.5, 0)[0]:.1f},{T(0, h)[1]:.1f} L{T(5.5, 0)[0]:.1f},{T(0, h)[1]:.1f}", w=1.4)
    ww = 0.625 * K

    def tab(u, up, f):
        x = T(u, 0)[0]
        group(f)
        add(f'<path d="M{x - ww / 2:.1f},{T(0, 23)[1]:.1f} L{x - ww / 2:.1f},{T(0, 23 + up)[1] + 4:.1f} Q{x - ww / 2:.1f},{T(0, 23 + up)[1]:.1f} '
            f'{x - ww / 2 + 4:.1f},{T(0, 23 + up)[1]:.1f} L{x + ww / 2 - 4:.1f},{T(0, 23 + up)[1]:.1f} Q{x + ww / 2:.1f},{T(0, 23 + up)[1]:.1f} '
            f'{x + ww / 2:.1f},{T(0, 23 + up)[1] + 4:.1f} L{x + ww / 2:.1f},{T(0, 23)[1]:.1f} Z" fill="{WEB}" stroke="{WEB_E}"/>')
        end()
    for sg in (-1, 1):
        tab(sg * 3.0, 1.0, 11)
        x = T(sg * 3.0, 0)[0]
        group(11)
        add(f'<rect x="{x - 15:.1f}" y="{T(0, 24.0)[1] - 6:.1f}" width="30" height="12" rx="3" fill="{HW}" stroke="#2A2C30"/>')
        end()
        tab(sg * 4.0, 0.75, 2)
    group(13)
    for sg in (-1, 1):
        x = T(sg * 1.875, 0)[0]
        add(f'<rect x="{x - ww / 2:.1f}" y="{T(0, 23.4)[1]:.1f}" width="{ww:.1f}" height="{0.4 * K:.1f}" fill="{WEB}" stroke="{WEB_E}"/>')
    hd = (f"M{T(-1.875, 0)[0]:.1f},{T(0, 23.4)[1]:.1f} C{T(-1.875, 0)[0]:.1f},{T(0, 25.6)[1]:.1f} "
          f"{T(1.875, 0)[0]:.1f},{T(0, 25.6)[1]:.1f} {T(1.875, 0)[0]:.1f},{T(0, 23.4)[1]:.1f}")
    web_line(hd, ww)
    end()
    leader(T(-3.0, 0)[0] - 15, T(0, 24.0)[1], T(-5.5, 0)[0] - 10, T(0, 25.0)[1], "", anchor="end", rows=["G: lifter tab", "and buckle, at 3"])
    leader(T(-4.0, 0)[0] - ww / 2, T(0, 23.4)[1], T(-5.5, 0)[0] - 10, T(0, 23.2)[1] + 8, "", anchor="end", rows=["K: top-strap", "loop, at 4"])
    leader(*T(0.9, 25.0), T(5.5, 0)[0] + 20, T(0, 25.8)[1], "", rows=["J: grab handle,", "ends at 1 7/8"])
    leader(T(5.2, 0)[0], T(0, 22.6)[1], T(5.5, 0)[0] + 20, T(0, 22.2)[1], "", rows=["two rows through", "everything"])
    text(T(0, 0)[0], T(0, 21.0)[1], "EXTERIOR BACK", size=12, weight=700, anchor="middle", fill=THREAD)

    cut_line(T(3.0, 24.6), T(3.0, 18.6), (1, 0))

    # b: section through a lifter tab, which is also the middle of a stay sleeve (2 1/2 to 3 1/2 from center)
    k = 64.0
    cx, ty = 768, 330                          # the exterior's folded top edge [23]; x: inside to the left, harness side right
    panel(570, 40, "b", "Cross section A–A, at a lifter tab")
    t = 6
    xi = cx - 27                               # the interior back
    xt = cx - 19.5                             # the lifter tab, between the exterior's fold and the interior
    bot = ty + 4.4 * k                         # [18 5/8], where the section stops
    group(15)                                  # foam between the backs, stopping below the seam
    add(f'<rect x="{cx - 20:.1f}" y="{ty + 0.62 * k:.1f}" width="15" height="{bot - ty - 0.62 * k:.1f}" fill="{FOAM}" stroke="{FOAM_E}"/>')
    end()
    group(15)                                  # interior back: on up past the seam, to the top edge [32]
    layer(f"M{xi:.1f},{bot:.1f} L{xi:.1f},{ty - 1.3 * k:.1f}", "#5A5D63", ULTRA_E, t)
    yb_ = ty - 1.3 * k                         # break mark: it carries on
    add(f'<path d="M{xi - 9:.1f},{yb_ + 6:.1f} L{xi - 3:.1f},{yb_ + 1:.1f} L{xi + 3:.1f},{yb_ + 7:.1f} L{xi + 9:.1f},{yb_ + 2:.1f}" '
        f'fill="none" stroke="{INK}" stroke-width="1.2"/>')
    end()
    group(15)                                  # exterior: up the harness side, its top folded 1/2 under, toward the interior
    layer(f"M{cx:.1f},{bot:.1f} L{cx:.1f},{ty + 5:.1f} A6,6 0 0 0 {cx - 12:.1f},{ty + 5:.1f} L{cx - 12:.1f},{ty + 0.5 * k:.1f}", ULTRA, ULTRA_E, t)
    end()
    group(11)                                  # the lifter tab: its ends 1/2 down under the fold, up out beside the folded edge
    web_line(f"M{xt:.1f},{ty + 0.5 * k:.1f} L{xt:.1f},{ty - 0.75 * k:.1f}", 4)
    add(f'<rect x="{xt - 3:.1f}" y="{ty - 1.0 * k:.1f}" width="20" height="14" rx="3" fill="{HW}" stroke="#2A2C30"/>')
    end()
    xs, xv, xp = xi - 11, xi - 18, xi - 5      # stay, sleeve webbing, the flap's tail and its run up through the seam
    xo = xi - 15                               # the flap, open: up past a slight bend, where it folds over when closed
    ytop = ty - 4.3 * k                        # its free end
    group(10)                                  # inside the pack, on the interior's inside face
    add(f'<rect x="{xs - 3:.1f}" y="{ty + 1.0 * k:.1f}" width="6" height="{bot - ty - 1.0 * k:.1f}" fill="{STAY}" stroke="{STAY_E}" stroke-width="1"/>')  # stay
    web_line(f"M{xv:.1f},{bot:.1f} L{xv:.1f},{ty + 0.5 * k:.1f}", 4)                                                     # sleeve
    add(f'<rect x="{xv - 5:.1f}" y="{ty + 0.55 * k:.1f}" width="2" height="{3.0 * k:.1f}" fill="{HOOK}"/>')             # hook, on the sleeve
    web_line(f"M{xp:.1f},{ty + 2.0 * k:.1f} L{xp:.1f},{ty - 0.12 * k:.1f} Q{xp:.1f},{ty - 0.3 * k:.1f} {xo:.1f},{ty - 0.42 * k:.1f} "
             f"L{xo:.1f},{ytop:.1f}", 4)        # top flap: tail under the sleeve, up through the seam, a slight bend, open
    add(f'<rect x="{xo - 5:.1f}" y="{ytop + 2:.1f}" width="2" height="{3.0 * k:.1f}" fill="{HOOK}"/>')                   # its mate: on the face that turns to the sleeve when the flap folds down
    end()
    for y in (ty + 0.12 * k, ty + 0.34 * k):
        hstitch(xi - 9, cx + 6, y)
    text(cx + 14, bot + 20, "harness side", size=12, fill=MUTED)
    text(xv - 14, bot + 20, "inside", size=12, fill=MUTED, anchor="end")
    L, Rx = xv - 40, cx + 22
    leader(xo - 4, ytop + 1.2 * k, L, ytop + 0.9 * k, "", anchor="end", rows=["hook-and-loop, 3 in,", "on the flap's end..."])
    leader(xo, ytop + 2.6 * k, L, ytop + 2.0 * k, "", anchor="end", rows=["top flap, open: one", "strip; closed, it folds", "down at the bend, over", "the sleeve's top"])
    leader(xi, ty - 1.1 * k, L, ty - 1.15 * k, "", anchor="end", rows=["interior back,", "on up to [32]"])
    leader(xp, ty - 0.05 * k, L, ty - 0.35 * k, "", anchor="end", rows=["up through both rows"])
    leader(xv, ty + 0.75 * k, L, ty + 0.25 * k, "", anchor="end", rows=["sleeve, 1 in web-", "bing: top 22 1/2"])
    leader(xp, ty + 1.4 * k, L, ty + 0.95 * k, "", anchor="end", rows=["flap's tail, under the", "sleeve, caught by", "its edge stitching"])
    leader(xv - 4, ty + 2.4 * k, L, ty + 2.0 * k, "", anchor="end", rows=["...and on the sleeve"])
    leader(xs, ty + 3.4 * k, L, ty + 2.75 * k, "", anchor="end", rows=["stay, its top", "at ~22"])
    leader(xt, ty - 0.5 * k, Rx, ty - 0.7 * k, "", rows=["tab: its ends", "under the fold,", "by the interior"])
    leader(cx + 4, ty + 0.34 * k, Rx, ty + 0.2 * k, "", rows=["two rows", "through all"])
    leader(cx, ty + 1.6 * k, Rx, ty + 1.4 * k, "", rows=["exterior back"])
    leader(cx - 10, ty + 2.6 * k, Rx, ty + 2.4 * k, "", rows=["foam: stops", "below the", "seam"])
    finish(23)


def vstitch(x, y0, y1):
    """A stitch seen in section, running up and down through the layers."""
    add(f'<line x1="{x:.1f}" y1="{y0:.1f}" x2="{x:.1f}" y2="{y1:.1f}" stroke="{INK}" stroke-width="3.4"/>')
    add(f'<line x1="{x:.1f}" y1="{y0:.1f}" x2="{x:.1f}" y2="{y1:.1f}" stroke="{THREAD}" stroke-width="1.6"/>')


# ============================== STEP 24: first back corner seam ===================================================
def step24():
    W, H = 900, 560
    start(W, H, "Step 24: the first back corner seam, from the dot up. It catches the lower strap webbing and its "
                "wedge at the bottom, laid on the exterior, and the base ends at 9 and 21 in with the snowshoe tabs' ends just above and below them, "
                "laid on the side panel; then it is double-welted with the backs as A.")
    K = 14.0
    ox, oy = 250, 500                          # the corner at the ground
    T = lambda u, h: (ox + u * K, oy - h * K)
    panel(20, 40, "a", "The corner, opened out")
    group(9)
    add(f'<rect x="{T(-DEP, 0)[0]:.1f}" y="{T(0, 22)[1]:.1f}" width="{DEP * K:.1f}" height="{22 * K:.1f}" fill="{ULTRA}" stroke="{ULTRA_E}"/>')
    add(f'<rect x="{T(-DEP, 0)[0]:.1f}" y="{T(0, 32)[1]:.1f}" width="{DEP * K:.1f}" height="{10 * K:.1f}" fill="#5A5D63" stroke="{ULTRA_E}"/>')
    end()
    group(15)
    for h0, h1, fill in ((0, 5.5, CORDURA), (5.5, 19.9, "#5A5D63"), (19.9, 23, ULTRA), (23, 32, "#3A3D42")):
        add(f'<rect x="{T(0, 0)[0]:.1f}" y="{T(0, h1)[1]:.1f}" width="{7 * K:.1f}" height="{(h1 - h0) * K:.1f}" fill="{fill}" stroke="{ULTRA_E}"/>')
    end()
    stitch(f"M{T(0, 0)[0]:.1f},{T(0, 0.02)[1]:.1f} L{T(0, 0)[0]:.1f},{T(0, 32)[1]:.1f}", w=2.2, dash="7 4")
    add(f'<circle cx="{T(0, 0)[0]:.1f}" cy="{T(0, 0)[1]:.1f}" r="4.5" fill="{INK}" stroke="{PAPER}" stroke-width="1"/>')
    ww = 0.625 * K
    group(8)
    for h in (9.0, 21.0):
        add(f'<rect x="{T(-DEP, 0)[0]:.1f}" y="{T(0, h)[1] - ww / 2:.1f}" width="{DEP * K:.1f}" height="{ww:.1f}" fill="{WEB}" stroke="{WEB_E}"/>')
        for sg in (-1, 1):                     # the snowshoe tab: its ends 3/4 above and below the base's center
            for w_, c_ in ((ww + 1.6, THREAD), (ww, "#3A3A3A")):
                add(f'<line x1="{T(0, 0)[0]:.1f}" y1="{T(0, h + sg * 0.75)[1]:.1f}" x2="{T(-2.4, 0)[0]:.1f}" y2="{T(0, h)[1] - sg * 1.5:.1f}" '
                    f'stroke="{c_}" stroke-width="{w_:.1f}"/>')
    end()
    group(12)                                  # the wedge's 45 end along the seam, pointing up and in, the fold below
    r2 = math.sqrt(2)
    WG_L, WG_W0, WG_W1, h0 = 5.5, 1.75, 1.25, 1.0
    at = lambda t, o: T((t - o) / r2, h0 + (t + o) / r2)     # t along the fold, o across it, from the fold's corner
    web = [at(o, o) for o in (WG_W1 / 2 - 0.3125, WG_W1 / 2 + 0.3125)]
    web = [web[0], at(8.5, WG_W1 / 2 - 0.3125), at(8.5, WG_W1 / 2 + 0.3125), web[1]]
    add(f'<path d="{path(web)}" fill="{WEB}" stroke="{WEB_E}"/>')
    add(f'<path d="{path([at(0, 0), at(WG_W0, WG_W0), at(WG_L, WG_W1), at(WG_L, 0)])}" fill="url(#chiliD)" stroke="{ULTRA_E}" stroke-width="1.2"/>')
    bq = [at(0.36 + 0.18, 0.36), at(WG_L - 0.125, 0.36), at(WG_L - 0.125, 0.89), at(0.89 + 0.18, 0.89)]   # its box stitch (step 3)
    add(f'<path d="{path(bq)}" fill="none" stroke="{THREAD}" stroke-width="1.1"/>')
    end()
    group(12)                                  # the strap backer: hidden, on the side panel's wrong side, behind the wedge's end
    add(f'<rect x="{T(-1, 0)[0]:.1f}" y="{T(0, h0 + 2.75)[1]:.1f}" width="{1 * K:.1f}" height="{3 * K:.1f}" fill="none" '
        f'stroke="{THREAD}" stroke-width="1.2" stroke-dasharray="4 3"/>')
    end()
    R = T(7, 0)[0] + 20
    leader(*T(-1.5, 21), T(-DEP, 0)[0] - 10, T(0, 21)[1], "", anchor="end", rows=["21: upper base end,", "the tab's ends either", "side of it"])
    leader(*T(-1.5, 9), T(-DEP, 0)[0] - 10, T(0, 12.4)[1], "", anchor="end", rows=["9: lower base end,", "the tab's ends either", "side of it"])
    leader(*T(-0.5, 2.6), T(-DEP, 0)[0] - 10, T(0, 3.2)[1], "", anchor="end", rows=["strap backer, inside", "(hidden): UltraGrid,", "folded, 3 in"])
    leader(*at(3.0, 0.5), R, T(0, 4.6)[1], "", rows=["strap webbing in its wedge, 45\u00b0", "up from the seam, laid on the", "exterior: comes out on the", "harness side"])
    leader(*T(0, 14), R, T(0, 14)[1], "", rows=["back corner seam, from", "the dot to the top"])
    leader(*T(0, 0), R, T(0, 0)[1] + 6, "", rows=["dot: where the bottom", "seam stopped"])
    leader(*T(-3, 26), T(-DEP, 0)[0] - 10, T(0, 27)[1], "", anchor="end", rows=["top band"])
    leader(*T(3.5, 27.5), R, T(0, 27.5)[1], "", rows=["interior back alone", "above the exterior's", "top edge [23]"])
    text(T(-DEP / 2, 0)[0], T(0, 15)[1], "SIDE", size=12, weight=700, anchor="middle", fill=THREAD)
    text(T(3.5, 0)[0], T(0, 12)[1], "BACK", size=12, weight=700, anchor="middle", fill=THREAD)
    text(T(3.5, 0)[0], T(0, 12)[1] + 15, "(exterior)", size=11, anchor="middle", fill=THREAD)

    cut_line(T(-DEP - 1.4, 9.0), T(7 + 1.4, 9.0), (0, 1))

    # b: section across the seam at 9 in, opened flat, outside up: the user's double welt, mirrored so the backs (A,
    # two layers) run right and the side panel (B) left, the lower base on its outside face, its end in the plain seam
    panel(560, 40, "b", "Cross section A\u2013A, at 9 in, opened flat")
    at = felled(800, 290, s=1.4, sy=1.2, flip=True, a_len=60, b_len=70, t=5, a_fills=("#5A5D63", ULTRA), b_fill=ULTRA, web=True, ga=15, gb=9)
    text(585, 240, "outside", size=12, fill=MUTED)
    text(585, 395, "inside", size=12, fill=MUTED)
    leader(*at("A"), at("A")[0] + 10, 150, "", anchor="end", rows=["exterior and", "interior backs (A)"])
    leader(*at("B"), 610, 425, "", rows=["side panel (B)"])
    leader(*at("web"), at("web")[0] - 10, 160, "", rows=["lower base: its end", "in the plain seam, on", "the side's outside face"])
    leader(*at("row1"), at("row1")[0] + 10, 455, "", rows=["1: face seam, 1/2 in:", "side, webbing, backs"])
    leader(*at("row2"), at("row2")[0] + 10, 400, "", rows=["2: second row,", "from outside"])
    lines(560, H - 66, ["Lay the tabs and base ends on the side panel and", "the strap webbing on the exterior. The tab's two",
                        "ends go in 3/4 above and below the base, out of", "this section."], fill=INK)
    finish(24)


# ============================== STEP 25: second back corner seam, in runs =========================================
def step25():
    W, H = 900, 540
    start(W, H, "Step 25: the second back corner seam closes the body into a tube, the sides' bottom edges still open. Two passes, each one continuous line with no "
                "thread cuts: the face seam with the pack inside out, then the double welt's second row from the right side, "
                "paused with the needle down while the next stretch of the wall is folded back over the arm.")
    K = 12.0
    ox, oy = 170, 490
    T = lambda u, h: (ox + u * K, oy - h * K)
    panel(20, 40, "a", "Two passes, from the bottom corner up")
    group(9)
    add(f'<rect x="{T(-4, 0)[0]:.1f}" y="{T(0, 32)[1]:.1f}" width="{4 * K:.1f}" height="{32 * K:.1f}" fill="{ULTRA}" stroke="{ULTRA_E}"/>')
    end()
    group(15)
    add(f'<rect x="{T(0, 0)[0]:.1f}" y="{T(0, 32)[1]:.1f}" width="{4 * K:.1f}" height="{32 * K:.1f}" fill="#5A5D63" stroke="{ULTRA_E}"/>')
    end()
    xf, xw = T(0, 0)[0], T(0.75, 0)[0]
    stitch(f"M{xf:.1f},{T(0, 0)[1] - 3:.1f} L{xf:.1f},{T(0, 32)[1] + 3:.1f}", w=2.0, dash="7 4")    # 1: face seam
    for x_ in (xw,):                                                                               # 2: the second row
        stitch(f"M{x_:.1f},{T(0, 0)[1] - 3:.1f} L{x_:.1f},{T(0, 32)[1] + 3:.1f}", w=2.0, dash="3 3")
        for h in (6, 12, 18, 24):              # where each row pauses, needle down: no cut
            add(f'<circle cx="{x_:.1f}" cy="{T(0, h)[1]:.1f}" r="3.2" fill="{THREAD}" stroke="{INK}" stroke-width="1"/>')
    for xx, n, ym, x_ in ((xf - 34, 1, T(0, 9)[1], xf), (xw + 44, 2, T(0, 9)[1], xw)):
        add(f'<line x1="{xx:.1f}" y1="{ym:.1f}" x2="{x_:.1f}" y2="{ym:.1f}" stroke="{INK}" stroke-width="1"/>')
        add(f'<circle cx="{xx:.1f}" cy="{ym:.1f}" r="10" fill="{PAPER}" stroke="{INK}" stroke-width="1.2"/>')
        text(xx, ym + 4, str(n), size=11, weight=700, anchor="middle")
    text(T(-2, 0)[0], T(0, 0)[1] + 18, "side", size=11.5, fill=MUTED, anchor="middle")
    text(T(2, 0)[0], T(0, 0)[1] + 18, "back", size=11.5, fill=MUTED, anchor="middle")
    leader(xw, T(0, 18)[1], T(4, 0)[0] + 80, T(0, 24)[1], "", rows=["pause, needle down: fold", "the next stretch of the", "wall back over the arm", "(an example spacing)"])
    lines(T(4, 0)[0] + 80, T(0, 15)[1], ["1. Face seam, right sides together with", "the pack inside out: one go, corner to top.", "",
                                         "Roll the allowances toward the back, the", "side's round the backs' (as in Before", "sewing), and tape-baste the roll.", "",
                                         "2. Turn it right side out; sew the second", "row from the outside, one continuous", "line from the corner up."], fill=INK)

    # b: why: the bucket, from above, around the machine's free arm
    k = 22.0
    bx, by = 560, 150
    panel(520, 40, "b", "The double welt: the pack is a tube now")
    add(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{WID * k:.1f}" height="{DEP * k:.1f}" fill="none" stroke="{ULTRA}" stroke-width="7"/>')
    add(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{WID * k:.1f}" height="{DEP * k:.1f}" fill="none" stroke="{ULTRA_E}" stroke-width="1"/>')
    # the machine's arm, reaching in from the open top toward the last corner
    add(f'<rect x="{bx + WID * k - 70:.1f}" y="{by + DEP * k - 44:.1f}" width="60" height="34" rx="8" fill="{HW}" fill-opacity="0.6" stroke="#2A2C30"/>')
    add(f'<circle cx="{bx + WID * k:.1f}" cy="{by + DEP * k:.1f}" r="5" fill="{INK}"/>')
    leader(bx + WID * k, by + DEP * k, bx + WID * k - 10, by + DEP * k + 50, "", anchor="end", rows=["the last corner's second row: needle here"])
    leader(bx + WID * k - 40, by + DEP * k - 27, bx + 40, by - 30, "", rows=["machine's arm, inside the body"])
    lines(bx, by + DEP * k + 90, ["Seen from above, the arm in from the top. Sew each", "row from outside: fold a short stretch of the wall",
                                  "back on itself, inside out, and roll that fold down", "as you go.", "",
                                  "On a machine that feeds along its arm, sew each row", "in one pass, from the top down to the corner."], fill=MUTED)
    finish(25)


# ============================== STEP 26: side bottom seams, inside out ============================================
def step26():
    W, H = 900, 520
    start(W, H, "Step 26: side bottom seams, one side at a time, with the pack inside out: the side's bottom edge to the "
                "base's side edge, dot to dot, double-welted with the side as A, the roll turned up. This closes the bucket.")
    K = 21.0
    bx0, by0 = 230, 150                       # the base's front-left corner (seam lines)
    T = lambda u, v: (bx0 + u * K, by0 + v * K)   # u: across the base (11), v: front to back (8)
    panel(20, 40, "a", "From below, inside out: the base and its edges")
    group(17)   # the front's wrap-up and the backs, beyond the base's front and back edges, already joined
    add(f'<rect x="{T(0, 0)[0]:.1f}" y="{T(0, -2.2)[1]:.1f}" width="{WID * K:.1f}" height="{2.2 * K:.1f}" fill="{CORDURA}" stroke="{ULTRA_E}"/>')
    end()
    group(15)
    add(f'<rect x="{T(0, 0)[0]:.1f}" y="{T(0, DEP)[1]:.1f}" width="{WID * K:.1f}" height="{2.2 * K:.1f}" fill="#5A5D63" stroke="{ULTRA_E}"/>')
    end()
    group(18)
    add(f'<rect x="{T(0, 0)[0]:.1f}" y="{T(0, 0)[1]:.1f}" width="{WID * K:.1f}" height="{DEP * K:.1f}" fill="{CORDURA}" stroke="{ULTRA_E}"/>')
    end()
    group(9)    # the sides, their bottom edges along the base's side edges
    for x0 in (T(-2.2, 0)[0], T(WID, 0)[0]):
        add(f'<rect x="{x0:.1f}" y="{T(0, -2.2)[1]:.1f}" width="{2.2 * K:.1f}" height="{(DEP + 4.4) * K:.1f}" fill="{ULTRA}" stroke="{ULTRA_E}"/>')
    end()
    add(f'<line x1="{T(0, -0.04)[0]:.1f}" y1="{T(0, 0)[1]:.1f}" x2="{T(WID, 0)[0]:.1f}" y2="{T(0, 0)[1]:.1f}" stroke="{ULTRA_E}" stroke-width="2"/>')
    add(f'<line x1="{T(0, 0)[0]:.1f}" y1="{T(0, DEP)[1]:.1f}" x2="{T(WID, 0)[0]:.1f}" y2="{T(0, DEP)[1]:.1f}" stroke="{ULTRA_E}" stroke-width="2.4"/>')
    for u in (0, WID):                         # the corner seams, ending at the dots
        for v0, v1 in ((-2.2, 0), (DEP, DEP + 2.2)):
            add(f'<line x1="{T(u, 0)[0]:.1f}" y1="{T(0, v0)[1]:.1f}" x2="{T(u, 0)[0]:.1f}" y2="{T(0, v1)[1]:.1f}" stroke="{ULTRA_E}" stroke-width="2.4"/>')
    stitch(f"M{T(0, 0)[0]:.1f},{T(0, 0)[1]:.1f} L{T(0, DEP)[0]:.1f},{T(0, DEP)[1]:.1f}", w=2.2, dash="7 4")
    add(f'<line x1="{T(WID, 0)[0]:.1f}" y1="{T(0, 0)[1]:.1f}" x2="{T(WID, 0)[0]:.1f}" y2="{T(0, DEP)[1]:.1f}" stroke="{INK}" '
        f'stroke-width="1.2" stroke-dasharray="3 4"/>')
    for u in (0, WID):
        for v in (0, DEP):
            add(f'<circle cx="{T(u, 0)[0]:.1f}" cy="{T(0, v)[1]:.1f}" r="4.5" fill="{INK}" stroke="{PAPER}" stroke-width="1"/>')
    xr, xl = T(WID + 2.2, 0)[0] + 14, T(-2.2, 0)[0] - 14
    leader(*T(0, 0), xl, T(0, -1.2)[1], "", anchor="end", rows=["dot: the front", "corner seam's end,", "on the fold"])
    leader(*T(0, DEP), xl, T(0, DEP + 1.2)[1], "", anchor="end", rows=["dot: the back", "corner seam's end"])
    leader(T(0, 0)[0], T(0, 4.0)[1], xl, T(0, 3.6)[1], "", anchor="end", rows=["side bottom", "seam, now: dot", "to dot, backtacked"])
    leader(T(-1.1, 0)[0], T(0, DEP + 1.6)[1], xl, T(0, DEP + 3.4)[1], "", anchor="end", rows=["side (A)"])
    leader(T(WID, 0)[0], T(0, 4.0)[1], xr, T(0, 4.0)[1], "", rows=["the other", "side, next"])
    text(T(WID / 2, 0)[0], T(0, DEP / 2)[1] + 4, "base (Cordura, B)", size=12, anchor="middle", fill="#F3E7DD")
    text(T(WID / 2, 0)[0], T(0, -1.1)[1] + 4, "front's Cordura wrap-up", size=11, anchor="middle", fill="#F3E7DD")
    text(T(WID / 2, 0)[0], T(0, DEP + 1.1)[1] + 4, "backs: bottom seam (21)", size=11, anchor="middle", fill=THREAD)

    # b: the double welt in section: the side (A) up, the outside on the right; the base turns in under it
    cx, cy, s_, sy2 = 735, 215, 1.5, 1.3
    panel(560, 40, "b", "Cross section: the double welt")
    at = felled(cx, cy, s=s_, sy=sy2, rot=90, a_len=90, b_len=14, t=6, a_fills=(ULTRA,), b_fill=CORDURA, ga=9, gb=18)
    xB = cx - 33 * sy2
    group(18)
    layer(rpath([(xB, cy + 106 * s_), (xB, cy + 126 * s_), (xB - 140, cy + 126 * s_)], r=12), CORDURA, ULTRA_E, 6)
    end()
    text(cx - 150, cy - 130, "inside", size=12, fill=MUTED)
    text(cx + 30, cy - 130, "outside", size=12, fill=MUTED)
    leader(*at("A"), cx + 40, cy - 90, "", rows=["side (A)"])
    leader(*at("row2"), cx + 40, cy + 10, "", rows=["2: from inside,", "right to each", "corner, over the", "corner seam's", "roll end"])
    leader(*at("row1"), cx + 40, cy + 140, "", rows=["1: plain seam,", "1/2 in"])
    leader(*at("curl"), cx - 90, cy + 40, "", anchor="end", rows=["the roll,", "turned up"])
    leader(xB - 80, cy + 126 * s_, xB - 80, cy + 126 * s_ + 26, "", rows=["base, Cordura (B)"])
    lines(560, H - 54, ["Inside out, the pack's inside faces you:", "sew both rows from there. Roll the body",
                        "down out of the way to reach each edge."], size=11.5)
    finish(26)


# ============================== STEP 27: back sleeve ==============================================================
def step27():
    W, H = 900, 330
    start(W, H, "Step 27: the back roll-top sleeve (made at step 19), straddling the raw top edge across the interior back and "
                "the top band's ends, from one side's center to the other's.")
    K = 21.0
    ox, oy = 50, 150
    panel(20, 40, "a", "Roll-top sleeves: the top edge from inside, opened out around the pack")
    segs = [("side, half", 4, "#5A5D63"), ("back", 11, "#3A3D42"), ("side", 8, "#5A5D63"), ("front", 11, "#5A5D63"), ("side, half", 4, "#5A5D63")]
    x = ox
    xs = [ox]
    for name, w, fill in segs:
        add(f'<rect x="{x:.1f}" y="{oy:.1f}" width="{w * K:.1f}" height="{3.5 * K:.1f}" fill="{fill}" stroke="{ULTRA_E}"/>')
        text(x + w * K / 2, oy + 3.5 * K - 10, name, size=11.5, anchor="middle", fill=THREAD)
        x += w * K
        xs.append(x)
    for xc in xs[1:-1]:
        add(f'<line x1="{xc:.1f}" y1="{oy - 6:.1f}" x2="{xc:.1f}" y2="{oy + 3.5 * K + 6:.1f}" stroke="{THREAD}" stroke-width="1" stroke-dasharray="10 3 2 3"/>')
    group(1)
    # the front sleeve, on since step 14; the back sleeve now
    add(f'<rect x="{xs[3] - 4 * K:.1f}" y="{oy:.1f}" width="{19 * K:.1f}" height="{1.0 * K:.1f}" fill="#6A6D73" stroke="{ULTRA_E}" fill-opacity="0.7"/>')
    add(f'<rect x="{ox:.1f}" y="{oy:.1f}" width="{19 * K:.1f}" height="{1.0 * K:.1f}" fill="#7A7D83" stroke="{INK}" stroke-width="1.4"/>')
    for yy in (oy + 2, oy + 0.875 * K):
        stitch(f"M{ox + 4:.1f},{yy:.1f} L{ox + 19 * K - 4:.1f},{yy:.1f}", w=1.4)
    end()
    text(ox + 19 * K / 2, oy + 0.62 * K, "BACK ROLL-TOP SLEEVE, now", size=11, weight=700, anchor="middle", fill=INK)
    text(xs[3] + 7 * K / 2 - 50, oy + 0.62 * K, "front roll-top sleeve (14)", size=11, anchor="middle", fill=PAPER)
    for xc in (xs[1], xs[2]):
        leader(xc, oy + 2.0 * K, xc + 20, oy + 4.6 * K, "", rows=["back corner seam"])
    leader(ox, oy + 0.5 * K, ox + 10, oy - 40, "", rows=["ends meet the front sleeve's at each side's center"])
    lines(30, oy + 6.2 * K, ["Made at step 19; it straddles the raw top edge and two rows hold it, as the front sleeve does (section",
                             "in step 14); its ends stay open for the Rigilene. Sew it with the top edge turned out, a stretch at a time,",
                             "as in step 25."])
    finish(27)


# ============================== STEP 28: Rigilene and buckle tabs =================================================
def step28():
    W, H = 900, 610
    start(W, H, "Step 28: slide the Rigilene into both roll-top sleeves. Then at each side's center, a short piece of "
                "1/2 in webbing through the buckle's bar, one end into each sleeve's open end, sewn across each end through "
                "the top edge too: it closes the sleeves and hides the webbing's cut ends.")
    K = 75.0
    HW_ = 3.0                                  # inches shown each side of the center
    cx, oy = 270, 150                          # a side's center line, the top edge
    panel(20, 40, "a", "At a side's center, from inside, opened out")
    add(f'<rect x="{cx - HW_ * K:.1f}" y="{oy:.1f}" width="{2 * HW_ * K:.1f}" height="{2.2 * K:.1f}" fill="#5A5D63" stroke="{ULTRA_E}"/>')
    g = 0.12 * K                               # each sleeve's end stops just short of the center, room for the bar
    wy0, wy1 = oy + 0.08 * K, oy + 0.58 * K    # the channel: the Rigilene's place, and the webbing's ends
    group(1)
    for sg in (-1, 1):
        x0, x1 = sorted((cx + sg * g, cx + sg * HW_ * K))
        add(f'<rect x="{x0:.1f}" y="{oy:.1f}" width="{x1 - x0:.1f}" height="{1.0 * K:.1f}" fill="#6A6D73" stroke="{ULTRA_E}"/>')
        rx0, rx1 = sorted((cx + sg * 1.0 * K, cx + sg * HW_ * K))       # the Rigilene, stopping 1 in short of the center
        add(f'<rect x="{rx0:.1f}" y="{wy0:.1f}" width="{rx1 - rx0:.1f}" height="{wy1 - wy0:.1f}" fill="#9FB8CC" fill-opacity="0.75"/>')
        for yy in (oy + 0.625 * K, oy + 0.875 * K):
            sx0, sx1 = sorted((cx + sg * 0.2 * K, cx + sg * HW_ * K))
            stitch(f"M{sx0:.1f},{yy:.1f} L{sx1:.1f},{yy:.1f}", w=1.2)
    end()
    group(1)
    add(f'<rect x="{cx - g - 1:.1f}" y="{wy0:.1f}" width="{2 * g + 2:.1f}" height="{wy1 - wy0:.1f}" fill="{WEB}" stroke="{WEB_E}"/>')   # between the ends
    add(f'<rect x="{cx - 0.75 * K:.1f}" y="{wy0:.1f}" width="{1.5 * K:.1f}" height="{wy1 - wy0:.1f}" fill="none" '
        f'stroke="{THREAD}" stroke-width="1" stroke-dasharray="3 3"/>')                                      # its ends, inside
    add(f'<rect x="{cx - 3:.1f}" y="{wy0 - 7:.1f}" width="6" height="{wy1 - wy0 + 14:.1f}" rx="2" fill="{HW}" stroke="#2A2C30" stroke-width="1.2"/>')
    for sg in (-1, 1):                         # sewn across each sleeve's end, through the webbing
        for d in (0.3, 0.5):
            xx = cx + sg * d * K
            add(f'<line x1="{xx:.1f}" y1="{oy + 3:.1f}" x2="{xx:.1f}" y2="{oy + 1.0 * K - 3:.1f}" stroke="{THREAD}" stroke-width="1.4"/>')
    end()
    add(f'<line x1="{cx:.1f}" y1="{oy + 1.0 * K + 4:.1f}" x2="{cx:.1f}" y2="{oy + 2.2 * K + 8:.1f}" stroke="{THREAD}" stroke-width="1" stroke-dasharray="10 3 2 3"/>')
    R = cx + HW_ * K + 24
    leader(cx, wy0 - 7, R, oy - 0.9 * K, "", rows=["the buckle's bar: 1/2 in webbing", "passes through it"])
    leader(cx + 0.68 * K, wy0 + 4, R, oy - 0.22 * K, "", rows=["each end 3/4 in into a sleeve (dashed)"])
    leader(cx + 1.8 * K, oy + 0.33 * K, R, oy + 0.42 * K, "", rows=["Rigilene, ~17 in: about", "1 in short of each end"])
    leader(cx + 0.4 * K, oy + 0.95 * K, R, oy + 1.25 * K, "", rows=["sewn across each sleeve's end,", "through the webbing and the top", "edge: closes the sleeve, hides", "the cut end"])
    leader(cx - 2.0 * K, oy + 0.75 * K, cx - 2.0 * K, oy + 2.2 * K + 34, "", rows=["back roll-top sleeve"])
    leader(cx + 2.0 * K, oy + 0.75 * K, cx + 2.0 * K, oy + 2.2 * K + 34, "", rows=["front roll-top sleeve"])
    text(cx, oy + 2.2 * K + 24, "side's center", size=11.5, anchor="middle", fill=MUTED)

    # b: closed, from above: the sleeves together, the webbing folded over the buckle's bar
    panel(20, 400, "b", "Closed, from above: the webbing folds over the bar")
    K2 = 56.0
    ex, yb = 420, 505                          # the sleeves' ends; the line between them
    x0 = 70
    for sg in (-1, 1):                         # -1: back, above; 1: front, below
        yl = yb + sg * 15
        add(f'<line x1="{x0}" y1="{yl:.1f}" x2="{ex - 2:.1f}" y2="{yl:.1f}" stroke="{ULTRA_E}" stroke-width="3"/>')      # the top edge
        y0, y1 = sorted((yb + sg * 2, yb + sg * 12))
        add(f'<rect x="{x0}" y="{y0:.1f}" width="{ex - x0:.1f}" height="{y1 - y0:.1f}" fill="#6A6D73" stroke="{ULTRA_E}"/>')  # sleeve
        add(f'<rect x="{x0}" y="{(y0 + y1) / 2 - 1.5:.1f}" width="{ex - 1.0 * K2 - x0:.1f}" height="3" fill="#9FB8CC"/>')   # Rigilene
        add(f'<rect x="{ex - 0.75 * K2:.1f}" y="{(y0 + y1) / 2 - 2:.1f}" width="{0.75 * K2:.1f}" height="4" fill="{WEB}"/>')  # webbing end
        for d in (0.3, 0.5):                   # through the sleeve, the webbing and the top edge itself
            xx = ex - d * K2
            ya, yz = sorted((yb + sg * 1, yb + sg * 18))
            add(f'<line x1="{xx:.1f}" y1="{ya:.1f}" x2="{xx:.1f}" y2="{yz:.1f}" stroke="{INK}" stroke-width="3"/>')
            add(f'<line x1="{xx:.1f}" y1="{ya:.1f}" x2="{xx:.1f}" y2="{yz:.1f}" stroke="{THREAD}" stroke-width="1.4"/>')
    bx = ex + 0.45 * K2                        # the buckle's bar
    add(f'<path d="M{bx - 5:.1f},{yb - 12:.1f} L{bx + 1.5 * K2:.1f},{yb - 12:.1f} Q{bx + 1.5 * K2 + 10:.1f},{yb:.1f} {bx + 1.5 * K2:.1f},{yb + 12:.1f} '
        f'L{bx - 5:.1f},{yb + 12:.1f} Z" fill="{HW}" stroke="#2A2C30" stroke-width="1.2"/>')
    add(f'<path d="M{ex:.1f},{yb - 7:.1f} L{bx:.1f},{yb - 7:.1f} A7,7 0 0 1 {bx:.1f},{yb + 7:.1f} L{ex:.1f},{yb + 7:.1f}" '
        f'fill="none" stroke="{WEB}" stroke-width="4"/>')
    add(f'<circle cx="{bx:.1f}" cy="{yb:.1f}" r="3" fill="#2A2C30"/>')
    R2 = ex + 2.6 * K2
    leader(x0 + 60, yb - 15, x0 + 40, yb - 52, "", anchor="start", rows=["back top edge and its sleeve"])
    leader(x0 + 60, yb + 15, x0 + 40, yb + 54, "", anchor="start", rows=["front top edge and its sleeve"])
    leader(bx + 1.0 * K2, yb, R2, yb - 26, "", rows=["buckle half: clips to the", "other corner's, over the roll"])
    leader(bx + 4, yb + 7, R2, yb + 22, "", rows=["webbing folded over its bar"])
    leader(ex - 0.4 * K2, yb + 10, ex - 0.4 * K2 + 10, yb + 56, "", anchor="start", rows=["ends sewn in, through the", "top edge too: shows outside"])
    finish(28)


# ============================== the double-welt seam, as the user drew it =========================================
def seam_def():
    W, H = 900, 400
    start(W, H, "The double-welt seam, used on every body seam and the hinge seam: a plain seam, then both allowances "
                "rolled toward piece A, B's folding round A's, and a second row through A, B's allowance and B.")
    panel(20, 40, "a", "1. Plain seam")
    y0, x0, xe = 120, 60, 300
    layer(f"M{x0},{y0} L{xe},{y0}", ULTRA, ULTRA_E, 8)
    layer(f"M{x0},{y0 + 11} L{xe},{y0 + 11}", "#5A5D63", ULTRA_E, 8)
    xs = xe - 0.5 * 60
    thread_through(xs, y0 - 14, y0 + 25)
    text(x0 - 10, y0 + 4, "A", size=13, weight=700, anchor="end")
    text(x0 - 10, y0 + 16, "B", size=13, weight=700, anchor="end")
    leader(xs, y0 + 25, xs - 70, y0 + 60, "", anchor="end", rows=["row 1, 1/2 in: A and B", "face to face"])
    lines(30, 230, ["2. Roll both allowances together toward A, B's", "folding round A's, so both raw edges are inside.",
                    "Or trim A's to 1/4 and wrap B's round it.", "",
                    "3. Lay A over the roll and sew row 2 from A's side,", "about 1/4 in from the seam, through A, B's",
                    "allowance and B: three layers.", "", "Each step names its A."], fill=INK)
    panel(380, 40, "b", "The finished seam: A's outside face up")
    at = felled(520, 200, s=2.6, t=9, a_len=40, b_len=40)
    text(at("A")[0], at("A")[1] - 26, "A", size=15, weight=700, anchor="middle")
    text(at("B")[0], at("B")[1] + 34, "B", size=15, weight=700, anchor="middle")
    leader(*at("Afold"), at("Afold")[0] + 30, 96, "", rows=["A's fold"])
    leader(*at("curl"), 420, 340, "", anchor="end", rows=["A's raw edge,", "hooked in"])
    leader(*at("Barm"), at("Barm")[0] + 40, 96, "", anchor="end", rows=["B's allowance"])
    leader(*at("Bfold"), 400, 120, "", anchor="end", rows=["B's fold"])
    leader(*at("row2"), at("row2")[0] - 20, 360, "", rows=["row 2: A, B's allowance", "and B, three layers"])
    leader(*at("row1"), at("row1")[0] + 20, 330, "", rows=["row 1: the plain seam"])
    add("</svg>")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "seam.svg").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")


# ============================== progress: the body after each step =================================================
# Under each step's drawing on the Sew tab: every body piece after the step is done, low detail. Up to step 23 the body
# lies flat, so it is drawn opened out and seen from outside, along one line from the front's top to the back's top:
# top band, front, the Cordura's wrap-up and base, then the backs, with the sides off the front's edges. Pieces not yet
# joined sit apart; the step's own work is yellow. From step 24 the back corner seams make a tube, then a bucket,
# drawn as a simple box.
PS = 7.0                                       # px per inch, flat
HL = "#F2B705"                                 # this step's work
DOOR_F = "#3A3D42"
CHILI = "#93402A"


def p_start(n, h):
    out.clear()
    add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {h}" width="900" height="{h}" role="img" '
        f'aria-label="{esc(f"The body after step {n}")}">')
    add(f'<rect width="900" height="{h}" fill="{PAPER}"/>')
    text(20, 24, f"After step {n}", size=14, weight=700)


def p_finish(n):
    add("</svg>")
    (OUT_DIR / f"progress-{n:02d}.svg").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")


def progress_flat(n):
    p_start(n, 300 if n >= 21 else 365)
    text(120, 24, "the body opened flat, seen from outside; pieces apart are not joined yet; yellow: this step",
         size=12, fill=MUTED)
    OX, OY = 44, 52 + (13.5 if n >= 21 else 16.5) * PS   # net origin: the front's top edge, on the center line
    P = lambda X, Y: (OX + X * PS, OY + Y * PS)

    def rect(x0, x1, y0, y1, fill, label=None, lsize=10.5, lfill=THREAD, dash=False, edge=ULTRA_E):
        (a, b), (c, d) = P(x0, y0), P(x1, y1)
        ds = ' stroke-dasharray="4 3"' if dash else ""
        add(f'<rect x="{min(a, c):.1f}" y="{min(b, d):.1f}" width="{abs(c - a):.1f}" height="{abs(d - b):.1f}" '
            f'fill="{fill}" stroke="{edge}" stroke-width="1"{ds}/>')
        if label:
            text((a + c) / 2, (b + d) / 2 + 4, label, size=lsize, anchor="middle", fill=lfill)

    def seam(pts, step, w=2.2):
        col, ww = (HL, 4.0) if step == n else (INK, w)
        add(f'<path d="{path([P(*q) for q in pts], close=False)}" fill="none" stroke="{col}" stroke-width="{ww}" '
            f'stroke-linecap="round"/>')

    def dashed(pts, col=THREAD, w=1.0, dash="5 3 1.5 3"):
        add(f'<path d="{path([P(*q) for q in pts], close=False)}" fill="none" stroke="{col}" stroke-width="{w}" '
            f'stroke-dasharray="{dash}"/>')

    g_cord = 0 if n >= 12 else 3.0
    g_side = 0 if n >= 13 else 3.0
    g_band = 0 if n >= 15 else 3.0
    bdx = 0 if n >= 21 else 4.0                # the backs, before the bottom seam
    edy = 0 if n >= 21 else 14.0               # the exterior beside the interior, before the bottom seam
    g_up = 0 if n >= 16 else 1.5
    g_lu = 0 if n >= 17 else 1.5
    U = [(32 - h, u) for u, h in u_pts(ZX, ZT)]                     # the door's U, in net coordinates

    # top band, with the front roll-top sleeve
    bx = -g_band
    rect(bx, bx + 10, -13.5, 13.5, ULTRA, "top band")
    for yy in (-5.5, 5.5):
        dashed([(bx, yy), (bx + 10, yy)])
    if n >= 14:
        rect(bx - 1.2, bx, -9.5, 9.5, "#2E3136")
        seam([(bx, -9.5), (bx, 9.5)], 14)
    # front, its U: zip, door, hinge
    rect(10, 30, -5.5, 5.5, ULTRA)
    fx, fy = P(11.3, 0)
    add(f'<text x="{fx:.1f}" y="{fy:.1f}" font-family="{FONT}" font-size="10.5" fill="{THREAD}" text-anchor="middle" '
        f'transform="rotate(-90 {fx:.1f} {fy:.1f})" dy="4">front</text>')
    door = [P(*q) for q in U]
    add(f'<path d="{path(door)}" fill="{DOOR_F if n >= 8 else PAPER}" stroke="{ULTRA_E}" stroke-width="1"/>')
    if n >= 8:
        text(*P(18, 0.4), "door", size=10, anchor="middle", fill=THREAD)
    col = HL if n in (7, 8, 10, 11) else HW
    add(f'<path d="{path(door, close=False)}" fill="none" stroke="{col}" stroke-width="{4 if col == HL else 2.2}"/>')
    if n >= 9:
        seam([(32 - ZT, -ZX), (32 - ZT, ZX)], 9)
    # the Cordura: wrap-up and base
    cx_ = 30 + g_cord
    rect(cx_, cx_ + 10, -5.5, 5.5, CORDURA)
    dashed([(cx_ + 2, -5.5), (cx_ + 2, 5.5)], col="#F3E7DD")
    text(*P(cx_ + 6, 0.5), "base", size=10.5, anchor="middle", fill="#F3E7DD")
    if n >= 12:
        seam([(30, -5.5), (30, 5.5)], 12)
        lp = [P(30, -0.8), P(31.4, -0.8), P(31.4, 0.8), P(30, 0.8)]
        add(f'<path d="{path(lp, close=False)}" fill="none" stroke="{WEB}" stroke-width="3"/>')
    # sides
    for sg in (-1, 1):
        y0, y1 = sorted((sg * (5.5 + g_side), sg * (13.5 + g_side)))
        rect(10, 32, y0, y1, ULTRA, "side")
        if n >= 13:
            seam([(10, sg * 5.5), (32, sg * 5.5)], 13)
        if n >= 15:
            seam([(10, sg * 5.5), (10, sg * 13.5)], 15)
    if n >= 15:
        seam([(10, -5.5), (10, 5.5)], 15)
    # the backs: interior, with its stay sleeves (inside: hidden), and the exterior over it
    ix = 40 + bdx
    rect(ix, ix + 32, -5.5, 5.5, "#5A5D63", None if n >= 21 else "interior back")
    if n >= 20:
        for yy in (-3.0, 3.0):
            col = HL if n == 20 else THREAD
            dashed([(ix + 0.4, yy), (ix + 22.5, yy)], col=col, w=2 if n == 20 else 1, dash="4 3")
    ex = ix
    rect(ex - g_lu, ex + 5.5 - g_lu, -5.5 + edy, 5.5 + edy, CORDURA)
    rect(ex + 5.5, ex + 20, -5.5 + edy, 5.5 + edy, ULTRA, "exterior back" if n < 21 else "backs")
    rect(ex + 20 + g_up, ex + 23 + g_up, -5.5 + edy, 5.5 + edy, ULTRA)
    if n >= 16:
        seam([(ex + 20, -5.5 + edy), (ex + 20, 5.5 + edy)], 16)
        for sg in (-1, 1):
            st = [P(ex + 19.5, edy + sg * 1.6), P(ex + 19.5, edy + sg * 4.4), P(ex + 6, edy + sg * 9.5), P(ex + 6, edy + sg * 7.0)]
            add(f'<path d="{path(st)}" fill="{CHILI}" stroke="{HL if n == 16 else ULTRA_E}" stroke-width="{2.5 if n == 16 else 1}"/>')
    if n >= 17:
        seam([(ex + 5.5, -5.5 + edy), (ex + 5.5, 5.5 + edy)], 17)
    if n >= 18:
        (a, b), (c, d) = P(ex + 1.0, edy - 12.5), P(ex + 5.0, edy + 12.5)
        add(f'<rect x="{a:.1f}" y="{b:.1f}" width="{c - a:.1f}" height="{d - b:.1f}" rx="8" fill="{CHILI}" '
            f'stroke="{HL if n == 18 else ULTRA_E}" stroke-width="{3 if n == 18 else 1}"/>')
    if n >= 21:
        seam([(40, -5.5), (40, 5.5)], 21)
    if n >= 22:
        dashed([(ix + 0.4, -5.1), (ix + 22.6, -5.1), (ix + 22.6, 5.1), (ix + 0.4, 5.1), (ix + 0.4, -5.1)],
               col=HL if n == 22 else THREAD, w=2 if n == 22 else 1, dash="3 3")
    if n >= 23:
        seam([(ex + 23, -5.5), (ex + 23, 5.5)], 23)
    if n >= 21:
        text(*P(ix + 27.5, 0.5), "interior", size=10.5, anchor="middle", fill=THREAD)

    # loose parts, made but not on yet
    lx, ly = 79.5, -14.0
    def loose(w, h, fill, label, shape="rect"):
        nonlocal ly
        ly += 2.0                              # its label, above it
        (a, b), (c, d) = P(lx, ly), P(lx + w, ly + h)
        text(a, b - 4, label, size=10.5, fill=MUTED)
        if shape == "u":
            q = [P(lx + (ZT - h_), ly + ZX + u) for u, h_ in u_pts(ZX, ZT)]
            add(f'<path d="{path(q)}" fill="{fill}" stroke="{ULTRA_E}"/>')
        else:
            add(f'<rect x="{a:.1f}" y="{b:.1f}" width="{c - a:.1f}" height="{d - b:.1f}" rx="2" fill="{fill}" stroke="{ULTRA_E}"/>')
        ly += h + 1.0
    if n < 8:
        loose(ZT - ZB, 2 * ZX, DOOR_F, "door", shape="u")
        loose(36.75, 1.5, CHILI, "storm flap")
    if n < 9:
        loose(7.0, 4.0, ULTRA, "door pocket")
    if n < 16:
        loose(18.0, 3.0, CHILI, "shoulder strap")
        loose(18.0, 3.0, CHILI, "shoulder strap")
    if n < 18:
        loose(25.0, 4.0, CHILI, "hipbelt")
    if 19 <= n < 27:
        loose(19.0, 1.2, "#2E3136", "back roll-top sleeve")
        if n == 19:
            (a, b) = P(lx - 0.5, ly - 2.2 - 0.5)
            add(f'<rect x="{a:.1f}" y="{b:.1f}" width="{20 * PS:.1f}" height="{2.2 * PS:.1f}" fill="none" stroke="{HL}" stroke-width="2.5"/>')
    p_finish(n)


def progress_box(n):
    p_start(n, 300)
    below = n <= 26
    text(120, 24, ("the body as a box, seen from the front and right, from below" if below else
                   "the body as a box, seen from the front and right, from above") + "; dashed: hidden or open; yellow: this step",
         size=12, fill=MUTED)
    S3 = 6.3
    BX, BY = 150, 272 if not below else 258
    dz = -0.42 if not below else 0.42          # the receding axis climbs (from above) or drops (from below)
    F = lambda u, h, d: (BX + u * S3 + d * S3 * 0.55, BY - h * S3 + d * S3 * dz)
    poly = lambda pts, fill, dash=False: add(
        f'<path d="{path([F(*q) for q in pts])}" fill="{fill}" stroke="{ULTRA_E}" stroke-width="1"'
        f'{" stroke-dasharray=\"4 3\"" if dash else ""}/>')

    def edge(a, b, col=INK, w=2.0, dash=None):
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        add(f'<path d="{path([F(*a), F(*b)], close=False)}" fill="none" stroke="{col}" stroke-width="{w}"{ds}/>')

    H = 32.0
    if below:
        poly([(0, 0, 0), (WID, 0, 0), (WID, 0, DEP), (0, 0, DEP)], CORDURA)              # the base
        text(*F(WID / 2, 0, DEP / 2), "base", size=10.5, anchor="middle", fill="#F3E7DD")
    else:
        poly([(0, H, 0), (WID, H, 0), (WID, H, DEP), (0, H, DEP)], "#24262A")             # into the open top
    poly([(0, 0, 0), (WID, 0, 0), (WID, H, 0), (0, H, 0)], ULTRA)                         # front
    poly([(0, 0, 0), (WID, 0, 0), (WID, 2, 0), (0, 2, 0)], CORDURA)
    door = [F(u + WID / 2, h, 0) for u, h in u_pts(ZX, ZT)]
    add(f'<path d="{path(door)}" fill="{DOOR_F}" stroke="{HW}" stroke-width="1.6"/>')
    edge((0, 22, 0), (WID, 22, 0), w=1.2)
    text(*F(WID / 2, 26.5, 0), "front", size=10.5, anchor="middle", fill=THREAD)
    # the right side: its back edge not yet joined to the back until step 25
    if n == 24:
        poly([(WID, 0, 0), (WID, 0, DEP - 1.6), (WID, H, DEP - 1.6), (WID, H, 0)], ULTRA)
        edge((WID, 22, 0), (WID, 22, DEP - 1.6), w=1.2)
        edge((WID, 0, DEP), (WID, H, DEP), col=MUTED, w=1.6)
        x, y = F(WID, 12, DEP - 0.8)
        leader(x, y, 330, 200, "", rows=["open: this side's back edge", "joins the back at step 25"])
    else:
        poly([(WID, 0, 0), (WID, 0, DEP), (WID, H, DEP), (WID, H, 0)], ULTRA)
        edge((WID, 22, 0), (WID, 22, DEP), w=1.2)
        text(*F(WID, 26.5, DEP / 2), "side", size=10.5, anchor="middle", fill=THREAD)
    # back corner seams: left (first, hidden) and right
    edge((0, 0, DEP), (0, H, DEP), col=HL if n == 24 else MUTED, w=3 if n == 24 else 1.2, dash="5 3")
    if n == 24:
        x, y = F(0, 16, DEP)
        leader(x, y, 330, 110, "", rows=["first back corner seam,", "behind (hidden)"])
    if n >= 25:
        edge((WID, 0, DEP), (WID, H, DEP), col=HL if n == 25 else INK, w=4 if n == 25 else 2)
    # side bottom seams
    if below:
        for u in (0, WID):
            if n < 26:
                edge((u, 0, 0), (u, 0, DEP), col=PAPER, w=3)
                edge((u, 0, 0), (u, 0, DEP), col=MUTED, w=1.4, dash="2 3")
            else:
                edge((u, 0, 0), (u, 0, DEP), col=HL, w=4)
        edge((0, 0, DEP), (WID, 0, DEP), w=2)                                              # the bottom seam (21)
    # the top: front sleeve, and from step 27 the back one, round the rim
    if not below:
        rim = [(0, H, 0), (WID, H, 0), (WID, H, DEP), (0, H, DEP), (0, H, 0)]
        add(f'<path d="{path([F(*q) for q in rim], close=False)}" fill="none" stroke="#2E3136" stroke-width="5"/>')
        if n in (27, 28):
            back = [(WID, H, DEP / 2), (WID, H, DEP), (0, H, DEP), (0, H, DEP / 2)] if n == 27 else rim
            add(f'<path d="{path([F(*q) for q in back], close=False)}" fill="none" stroke="{HL}" stroke-width="4"/>')
        if n >= 28:
            for u in (0, WID):
                x, y = F(u, H, DEP / 2)
                add(f'<rect x="{x - 4:.1f}" y="{y - 4:.1f}" width="8" height="8" fill="{HW}" stroke="{INK}"/>')
    notes = {24: ["One side's back edge is joined to the back; the other side still hangs from the front's corner."],
             25: ["A tube: both back corner seams sewn. The sides' bottom edges are still open (dashed)."],
             26: ["A bucket: the side bottom seams close it, sewn inside out."],
             27: ["The back roll-top sleeve on: across the back and on to each side's center."],
             28: ["Rigilene in both sleeves; the buckles' webbing caught in their ends, at the sides' centers."],
             29: ["Hardware threaded: snowshoe straps, shoulder strap webbing, load lifters, sternum strap,",
                  "pole holders and the axe cord."]}[n]
    lines(330, 70, notes, size=12.5, fill=INK)
    p_finish(n)


for fn in (seam_def, step1, step2, step3, step4, step5, step6, step7, step8, step9, step10, step11, step12, step13, step14, step15, step16, step17, step18, step20, step21, step23, step24, step25, step26, step27, step28):
    fn()
for k in range(7, 30):
    (progress_flat if k <= 23 else progress_box)(k)
