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
FOAM, FOAM_E = "#BFC3C9", "#80848A"            # closed-cell foam
WEB, WEB_E = "#262626", "#5A5A5A"              # 16 mm webbing, black
GRID_E = "#24120D"                             # UltraGrid's grid lines
THREAD = "#C9CDD3"                             # stitching, drawn over the fabric
HW = "#9A9EA4"                                 # metal
MAGNET = "#6A6E74"

# from pattern.py
SA = 0.5
SSD_L = 2.75                    # snowshoe daisy chains: this long, just behind the front corner
WID, DEP = 11.0, 8.0
BELT_TIP, WING_HF = 12.5, 3.0   # hipbelt tips this far each side of center, tapering to this
BELT_PIV, BELT_GAP = 3.625, 0.5
BELT_LH = 2.375                 # bottom edge stitch line across the middle (step 18): the opening sits inside it
FOAM_IN = 0.25
FLAP, FLAP_HEM, FLAP_TUCK = 0.875, 0.75, 0.75
MAG_D = 0.375
ZX, ZB, ZT = 4.5, 4.0, 19.25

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


def start(w, h, label):
    out.clear()
    add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
        f'aria-label="{esc(label)}">')
    # UltraGrid, Dark Chili: the same grid as the hipbelt sheet's close-up
    add('<defs><pattern id="chiliD" width="9.84" height="9.84" patternUnits="userSpaceOnUse"><rect width="9.84" '
        'height="9.84" fill="#93402A"/><path d="M0,0.79 H9.84 M0,2.16 H9.84 M0.79,0 V9.84 M2.16,0 V9.84" '
        f'stroke="{GRID_E}" stroke-width="0.64" fill="none"/></pattern></defs>')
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
    start(W, H, "Step 1: shoulder straps. a, baste the daisy chain onto the shell; b, sew the backing on, top end "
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
    stitch(path(pts, False), dash="3 4", w=1.2)
    end()
    leader(*T(strap_pt(1.2)[0]), ax + 120, top + 10, "", rows=["daisy chain,", "on past the top", "(the load lifter)"])
    leader(*pts[38], ax + 150, pts[38][1] - 4, "", rows=["basting, down", "the middle"])
    leader(*T(strap_side(0, 13.5, 13.6, -1)[0]), ax + 150, top + 330, "", rows=["UltraGrid shell"])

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
    panel(620, 40, "c", "Bar tack, backing side up")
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
    lines(620, y_web + 120, ["Section across the strap at a tack.",
                             "The tack is wider than the webbing,",
                             "so sewn from the back it still",
                             "lands on it."], fill=MUTED)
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
    leader(hx, hy - 8, hx + 30, by - 84, "", rows=["H: 1/2 in gap at each pivot"])
    wx_, wy_ = T((9.5, -0.4))
    leader(wx_, wy_, wx_ + 20, by + 96, "", anchor="end", rows=["wing pad, out to the tip"])
    leader(*T((-1.8, 1.2)), T((-1.8, 1.2))[0] - 60, by - 84, "", anchor="end", rows=["center pad"])

    # c: section at the opening: both edges turned in like a hem, basting tape between
    cx, cy = 170, 650
    panel(20, 520, "c", "Opening's edges in, held with basting tape")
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
    lines(sx - 20, sy + 70, ["Bar tacks at each end and between", "the loops spread the strap's pull",
                             "along the base."], fill=MUTED)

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


# ============================== STEP 5: storm flap hem ============================================================
def step5():
    W, H = 900, 520
    start(W, H, "Step 5: storm flap. Hem the outer edge, 1/4 in under then a 1/2 in hem, with the disc magnet inside "
                "it at the bottom center.")
    # a: the flap, flat: a U along the door's zip line, its outer edge hemmed; the magnet at the bottom center
    K = 19.0
    ox, oy = 200, 64

    def u_line(off, n=48):
        """The zip U offset outward by off: up the left side, round the bottom, up the right side."""
        r = ZX + off
        pts = [(-r, ZT)]
        pts += [(-r * math.cos(math.pi * k / n), ZB + ZX - r * math.sin(math.pi * k / n)) for k in range(n + 1)]
        pts += [(r, ZT)]
        return pts

    T = lambda p: (ox + p[0] * K, oy + (ZT - p[1]) * K)
    panel(20, 40, "a", "Hem the outer edge")
    outer = u_line(FLAP)                      # finished: 7/8 past the zip line
    inner = u_line(-FLAP_TUCK)
    group(5)
    add(f'<path d="{path([T(p) for p in outer] + [T(p) for p in inner[::-1]])}" fill="{ULTRA}" stroke="{ULTRA_E}" stroke-width="1.4"/>')
    stitch(path([T(p) for p in u_line(FLAP - 0.45)], False))
    mx, my = T((0, ZB - (FLAP - 0.25)))
    add(f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{MAG_D / 2 * K + 1.5:.1f}" fill="{MAGNET}" stroke="{THREAD}" stroke-width="1.2"/>')
    end()
    zl = u_line(0.0)
    add(f'<path d="{path([T(p) for p in zl], False)}" fill="none" stroke="{THREAD}" stroke-width="1" stroke-dasharray="10 3 2 3"/>')
    leader(mx, my, mx + 110, my + 44, "", rows=["magnet, inside the hem", "at the bottom center"])
    hx, hy = T(u_line(FLAP - 0.45)[20])
    leader(hx, hy, hx - 60, hy + 70, "", anchor="end", rows=["hem stitching,", "1/2 from the edge"])
    zx_, zy_ = T(zl[-1])
    leader(zx_, zy_ + 40, zx_ + 70, zy_ + 30, "", rows=["door's zip line, for", "reference (step 9)"])
    ix, iy = T(inner[0])
    ix2, iy2 = T(inner[-1])
    leader(ix2, iy2 + 150, ox, iy2 + 110, "", anchor="middle", rows=["inner edge: tucks", "3/4 under the door"], dy=-16)
    lines(30, H - 20, ["Finished: the flap laps 7/8 past the zip line, all the way around."], fill=MUTED)

    # b: section through the hem at the magnet, the flap's outer edge to the right
    k = 220.0
    panel(470, 40, "b", "Section at the magnet")
    t = 7
    E = 800                    # the folded outer edge
    y1 = 200                   # top layer's centerline
    gap = 22                   # between the top and bottom layers: room for the magnet
    y2 = y1 + gap              # bottom layer (the hem, folded under)
    xh = E - 0.5 * k           # the hem's inner edge
    xt = xh + 0.25 * k         # the raw edge, turned 1/4 under, inside the hem
    r = gap / 2
    d = (f"M{E - 1.9 * k:.1f},{y1:.1f} L{E - r:.1f},{y1:.1f} A{r:.1f},{r:.1f} 0 0 1 {E - r:.1f},{y2:.1f} "
         f"L{xh + 5:.1f},{y2:.1f} A5,5 0 0 1 {xh + 5:.1f},{y2 - 10 + 0.5:.1f} L{xt:.1f},{y2 - 9.5:.1f}")
    group(5)
    add(f'<path d="{d}" fill="none" stroke="{ULTRA_E}" stroke-width="{t + 2}" stroke-linejoin="round" stroke-linecap="butt"/>')
    add(f'<path d="{d}" fill="none" stroke="{ULTRA}" stroke-width="{t}" stroke-linejoin="round" stroke-linecap="butt"/>')
    mw = MAG_D * k
    add(f'<rect x="{E - r - 4 - mw:.1f}" y="{y1 + t / 2 + 1:.1f}" width="{mw:.1f}" height="{gap - t - 2:.1f}" rx="2" '
        f'fill="{MAGNET}" stroke="{ULTRA_E}" stroke-width="1"/>')
    end()
    thread_through(xh + 9, y1 - t / 2 - 5, y2 + t / 2 + 5)
    dim_h(xh, E + 1, y2 + 44, "hem, 1/2")
    dim_h(xh, xt, y1 - 40, "1/4 turned under", below=False)
    leader(E - r - 4 - mw / 2, y1 + gap / 2, E - 40, y1 - 100, "", rows=["disc magnet, 3/8 in"])
    leader(xh + 9, y2 + t / 2 + 4, xh - 70, y2 + 80, "", anchor="end", rows=["stitch along the", "hem's inner edge"])
    leader(E - 1.6 * k, y1, E - 1.7 * k, y1 - 60, "", rows=["flap, top face up"])
    lines(500, y2 + 150, ["Not to scale through the thickness. The hem folds",
                          "to the underside, toward the zip."], fill=MUTED)
    finish(5)


for fn in (step1, step2, step4, step5):
    fn()
