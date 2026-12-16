"""Prototype sewing pattern for the winter peak pack, derived from the concept spec.
Fabric pieces only (no straps or hardware). Inches. Writes an SVG sheet."""
import sys
import textwrap

INTERACTIVE = "--interactive" in sys.argv     # the site's version: no prose, pieces and marks tagged, page sections
_args = [a for a in sys.argv[1:] if a != "--interactive"]
OUT = _args[0] if _args else "pattern.svg"
W, H = 1800, 5220
FONT = "Inter, 'DejaVu Sans', Helvetica, Arial, sans-serif"
PAPER, INK, MUTED = "#FAF8F5", "#1F2328", "#6B6F76"
ULTRA_F, ULTRA_E = "#DCDEE1", "#3A3D42"
CORD_F, CORD_E = "#F2DCD5", "#8B3A2B"
GRID_F, GRID_E = "#D6DEE6", "#2F4558"     # UltraGrid: shoulder strap and hipbelt shells
STITCH = "#8B3A2B"
MARK = "#4A4E55"

SA = 0.5          # seam allowance
HEM = 0.375       # top edge folds 3/8 to the inside, under the roll-top sleeves
SLV_CUT, SLV_FIN = (2.5, 20.0), (1.0, 19.0)   # roll-top sleeves: cut W x L, finished H x L
FIN_H = 32.0      # finished body height, ground to top edge, unrolled
WID, DEP = 11.0, 8.0
CORD_UP = 2.0     # Cordura runs this far up the front
ZX, ZB, ZT = 4.5, 4.0, 19.25    # zip centerline: half-width, bottom, top (hinge); sized for a 36 in zip
ZR = ZX                         # the bottom of the U is one smooth half-circle
ZC = ZB + ZR                    # where the straight sides meet it
SLV_X0, SLV_X1 = 2.5, 3.5       # stay sleeves: 1 in webbing, edges this far each side of center
SLV_TOP = 22.5                  # top of the webbing, just above the ~22 in stay; the top strip folds over here
TOP_SEAM = 23.0                 # exterior back's top edge: folds 1/2 under, two rows through the interior, just over the
                                # stay sleeve tops; catches the stay flaps, lifters, grab handle and back top-strap loops
LIFT_UP, LIFT_TUCK = 1.0, 0.5   # lifter buckle tab: stands this far above the top edge; its ends tuck this far under the fold
LOOP_UP = 0.75                  # back top-strap loops stand this far above it; the grab handle arcs between its two ends
HANDLE_X = 1.875                # grab handle tails, centered this far each side of center
LIFT_X, LIFT_W = 3.0, 0.625     # load lifter buckle tabs, 16 mm webbing, at the stay tops
HANDLE_W = 0.625                # grab handle, 16 mm webbing
LOOP_X = 4.0                    # back top-strap loops, 16 mm, just outboard of the stay tops
LUMB_H = 5.5                    # exterior back: main / lumbar seam; the lumbar below it is Cordura, and the hipbelt sews onto it
FOAM_CLR = 0.375                # the permanent back foam stops this far inside every edge seam
BELT_H0, BELT_H1 = 1.0, 5.0     # hipbelt, one piece: bottom and top across the back (4 in tall)
BELT_TIP, WING_HF = 12.5, 3.0   # tips this far each side of center (25 in end to end, 7 past each edge), tapering to this
BELT_PIV = 3.625                # pivot stitch lines, just outside the stay sleeves, in the gaps between the foam pieces
BELT_GAP = 0.5                  # foam gap at each pivot, centered on the stitch line
BELT_LH = 2.375                 # edge stitch lines run between the sleeves, stopping just short of them
FOAM_IN = 0.25                  # foam sits this far inside the belt's stitch line
FLAP = 0.875                    # storm flap laps this far past the door's zip line, all the way around
ZFOLD = 0.375                   # zip edges are cut on the zip line and fold this far under onto the tape
FLAP_HEM = 0.75                 # storm flap's outer edge: 1/4 under, then a 1/2 in hem that holds the magnet
FLAP_TUCK = 0.75                # its inner edge tucks this far under the door, past the door's zip line
MAG_D = 0.375                   # disc magnets, 10 mm
PKT_HW, PKT_H = 3.25, 4.0       # door pocket: hangs from the hinge seam, this far each side of center, this tall
BAND_H = 22.0                   # band seam: the top band above, the front and side panels below
FLOOP_X = 4.5                   # front top-strap loops: out of the band seam, directly above the zip ends
AXS_X = 0.5                     # axe shaft loops: two, out of the band seam, centered this far each side of center
SEAM_LOOP_UP = 0.75             # loops out of the band seam stand this far above it; their ends lie in its allowance
AXL_X = 0.8125                  # axe loop legs, centered this far each side of center (ends 1 in apart)
SS_H = (9.0, 21.0)              # snowshoe straps, fixed ends in the back corner seams
SS_SPLIT = 0.75                 # each tab's two ends: this far above and below its base's center, in the seam
SSD_L, SSD_DROP = 2.75, 0.0     # their daisy chains: this long, just behind the front corner, level with the strap
DSY_W = 0.625                   # daisy chain base: 16 mm webbing across the side panel, corner seam to corner seam
BELLY_H = SS_H[0]               # belly band: the lower base carried on across the inside of the front, at this height
FLARE = 0.375                   # the door's zip line flares out this much toward the bottom, so around the
                                # curve the door stands proud and the zip stands on edge, bending the easy way

out = []
_quiet = False


def add(s):
    if not _quiet:
        out.append(s)


def prose(on):
    """Between prose(True) and prose(False), the interactive version draws nothing: it is a pattern, not prose.
    The printed sheet keeps everything."""
    global _quiet
    _quiet = INTERACTIVE and on


def gopen(p=None, m=None, section=None):
    """Interactive only: open a group. p: the cut-list rows a piece stands for; m: the placement marks an element
    shows (both space-separated); section: a part of the page, cut out by the site with SECTIONS' box."""
    if INTERACTIVE:
        a = "".join(f' data-{k}="{v}"' for k, v in (("p", p), ("m", m), ("section", section)) if v)
        add(f"<g{a}>")


def gclose():
    if INTERACTIVE:
        add("</g>")


SECTIONS = {}                     # interactive: section name -> [x, y, w, h] in sheet coordinates


def text(x, y, s, size=14, fill=INK, anchor="start", weight=400, italic=False, rot=None):
    st = ' font-style="italic"' if italic else ""
    tr = f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot is not None else ""
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
        f'fill="{fill}" text-anchor="{anchor}"{st}{tr}>{s}</text>')


def frac(v):
    """Inches to the nearest 1/8, written the way a sewist reads a ruler."""
    n = round(v * 8)
    whole, rem = divmod(n, 8)
    if rem == 0:
        return f"{whole}"
    from math import gcd
    g = gcd(rem, 8)
    f = f"{rem // g}/{8 // g}"
    return f"{whole} {f}" if whole else f


class Piece:
    """Draws in piece coordinates: x right, y up, origin at the cut bottom-left."""

    def __init__(self, ox, oy, w, h, s):
        self.ox, self.oy, self.w, self.h, self.s = ox, oy, w, h, s

    def m(self, x, y):
        return self.ox + x * self.s, self.oy + (self.h - y) * self.s

    def P(self, x, y):
        X, Y = self.m(x, y)
        return f"{X:.1f},{Y:.1f}"

    def u_open(self, cx, hw, yb, r, yt):
        s, P = self.s, self.P
        x0, x1 = cx - hw, cx + hw
        return (f"M{P(x0, yt)} L{P(x0, yb + r)} A{r * s:.1f},{r * s:.1f} 0 0 0 {P(x0 + r, yb)} "
                f"L{P(x1 - r, yb)} A{r * s:.1f},{r * s:.1f} 0 0 0 {P(x1, yb + r)} L{P(x1, yt)}")

    def u_rev(self, cx, hw, yb, r, yt):
        s, P = self.s, self.P
        x0, x1 = cx - hw, cx + hw
        return (f"L{P(x1, yt)} L{P(x1, yb + r)} A{r * s:.1f},{r * s:.1f} 0 0 1 {P(x1 - r, yb)} "
                f"L{P(x0 + r, yb)} A{r * s:.1f},{r * s:.1f} 0 0 1 {P(x0, yb + r)} L{P(x0, yt)}")

    def rect_path(self, x0, y0, x1, y1):
        return f"M{self.P(x0, y0)} L{self.P(x1, y0)} L{self.P(x1, y1)} L{self.P(x0, y1)} Z"

    def line(self, x0, y0, x1, y1, color=STITCH, w=1.4, dash="6 4"):
        (X0, Y0), (X1, Y1) = self.m(x0, y0), self.m(x1, y1)
        d = f' stroke-dasharray="{dash}"' if dash else ""
        add(f'<line x1="{X0:.1f}" y1="{Y0:.1f}" x2="{X1:.1f}" y2="{Y1:.1f}" stroke="{color}" stroke-width="{w}"{d}/>')

    def notch(self, x, y, side):
        X, Y = self.m(x, y)
        dx = 7 if side == "L" else -7
        add(f'<path d="M{X:.1f},{Y - 4:.1f} L{X + dx:.1f},{Y:.1f} L{X:.1f},{Y + 4:.1f} Z" fill="{MARK}"/>')

    def grain(self, x, y0, y1):
        (X, Y0), (_, Y1) = self.m(x, y0), self.m(x, y1)
        add(f'<line x1="{X:.1f}" y1="{Y0:.1f}" x2="{X:.1f}" y2="{Y1:.1f}" stroke="{MARK}" stroke-width="1.2"/>')
        for Ya, d in ((Y1, 1), (Y0, -1)):
            add(f'<path d="M{X:.1f},{Ya:.1f} L{X - 4:.1f},{Ya + 9 * d:.1f} L{X + 4:.1f},{Ya + 9 * d:.1f} Z" fill="{MARK}"/>')

    def dims(self, label_w=None, label_h=None, which="wh"):
        X0, Y0 = self.m(0, self.h)
        X1, Y1 = self.m(self.w, 0)
        if "w" not in which:
            return self._dim_h(X0, Y0, Y1, label_h)
        yy = Y0 - 12
        add(f'<line x1="{X0:.1f}" y1="{yy:.1f}" x2="{X1:.1f}" y2="{yy:.1f}" stroke="{INK}" stroke-width="1"/>')
        for X in (X0, X1):
            add(f'<line x1="{X:.1f}" y1="{yy - 5:.1f}" x2="{X:.1f}" y2="{yy + 5:.1f}" stroke="{INK}" stroke-width="1"/>')
        text((X0 + X1) / 2, yy - 6, label_w or frac(self.w), size=12, anchor="middle")
        if "h" in which:
            self._dim_h(X0, Y0, Y1, label_h)

    def _dim_h(self, X0, Y0, Y1, label_h):
        xx = X0 - 12
        add(f'<line x1="{xx:.1f}" y1="{Y0:.1f}" x2="{xx:.1f}" y2="{Y1:.1f}" stroke="{INK}" stroke-width="1"/>')
        for Y in (Y0, Y1):
            add(f'<line x1="{xx - 5:.1f}" y1="{Y:.1f}" x2="{xx + 5:.1f}" y2="{Y:.1f}" stroke="{INK}" stroke-width="1"/>')
        text(xx - 6, (Y0 + Y1) / 2, label_h or frac(self.h), size=12, anchor="middle", rot=-90)


CUTS = []                         # every cut outline drawn, in order, for the cut layout


def cut_outline(p, d, fill, edge):
    CUTS.append((p.ox, p.oy, p.s, p.h, d))
    add(f'<path d="{d}" fill="{fill}" stroke="{edge}" stroke-width="1.8" fill-rule="evenodd"/>')


def hem(p, fin_top):
    """Top edge: fold 3/8 to the inside at the finished top; the sleeve's bottom stitch line 7/8 below it."""
    p.line(0, fin_top, p.w, fin_top, color=MARK, w=1.2, dash="10 3 2 3")
    p.line(SA, fin_top - (SLV_FIN[0] - 0.125), p.w - SA, fin_top - (SLV_FIN[0] - 0.125))



def flare_at(h):
    """Share of the door's flare at height h: none at the hinge, all of it from the start of the curve down."""
    return min(max((ZT - h) / (ZT - ZC), 0.0), 1.0)


def u_pts(a, b, top, flare=0.0, n=60, steps=30):
    """A U around the zip: sides at half-width a from `top` down to ZC, widening by `flare` toward ZC, then one
    half-circle (a == b) reaching b + flare below ZC. Pack coordinates (x from center, height), left top to right top."""
    left = [(-(a + flare * flare_at(h)), h) for h in (top + (ZC - top) * k / steps for k in range(steps + 1))]
    A, B = a + flare, b + flare
    arc = [(A * math.cos(t), ZC + B * math.sin(t)) for t in (math.pi + math.pi * k / n for k in range(1, n))]
    return left + arc + [(-x_, h) for x_, h in reversed(left)]


def pts_path(p, cx, h2y, pts, close=False):
    return "M" + " L".join(p.P(cx + x_, h2y(h)) for x_, h in pts) + (" Z" if close else "")


def label(p, lines, y_in, size=13):
    X, Y = p.m(p.w / 2, y_in)
    for i, (s, kw) in enumerate(lines):
        text(X, Y + i * (size + 4), s, **{"size": size, "anchor": "middle", **kw})


# ---- shoulder strap geometry: the S-curve centerline from the spec's back view ---------------
import math
_SP = [(76.5, 440), (68.9, 483.3), (129.8, 514.8), (127.6, 585.2), (125.6, 651.2), (99, 737), (116.6, 834)]   # starts at the fold
_SP = [(x_ / 22, (880 - y_) / 22) for x_, y_ in _SP]      # x from the pack's center line, y = pack height


def _cub(a, b, c, d, t):
    u = 1 - t
    return (u ** 3 * a[0] + 3 * u * u * t * b[0] + 3 * u * t * t * c[0] + t ** 3 * d[0],
            u ** 3 * a[1] + 3 * u * u * t * b[1] + 3 * u * t * t * c[1] + t ** 3 * d[1])


STRAP_CL = []
for _seg in ((0, 1, 2, 3), (3, 4, 5, 6)):
    _a, _b, _c, _d = [_SP[i] for i in _seg]
    for _i in range(41):
        _q = _cub(_a, _b, _c, _d, _i / 40)
        if not STRAP_CL or math.dist(_q, STRAP_CL[-1]) > 1e-9:
            STRAP_CL.append(_q)
STRAP_LEN = 0.0
for _i in range(len(STRAP_CL) - 1):     # same running sum as _along uses (sum() compensates in 3.12+)
    STRAP_LEN += math.dist(STRAP_CL[_i], STRAP_CL[_i + 1])
STRAP_HW0, STRAP_HW1 = 1.5, 1.0    # 3 in wide at the top, tapering to 2 in at the rounded bottom (Long Haul)
S_CAP = STRAP_LEN - STRAP_HW1      # center of the bottom rounding, so its tip lands at the strap's end
INNER_GAP = 4.0                    # between the two straps' inner top corners
TAIL = 0.5                         # past the fold, the strap's end runs into the strap seam's allowance


def strap_hw(s):
    return STRAP_HW0 + (STRAP_HW1 - STRAP_HW0) * min(max(s, 0.0), S_CAP) / S_CAP


_CUM = [0.0]
for _i in range(len(STRAP_CL) - 1):
    _CUM.append(_CUM[-1] + math.dist(STRAP_CL[_i], STRAP_CL[_i + 1]))


def strap_pt(sv):
    """Centerline point and unit tangent at arc length sv."""
    for i in range(len(_CUM) - 1):
        if _CUM[i] <= sv <= _CUM[i + 1] or i == len(_CUM) - 2:
            a, b = STRAP_CL[i], STRAP_CL[i + 1]
            t = (sv - _CUM[i]) / (_CUM[i + 1] - _CUM[i])
            n = math.dist(a, b)
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), ((b[0] - a[0]) / n, (b[1] - a[1]) / n)


def strap_shape(off, s0=0.0, s1=None, ext0=0.0, cap=True, mirror=False, dx=0.0):
    """Closed strap outline in pack coordinates, `off` outside the finished edge (negative = inside).
    cap=True ends in the rounded bottom centered at s1 (default S_CAP); cap=False ends square at s1."""
    s1 = S_CAP if s1 is None else s1
    c = [(strap_pt(s0)[0], s0)] + [(q, sv) for q, sv in zip(STRAP_CL, _CUM) if s0 < sv < s1] + [(strap_pt(s1)[0], s1)]
    c = [e for i, e in enumerate(c) if i == 0 or math.dist(e[0], c[i - 1][0]) > 1e-6]
    if ext0:
        (q0, _), (q1, _) = c[0], c[1]
        n0 = math.dist(q0, q1)
        c.insert(0, ((q0[0] - (q1[0] - q0[0]) / n0 * ext0, q0[1] - (q1[1] - q0[1]) / n0 * ext0), s0 - ext0))
    L, R = [], []
    for i, (q, sv) in enumerate(c):
        a, b = c[max(i - 1, 0)][0], c[min(i + 1, len(c) - 1)][0]
        tx, ty = b[0] - a[0], b[1] - a[1]
        n = math.hypot(tx, ty) or 1
        nx, ny = -ty / n, tx / n
        d = strap_hw(sv) + off
        L.append((q[0] + nx * d, q[1] + ny * d))
        R.append((q[0] - nx * d, q[1] - ny * d))
    arc = []
    if cap:
        (ax, ay), (bx, by) = c[-2][0], c[-1][0]
        n = math.hypot(bx - ax, by - ay)
        tx, ty = (bx - ax) / n, (by - ay) / n
        nx, ny = -ty, tx
        r = strap_hw(s1) + off
        for k in range(1, 30):
            th = math.pi * k / 30
            arc.append((bx + r * (math.cos(th) * nx + math.sin(th) * tx), by + r * (math.cos(th) * ny + math.sin(th) * ty)))
    poly = [(x_ + dx, y_) for x_, y_ in L + arc + R[::-1]]
    return [(-x_, y_) for x_, y_ in poly] if mirror else poly


def strap_ends(sv, dx=0.0):
    """The two edge points across the strap at sv: (inner/lower, outer/upper), pack coordinates."""
    (qx, qy), (tx, ty) = strap_pt(sv)
    nx, ny = -ty, tx
    d = strap_hw(sv)
    return (qx - nx * d + dx, qy - ny * d), (qx + nx * d + dx, qy + ny * d)


# shift the strap out so the inner top corners sit INNER_GAP apart on the back
STRAP_DX = INNER_GAP / 2 - strap_ends(0.0)[0][0]
_q, _t = strap_pt(S_CAP)
STRAP_TIP = (_q[0] + _t[0] * STRAP_HW1, _q[1] + _t[1] * STRAP_HW1)
STRAP_CHORD = math.dist(strap_pt(0.0)[0], STRAP_TIP)


def tail_patch(mirror=False, dx=0.0):
    """Where the folded-under tail sews to the back, in the laid-down view: A-B along the fold, C-D its end."""
    (A, B), (tx, ty) = strap_ends(0.0, dx), strap_pt(0.0)[1]
    C, D = (A[0] + tx * TAIL, A[1] + ty * TAIL), (B[0] + tx * TAIL, B[1] + ty * TAIL)
    poly = [A, B, D, C]
    return [(-x_, y_) for x_, y_ in poly] if mirror else poly


# ============================== HEADER ======================================
add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">')
prose(True)
add('<title>Winter peak pack: reference pattern</title>')
prose(False)
add(f'<rect width="{W}" height="{H}" fill="{PAPER}"/>')
prose(True)
text(60, 64, "Winter Peak Pack: reference pattern", size=30, weight=700)
text(60, 96, "Fabric pieces only; webbing, cord and hardware left off. Inches. Solid lines are cut lines; dashed lines are "
     "seam, zip and hem stitch lines; dash-dot lines are folds and placement marks.", size=15, fill=MUTED)
text(60, 118, "1/2 in seam allowance is included on every edge except the zip edges, which are cut on the zip line and "
     "fold 3/8 under, and the top edge, which folds 3/8 inside under the roll-top sleeves. [Pack heights] are from the ground.",
     size=15, fill=MUTED)
text(W - 60, 64, "Rev BC", size=16, weight=600, fill=MUTED, anchor="end")
add(f'<line x1="60" y1="140" x2="{W - 60}" y2="140" stroke="#D9D4CC" stroke-width="1.5"/>')
text(60, 176, "PIECES", size=16, weight=700)
text(150, 176, "drawn to the same scale. Shapes and proportions for reference; how it's built is the builder's call.", size=13, fill=MUTED)
prose(False)
gopen(section="pieces")

S = 13            # px per inch for the pieces row
PGAP = 42         # between pieces in the row
TOP = 236         # top edge of the tallest piece
PH = FIN_H + SA + HEM
ROW1_Y = TOP + PH * S
x = 110

# ---- back panel -------------------------------------------------------------
gopen(p="inner_back")
p = Piece(x, TOP, WID + 2 * SA, PH, S)
cut_outline(p, p.rect_path(0, 0, p.w, p.h), ULTRA_F, ULTRA_E)
p.line(SA, SA, SA, SA + FIN_H)
p.line(p.w - SA, SA, p.w - SA, SA + FIN_H)
p.line(SA, SA, p.w - SA, SA)
hem(p, SA + FIN_H)
cx = p.w / 2
gopen(m="sleeves")
for s_ in (-1, 1):                                              # webbing stay sleeves, inside; the bottom turn runs
    for xe in (SLV_X0, SLV_X1):                                 # into the bottom seam allowance, which catches it
        p.line(cx + s_ * xe, 0, cx + s_ * xe, SA + SLV_TOP, color=MARK, w=1.0, dash="10 3 2 3")
gclose()
p.notch(0, SA + FIN_H / 2, "L")
p.notch(p.w, SA + FIN_H / 2, "R")
p.grain(cx, 3, 9)
label(p, [("INNER BACK", {"weight": 700}), ("cut 1, Ultra 200X", {"fill": MUTED})], 13.5)
(_FA, _FB, _FD, _FC) = tail_patch(dx=STRAP_DX)                 # the fold, A-B, extended to the edges
_FS = (_FB[1] - _FA[1]) / (_FB[0] - _FA[0])
FOLD_EDGE_H = _FA[1] + _FS * (WID / 2 - _FA[0])
PEAK_H = _FA[1] - _FS * _FA[0]                                 # the strap seam: A-B carried on to a peak at center
FOLD_PTS = [(-WID / 2, FOLD_EDGE_H), (0.0, PEAK_H), (WID / 2, FOLD_EDGE_H)]
gopen(m="topedge")
p.line(SA, SA + TOP_SEAM, p.w - SA, SA + TOP_SEAM, color=MARK, w=1.0, dash="10 3 2 3")   # exterior's top seam
X, Y = p.m(p.w / 2, SA + TOP_SEAM + 0.45)
text(X, Y, "exterior's top seam", size=9, anchor="middle", fill=MARK)
gclose()
gopen(m="sleeves")
X, Y = p.m(cx + 3, 6.2)
text(X + 4, Y, "stay sleeve", size=10, fill=MARK, rot=-90)
gclose()
X, Y = p.m(cx - 3, 3.0)
text(X - 4, Y + 0, "", size=10)
p.dims()
gclose()
back_x = x
x += p.w * S + PGAP

# ---- body: a top band wrapping the sides and front above the band seam [22]; below it, a front panel standing on the
# Cordura and two side panels running down to the bottom, seamed to the front at the front corners. Drawn where they
# sit, pulled a little apart.
WW = DEP + WID + DEP
GX, GY = 0.4, 0.6                          # gaps between the pieces as drawn
SDH = BAND_H + 2 * SA                      # side panels: the bottom seam to the band seam
FRH = BAND_H - CORD_UP + 2 * SA            # front panel: the Cordura seam to the band seam
TBH = FIN_H - BAND_H + SA + HEM            # top band: the band seam to the folded top edge
LOW_W = 2 * (DEP + 2 * SA) + (WID + 2 * SA) + 2 * GX
_lo_oy = TOP + (PH - SDH) * S              # sides and front share their top; the sides' bottoms line up with the row
_pm = f'fill="#262626" fill-opacity="0.18" stroke="#262626" stroke-width="1.1"'
_bk = f'fill="none" stroke="#262626" stroke-width="1.1" stroke-dasharray="4 3"'


def _mark(p, h2y, x0, h0, x1, h1):
    add(f'<path d="{p.rect_path(x0, h2y(h0), x1, h2y(h1))}" {_pm}/>')


def _back(p, h2y, x0, h0, x1, h1):                             # a loop's ends, out of sight in a seam allowance
    add(f'<path d="{p.rect_path(x0, h2y(h0), x1, h2y(h1))}" {_bk}/>')


def _base(p, h2y, x0, h0, x1, h1):                             # a daisy chain's webbing base
    add(f'<path d="{p.rect_path(x0, h2y(h0), x1, h2y(h1))}" fill="#262626" fill-opacity="0.07" stroke="#262626" '
        f'stroke-width="1" stroke-dasharray="10 3 2 3"/>')


def _lab(p, h2y, x_, h_, nm, anchor="middle"):
    X, Y = p.m(x_, h2y(h_))
    text(X, Y + 3.5, nm, size=9, weight=700, anchor=anchor, fill=INK)


def _vnotch(p, x_, y_, up=True):                               # a notch in a top or bottom edge
    X, Y = p.m(x_, y_)
    d = -7 if up else 7
    add(f'<path d="M{X - 4:.1f},{Y:.1f} L{X:.1f},{Y + d:.1f} L{X + 4:.1f},{Y:.1f} Z" fill="{MARK}"/>')


def _dim_below(p, label_):
    X0, Y1 = p.m(0, 0)
    X1, _ = p.m(p.w, 0)
    yy = Y1 + 12
    add(f'<line x1="{X0:.1f}" y1="{yy:.1f}" x2="{X1:.1f}" y2="{yy:.1f}" stroke="{INK}" stroke-width="1"/>')
    for X in (X0, X1):
        add(f'<line x1="{X:.1f}" y1="{yy - 5:.1f}" x2="{X:.1f}" y2="{yy + 5:.1f}" stroke="{INK}" stroke-width="1"/>')
    text((X0 + X1) / 2, yy + 15, label_, size=12, anchor="middle")


def _side(px, front_right, title):
    """A side panel: back corner seam on one edge, front corner seam on the other."""
    gopen(p="side")
    p = Piece(px, _lo_oy, DEP + 2 * SA, SDH, S)
    h2y = lambda h: h + SA
    cut_outline(p, p.rect_path(0, 0, p.w, p.h), ULTRA_F, ULTRA_E)
    for xe in (SA, p.w - SA):                                   # back and front corner seams
        p.line(xe, SA, xe, h2y(BAND_H))
    p.line(SA, SA, p.w - SA, SA)                                # bottom seam, to the Cordura
    gopen(m="bandseam")
    p.line(SA, h2y(BAND_H), p.w - SA, h2y(BAND_H))              # band seam
    gclose()
    xf, xb = (p.w, 0.0) if front_right else (0.0, p.w)          # front and back cut edges
    p.notch(xf, h2y(CORD_UP), "R" if front_right else "L")      # the Cordura seam meets the front corner here
    p.notch(xb, h2y(FIN_H / 2), "L" if front_right else "R")    # matches the back panel's notch
    p.grain(p.w / 2, h2y(3.5), h2y(8.5))
    label(p, [(title[0], {"weight": 700}), (title[1], {"fill": MUTED})], h2y(16.6), size=12)
    sb = SA if front_right else p.w - SA                        # S: snowshoe straps' fixed ends, in the back corner seam
    for h_ in SS_H:                                             # the tab's two ends, one each side of its base's end
        gopen(m="S")
        for e in (h_ - SS_SPLIT, h_ + SS_SPLIT):
            _mark(p, h2y, sb - 0.05, e - 0.3125, sb + 0.35, e + 0.3125) if front_right else \
                _mark(p, h2y, sb - 0.35, e - 0.3125, sb + 0.05, e + 0.3125)
        _lab(p, h2y, sb + (0.75 if front_right else -0.75), h_ + SS_SPLIT - 0.2, "S")
        gclose()
    cf = p.w - SA if front_right else SA                        # T: the straps' daisy chains, just behind the front corner,
    for h_ in SS_H:                                             # sewn onto a webbing base that runs edge to edge
        gopen(m="bases")
        _base(p, h2y, 0, h_ - DSY_W / 2, p.w, h_ + DSY_W / 2)
        gclose()
        gopen(m="T")
        if front_right:
            _mark(p, h2y, cf - 0.2 - SSD_L, h_ - SSD_DROP - 0.3125, cf - 0.2, h_ - SSD_DROP + 0.3125)
            _lab(p, h2y, cf - 0.2 - SSD_L - 0.4, h_ - SSD_DROP - 0.2, "T")
        else:
            _mark(p, h2y, cf + 0.2, h_ - SSD_DROP - 0.3125, cf + 0.2 + SSD_L, h_ - SSD_DROP + 0.3125)
        gclose()
    X, Y = p.m(cf, h2y(2.8))
    text(X + (-4 if front_right else 12), Y, "corner seam", size=10, fill=MARK, rot=-90)
    _dim_below(p, frac(p.w))
    gclose()
    return p


body_x = x
# side panel, the wearer's right as the front view sees it: back corner on the left, front corner on the right
pL = _side(x, True, ("SIDE", "cut 2, Ultra 200X"))
pL.dims(which="h")
# front panel: stands on the Cordura's 2 in, the U opening cut out of it
fx_ = x + (pL.w + GX) * S
gopen(p="front")
p = Piece(fx_, _lo_oy, WID + 2 * SA, FRH, S)
h2y = lambda h: h - (CORD_UP - SA)
fc = p.w / 2
hole = p.u_open(fc, ZX, h2y(ZB), ZR, h2y(ZT - SA)) + " Z"
cut_outline(p, p.rect_path(0, 0, p.w, p.h) + " " + hole, ULTRA_F, ULTRA_E)
for xe in (SA, p.w - SA):                                       # front corner seams
    p.line(xe, SA, xe, h2y(BAND_H))
p.line(SA, SA, p.w - SA, SA)                                    # Cordura seam
gopen(m="bandseam")
p.line(SA, h2y(BAND_H), p.w - SA, h2y(BAND_H))                  # band seam
gclose()
add(f'<path d="{p.u_open(fc, ZX + ZFOLD, h2y(ZB - ZFOLD), ZR + ZFOLD, h2y(ZT))}" fill="none" stroke="{MARK}" '
    f'stroke-width="1.2" stroke-dasharray="10 3 2 3"/>')                          # fold, 3/8 back from the cut edge
p.line(fc - ZX, h2y(ZT), fc + ZX, h2y(ZT))
_vnotch(p, fc, p.h, up=False)
_vnotch(p, fc, 0)
p.notch(fc - ZX, h2y(ZC), "R")                          # where the curve starts; match to the door
p.notch(fc + ZX, h2y(ZC), "L")
X, Y = p.m(fc, h2y(3.0))                                         # magnet partner, where the flap's edge lands
add(f'<circle cx="{X:.1f}" cy="{Y:.1f}" r="{0.25 * S:.1f}" fill="none" stroke="{MARK}" stroke-width="1.4"/>')
text(X + 0.25 * S + 4, Y + 4, "magnet [3]", size=10, fill=MARK)
p.grain(fc + ZX + 0.8, h2y(4.6), h2y(9.6))
label(p, [("FRONT", {"weight": 700}), ("cut 1, Ultra 200X", {"fill": MUTED})], h2y(21.15), size=12)
X, Y = p.m(fc + ZX + 0.2, h2y(10.2))
text(X + 4, Y, "cut on zip line; fold 3/8", size=10, fill=MARK, rot=-90)
X, Y = p.m(fc, h2y(ZT) - 1.5)
text(X, Y, f"hinge seam [{frac(ZT)}]", size=10, anchor="middle", fill=STITCH)
X, Y = p.m(fc, h2y(12.2))
text(X, Y, "cut out", size=12, anchor="middle", fill=MUTED, italic=True)
gopen(m="belly")
_base(p, h2y, 0, BELLY_H - DSY_W / 2, p.w, BELLY_H + DSY_W / 2)   # belly band: inside, corner seam to corner seam
X, Y = p.m(fc, h2y(BELLY_H + DSY_W / 2 + 0.35))
text(X, Y, f"belly band [{frac(BELLY_H)}], inside", size=10, anchor="middle", fill=MARK)
gclose()
gopen(m="P")
for sg in (-1, 1):                                              # P: axe loop ends, into the Cordura seam
    _mark(p, h2y, fc + sg * AXL_X - 0.3125, CORD_UP - 0.05, fc + sg * AXL_X + 0.3125, CORD_UP + 0.35)
_lab(p, h2y, fc - AXL_X - 0.75, CORD_UP + 0.05, "P")
gclose()
_dim_below(p, frac(p.w))
gclose()
pF = p
# the other side panel, mirrored: front corner on the left, back corner on the right
pR = _side(fx_ + (pF.w + GX) * S, False, ("SIDE", "mirrored"))
# top band: one piece around the sides and front, folding at the front corners; the band seam along its bottom
gopen(p="top_band")
p = Piece(x + (LOW_W - (WW + 2 * SA)) / 2 * S, _lo_oy - (GY + TBH) * S, WW + 2 * SA, TBH, S)
h2y = lambda h: h - (BAND_H - SA)
c1, c2 = SA + DEP, SA + DEP + WID                               # front corners (fold lines)
fc = (c1 + c2) / 2
cut_outline(p, p.rect_path(0, 0, p.w, p.h), ULTRA_F, ULTRA_E)
p.line(SA, SA, SA, h2y(FIN_H))                                  # back corner seams
p.line(p.w - SA, SA, p.w - SA, h2y(FIN_H))
gopen(m="bandseam")
p.line(SA, SA, p.w - SA, SA)                                    # band seam
gclose()
hem(p, h2y(FIN_H))
for cc in (c1, c2):                                             # front corners fold; notched to meet the corner seams
    p.line(cc, SA, cc, h2y(FIN_H), color=MARK, w=1.2, dash="10 3 2 3")
    _vnotch(p, cc, 0)
for sc in (SA + DEP / 2, p.w - SA - DEP / 2):                   # side centers, where they fold out closed
    p.line(sc, h2y(24), sc, h2y(FIN_H), color=MARK, w=1, dash="10 3 2 3")
p.notch(fc, p.h, "L")
_vnotch(p, fc, 0)
p.grain(p.w - SA - DEP * 3 / 4, h2y(25.6), h2y(29.0))
for cx_, nm in ((SA + DEP / 4, "SIDE"), (fc, "FRONT"), (p.w - SA - DEP / 4, "SIDE")):
    X, Y = p.m(cx_, h2y(26.6))
    text(X, Y, nm, size=11, weight=600, anchor="middle", fill=MARK)
label(p, [("TOP BAND", {"weight": 700}), ("cut 1, Ultra 200X", {"fill": MUTED})], h2y(29.5))
X, Y = p.m(SA + DEP / 2, h2y(28.2))
text(X + 4, Y, "center", size=10, fill=MARK, rot=-90)
X, Y = p.m(c1, h2y(25.0))
text(X - 4, Y, "front corner, fold", size=10, fill=MARK, rot=-90)
for xc_ in (-FLOOP_X, FLOOP_X, -AXS_X, AXS_X):                 # M: front top-strap loops; N: axe shaft loops. Each
    gopen(m="M" if abs(xc_) == FLOOP_X else "N")
    _mark(p, h2y, fc + xc_ - 0.3125, BAND_H, fc + xc_ + 0.3125, BAND_H + SEAM_LOOP_UP)   # stands up out of the band
    _back(p, h2y, fc + xc_ - 0.3125, BAND_H - SA, fc + xc_ + 0.3125, BAND_H)              # seam, its ends in the allowance
    gclose()
gopen(m="M")
_lab(p, h2y, fc - FLOOP_X + 0.75, BAND_H + 0.3, "M")
gclose()
gopen(m="N")
_lab(p, h2y, fc + AXS_X + 0.75, BAND_H + 0.3, "N")
gclose()
gopen(m="bandseam")
X, Y = p.m(p.w - SA, h2y(BAND_H) + 0.25)
text(X, Y - 4, f"band seam [{frac(BAND_H)}]", size=10, anchor="end", fill=STITCH)
gclose()
p.dims(label_w=f"{frac(p.w)}  (8 + 11 + 8 finished)")
gclose()
x += LOW_W * S + PGAP

# ---- front door ---------------------------------------------------------------
DH = (ZT + SA) - (ZB - FLARE)
DW = 2 * (ZX + FLARE)
gopen(p="door")
p = Piece(x, TOP + (PH - DH) * S, DW, DH, S)
cx = p.w / 2
h2y = lambda h: h - (ZB - FLARE)
cut_outline(p, pts_path(p, cx, h2y, u_pts(ZX, ZR, ZT + SA, flare=FLARE), close=True), ULTRA_F, ULTRA_E)
add(f'<path d="{pts_path(p, cx, h2y, u_pts(ZX - ZFOLD, ZR - ZFOLD, ZT, flare=FLARE))}" fill="none" stroke="{MARK}" '
    f'stroke-width="1.2" stroke-dasharray="10 3 2 3"/>')                          # fold, 3/8 back from the cut edge
p.line(cx - ZX, h2y(ZT), cx + ZX, h2y(ZT))
p.notch(cx - (ZX + FLARE), h2y(ZC), "L")                        # where the curve starts; match to the opening
p.notch(cx + (ZX + FLARE), h2y(ZC), "R")
X, Y = p.m(cx, h2y(9.6))
text(X, Y, "flares 3/8", size=10, anchor="middle", fill=MARK)
text(X, Y + 12, "toward the bottom", size=10, anchor="middle", fill=MARK)
p.notch(cx, p.h, "L")
p.grain(cx, h2y(5.6), h2y(8.2))
label(p, [("DOOR", {"weight": 700}), ("cut 1, Ultra 200X", {"fill": MUTED})], h2y(12.2))
gopen(m="E")
add(f'<path d="{p.rect_path(cx - PKT_HW, h2y(ZT - PKT_H), cx + PKT_HW, h2y(ZT))}" fill="none" stroke="{MARK}" '
    f'stroke-width="1.2" stroke-dasharray="10 3 2 3"/>')                           # E: the pocket hangs here
X, Y = p.m(cx, h2y(ZT - PKT_H - 0.7))
text(X, Y, "pocket (E) hangs", size=10, anchor="middle", fill=MARK)
text(X, Y + 12, "from the hinge seam", size=10, anchor="middle", fill=STITCH)
gclose()
X, Y = p.m(cx, h2y(ZB) + 1.15)
text(X, Y, "cut on zip line", size=10, anchor="middle", fill=MARK)
p.dims()
gclose()
x += p.w * S + PGAP

# ---- storm flap -----------------------------------------------------------------
FO = FLAP + FLAP_HEM                                           # outer cut edge, past the door's zip line
FLH = (ZT + SA) - (ZB - FLARE - FO)
FW = 2 * (ZX + FLARE + FO)
gopen(p="storm_flap")
p = Piece(x, TOP + (PH - FLH) * S, FW, FLH, S)
cx = p.w / 2
h2y = lambda h: h - (ZB - FLARE - FO)
_in = u_pts(ZX - FLAP_TUCK, ZR - FLAP_TUCK, ZT + SA, flare=FLARE)
band = (pts_path(p, cx, h2y, u_pts(ZX + FO, ZR + FO, ZT + SA, flare=FLARE)) + " L" +
        " L".join(p.P(cx + x_, h2y(h)) for x_, h in reversed(_in)) + " Z")
cut_outline(p, band, ULTRA_F, ULTRA_E)
add(f'<path d="{pts_path(p, cx, h2y, u_pts(ZX - ZFOLD, ZR - ZFOLD, ZT, flare=FLARE))}" fill="none" stroke="{STITCH}" '
    f'stroke-width="1.6" stroke-dasharray="6 4"/>')                                # under the door's folded edge
add(f'<path d="{pts_path(p, cx, h2y, u_pts(ZX + FLAP, ZR + FLAP, ZT, flare=FLARE))}" fill="none" stroke="{MARK}" '
    f'stroke-width="1.2" stroke-dasharray="10 3 2 3"/>')                          # hemmed edge, 7/8 past
add(f'<path d="{pts_path(p, cx, h2y, u_pts(ZX + FLAP - 0.45, ZR + FLAP - 0.45, ZT, flare=FLARE))}" fill="none" '
    f'stroke="{STITCH}" stroke-width="1.2" stroke-dasharray="6 4"/>')              # hem stitch
for sg in (-1, 1):                                              # top ends tack down over the zip ends
    (X0, Y0), (X1, Y1) = p.m(cx + sg * (ZX + 0.1), h2y(ZT - 0.25)), p.m(cx + sg * (ZX + FLAP - 0.1), h2y(ZT - 0.25))
    add(f'<line x1="{X0:.1f}" y1="{Y0:.1f}" x2="{X1:.1f}" y2="{Y1:.1f}" stroke="{MARK}" stroke-width="3"/>')
p.notch(cx - (ZX + FO + FLARE), h2y(ZC), "L")
p.notch(cx + (ZX + FO + FLARE), h2y(ZC), "R")
X, Y = p.m(cx + ZX + FLAP, h2y(ZT - 0.25))
text(X + 5, Y + 4, "tack", size=10, fill=MARK)
MG_H = ZB - FLARE - FLAP + 0.25                                 # magnet, in the hem at bottom center, over [3]
X, Y = p.m(cx, h2y(MG_H))
add(f'<circle cx="{X:.1f}" cy="{Y:.1f}" r="{MAG_D / 2 * S:.1f}" fill="none" stroke="{MARK}" stroke-width="1.4"/>')
for sg in (-1, 1):                                              # stitched across the hem either side to hold it
    p.line(cx + sg * 0.4, h2y(ZB - FLARE - FLAP), cx + sg * 0.4, h2y(ZB - FLARE - FLAP + 0.5), w=1.2)
X2, Y2_ = p.m(cx, h2y(ZC - (ZR - SA + FLARE) + 0.55))
text(X2, Y2_, "magnet", size=10, anchor="middle", fill=MARK)
label(p, [("STORM FLAP", {"weight": 700}), ("cut 1, Ultra 200X", {"fill": MUTED}),
          ("outer edge", {"fill": MARK}), ("hemmed 1/4 + 1/2", {"fill": MARK})], h2y(13.4), size=11)
X, Y = p.m(cx, 0)
text(X, Y + 18, "inner edge under the door's fold", size=10, anchor="middle", fill=STITCH)
p.dims()
gclose()
x += p.w * S + PGAP

# ---- shoulder strap: shell, stretch woven backing and foam pad on one piece --------------------
cut_poly = strap_shape(SA, ext0=TAIL)
xs_, ys_ = [q[0] for q in cut_poly], [q[1] for q in cut_poly]
sx0, sy0 = min(xs_), min(ys_)
gopen(p="strap strap_backing strap_pad")
p = Piece(x, TOP + (PH - (max(ys_) - sy0)) * S, max(xs_) - sx0, max(ys_) - sy0, S)
tp = lambda poly: "M" + " L".join(p.P(x_ - sx0, y_ - sy0) for x_, y_ in poly) + " Z"
cut_outline(p, tp(cut_poly), GRID_F, GRID_E)
add(f'<path d="{tp(strap_shape(0.0))}" fill="none" stroke="{STITCH}" stroke-width="1.4" stroke-dasharray="6 4"/>')
add(f'<path d="{tp(strap_shape(-0.25, 0.5, STRAP_LEN - 0.5 - (STRAP_HW1 - 0.25)))}" fill="none" stroke="{MARK}" '
    f'stroke-width="1.2" stroke-dasharray="10 3 2 3"/>')
cl_ = "M" + " L".join(p.P(x_ - sx0, y_ - sy0) for x_, y_ in STRAP_CL)
att_ = strap_ends(0.0)                                           # the fold: the strap seam's line, A-B
gopen(m="A B strapseam")
add(f'<line x1="{p.m(att_[0][0] - sx0, att_[0][1] - sy0)[0]:.1f}" y1="{p.m(att_[0][0] - sx0, att_[0][1] - sy0)[1]:.1f}" '
    f'x2="{p.m(att_[-1][0] - sx0, att_[-1][1] - sy0)[0]:.1f}" y2="{p.m(att_[-1][0] - sx0, att_[-1][1] - sy0)[1]:.1f}" '
    f'stroke="{MARK}" stroke-width="1.4" stroke-dasharray="10 3 2 3"/>')
gclose()
_c0 = strap_pt(0.0)[0]
_c1 = STRAP_TIP
(ax_, ay_), (bx_, by_) = p.m(_c0[0] - sx0, _c0[1] - sy0), p.m(_c1[0] - sx0, _c1[1] - sy0)
add(f'<line x1="{ax_:.1f}" y1="{ay_:.1f}" x2="{bx_:.1f}" y2="{by_:.1f}" stroke="{INK}" stroke-width="0.9" '
    f'stroke-dasharray="2 2"/>')
for qx, qy in ((ax_, ay_), (bx_, by_)):
    add(f'<circle cx="{qx:.1f}" cy="{qy:.1f}" r="2.4" fill="{INK}"/>')
add(f'<path d="{cl_}" fill="none" stroke="{MARK}" stroke-width="0.8" opacity="0.6"/>')
X, Y = p.m(_SP[0][0] - sx0, _SP[0][1] - sy0)
text(X - 30, Y - 65, "the end sandwiches 1/2 in into", size=10, fill=MARK)
text(X - 30, Y - 52, "the exterior's strap seam; this", size=10, fill=MARK)
text(X - 30, Y - 39, "line is its seam line, A-B", size=10, fill=MARK)
X, Y = p.m(_SP[-1][0] - sx0, _SP[-1][1] - sy0)
text(X, Y + 30, "bottom: lower strap webbing", size=10, anchor="middle", fill=MARK)
X, Y = p.m(_SP[3][0] - sx0 - 0.1, _SP[3][1] - sy0)
text(X, Y, "SHOULDER", size=11, weight=700, anchor="middle", rot=-84)
X, Y = p.m(_SP[3][0] - sx0 + 0.75, _SP[3][1] - sy0)
text(X, Y, "STRAP", size=11, weight=700, anchor="middle", rot=-84)
sX = p.m(p.w / 2, 0)[0]
text(sX, ROW1_Y + 34, "3 wide at the fold to 2 at the round; 18 straight", size=10, anchor="middle", fill=MUTED)
text(sX, ROW1_Y + 48, "cut 2 UltraGrid shells, 2 stretch woven backings, 2 foam", size=10, anchor="middle", fill=MUTED)
text(sX, ROW1_Y + 62, "pads to the inner line; reverse one of each", size=10, anchor="middle", fill=MUTED)
gclose()
x += p.w * S + PGAP

# ---- bottom (Cordura) --------------------------------------------------------------
BH = DEP + CORD_UP + 2 * SA
gopen(p="bottom")
p = Piece(x, TOP + (PH - BH) * S, WID + 2 * SA, BH, S)
cut_outline(p, p.rect_path(0, 0, p.w, p.h), CORD_F, CORD_E)
add(f'<path d="{p.rect_path(SA, SA, p.w - SA, p.h - SA)}" fill="none" stroke="{CORD_E}" stroke-width="1.4" stroke-dasharray="6 4"/>')
p.line(0, SA + DEP, p.w, SA + DEP, color=MARK, w=1.2, dash="10 3 2 3")
p.grain(p.w / 2, 1.3, 3.6)
label(p, [("BOTTOM", {"weight": 700}), ("cut 1, 1000D Cordura", {"fill": MUTED})], 6.2)
X, Y = p.m(p.w / 2, SA + DEP + 0.95)
text(X, Y, "front, 2 in up", size=10, anchor="middle", fill=MARK)
X, Y = p.m(p.w / 2, SA + DEP - 0.75)
text(X, Y, "fold: front bottom edge", size=10, anchor="middle", fill=MARK)
X, Y = p.m(p.w / 2, SA)
text(X, Y + 14, "back edge", size=10, anchor="middle", fill=MARK)
p.dims()
gclose()
bottom_x, bottom_w = x, p.w * S
# door pocket beside the bottom piece: one piece wrapped into a flat tube, folded at the bottom and again at the top,
# where the hinge seam catches the fold. Its two cut ends meet on the front face 3/4 in below the hinge seam, each
# folded 3/8 under and topstitched onto one tape of a 6 in zip (stop to stop); the side seams close both ends.
PK_HEM, PK_ZIP, PK_GAP, PK_TOPA, PKZ = 0.375, 0.75, 0.1875, SA, 6.0    # hem; zip below the seam; fold to coil; fold above
_pk_up = PK_TOPA + PK_ZIP - PK_GAP                                        # the seam; zip length. Upper strip, fold to edge
_pk_front = PKT_H - PK_ZIP - PK_GAP                                       # front face, bottom fold to its folded edge
PKW, PKH = 2 * PKT_HW + 2 * SA, 2 * PK_HEM + _pk_up + (PK_TOPA + PKT_H) + _pk_front
PK_Y = [PK_HEM, PK_HEM + _pk_front, PK_HEM + _pk_front + PK_TOPA + PKT_H, PKH - PK_HEM]   # hem, bottom fold, top fold, hem
gopen(p="door_pocket")
p3 = Piece(x + bottom_w + PGAP, TOP + (PH - PKH) * S, PKW, PKH, S)
cut_outline(p3, p3.rect_path(0, 0, p3.w, p3.h), ULTRA_F, ULTRA_E)
p3.line(SA, 0, SA, p3.h)                                         # side seams, both sides
p3.line(p3.w - SA, 0, p3.w - SA, p3.h)
for yf_ in (PK_Y[1], PK_Y[2]):                                   # the bottom and top folds
    gopen(m="E" if yf_ == PK_Y[2] else None)
    p3.line(0, yf_, p3.w, yf_, color=MARK, w=1.2, dash="10 3 2 3")
    gclose()
for yh_ in (PK_Y[0], PK_Y[3]):                                   # each end folds under here, onto one tape of the zip
    p3.line(p3.w / 2 - PKZ / 2, yh_, p3.w / 2 + PKZ / 2, yh_, color="#3A6EA5", w=2.2, dash="2 2")
for yy_, lb_, dy_ in ((PK_Y[2], "top fold", 11), (PK_Y[1], "bottom fold", -4)):
    X, Y = p3.m(p3.w / 2, yy_)
    text(X, Y + dy_, lb_, size=9, fill=MARK, anchor="middle")
for yy_, dy_ in ((PK_Y[3], 10), (PK_Y[0], -4)):
    X, Y = p3.m(p3.w / 2, yy_)
    text(X, Y + dy_, "hem onto zip", size=9, fill="#3A6EA5", anchor="middle")
X, Y = p3.m(p3.w / 2, p3.h)
p3.dims()
text(X, Y - 78, "DOOR POCKET", size=11, weight=700, anchor="middle")
text(X, Y - 64, "cut 1, Ultra 200X; folds at top", size=10, anchor="middle", fill=MUTED)
text(X, Y - 50, "and bottom; ends hem onto the", size=10, anchor="middle", fill=MUTED)
text(X, Y - 36, "6 in zip; top fold in the seam", size=10, anchor="middle", fill=MUTED)
gclose()
MPD = 1.25                                                      # magnet patch: a small circle over the front's magnet
gopen(p="magnet_patch")
pmx, pmy = p3.ox + p3.w * S + 26 + MPD * S / 2, ROW1_Y - MPD * S / 2
add(f'<circle cx="{pmx:.1f}" cy="{pmy:.1f}" r="{MPD * S / 2:.1f}" fill="{ULTRA_F}" stroke="{ULTRA_E}" stroke-width="1.8"/>')
add(f'<circle cx="{pmx:.1f}" cy="{pmy:.1f}" r="{(MPD / 2 - 0.125) * S:.1f}" fill="none" stroke="{STITCH}" stroke-width="1.2" '
    f'stroke-dasharray="4 3"/>')
add(f'<circle cx="{pmx:.1f}" cy="{pmy:.1f}" r="{MAG_D / 2 * S:.1f}" fill="none" stroke="{MARK}" stroke-width="1.2"/>')
text(pmx + MPD * S / 2 + 8, pmy - 6, "MAGNET PATCH", size=10, weight=700)
text(pmx + MPD * S / 2 + 8, pmy + 7, "cut 1, 1 1/4 circle", size=10, fill=MUTED)
gclose()

# ---- hipbelt: one piece, shell and lining the same shape, three foam pads inside ----------------
def belt_outline(off, n=24):
    """Belt in its own coords (u along it from center, v up from its centerline), grown by `off`."""
    a, b = WID / 2, BELT_TIP - WING_HF / 2                       # 4 in tall across the back; start of each round
    r = WING_HF / 2 + off
    lo = [(-b, -r), (-a, -(2.0 + off)), (a, -(2.0 + off)), (b, -r)]
    arc_r = [(b + r * math.sin(math.pi * k / n), -r * math.cos(math.pi * k / n)) for k in range(1, n)]
    hi = [(b, r), (a, 2.0 + off), (-a, 2.0 + off), (-b, r)]
    arc_l = [(-b - r * math.sin(math.pi * k / n), r * math.cos(math.pi * k / n)) for k in range(1, n)]
    return lo + arc_r + hi + arc_l


def wing_foam(n=24):
    """Right wing's foam pad: the inner line, from the pivot gap to the tip."""
    u0, a, b = BELT_PIV + BELT_GAP / 2, WID / 2, BELT_TIP - WING_HF / 2
    r, hv = WING_HF / 2 - FOAM_IN, 2.0 - FOAM_IN
    return ([(u0, -hv), (a, -hv), (b, -r)] + [(b + r * math.sin(math.pi * k / n), -r * math.cos(math.pi * k / n))
                                              for k in range(1, n)] + [(b, r), (a, hv), (u0, hv)])


FOAM_C = BELT_PIV - BELT_GAP / 2                                  # center pad's half-width
FOAM_WL = BELT_TIP - FOAM_IN - (BELT_PIV + BELT_GAP / 2)         # wing pad's length
gopen(p="hipbelt belt_lining belt_center_pad belt_wing_pad")
pw = Piece(1352, 292, 2 * BELT_TIP + 2 * SA, 4.0 + 2 * SA, S)
tw = lambda poly: "M" + " L".join(pw.P(u + BELT_TIP + SA, v + 2.0 + SA) for u, v in poly) + " Z"
cut_outline(pw, tw(belt_outline(SA)), GRID_F, GRID_E)
add(f'<path d="{tw(belt_outline(0.0))}" fill="none" stroke="{STITCH}" stroke-width="1.4" stroke-dasharray="6 4"/>')
_fm = f'fill="none" stroke="{MARK}" stroke-width="1.2" stroke-dasharray="10 3 2 3"'
add(f'<path d="{tw([(-FOAM_C, -2 + FOAM_IN), (FOAM_C, -2 + FOAM_IN), (FOAM_C, 2 - FOAM_IN), (-FOAM_C, 2 - FOAM_IN)])}" {_fm}/>')
for sg in (-1, 1):
    add(f'<path d="{tw([(sg * u, v) for u, v in wing_foam()])}" {_fm}/>')
for u_ in (0.0, -WID / 2, WID / 2):                               # notches: center and the back's edges
    for v_, d_ in ((2.0 + SA, 1), (-2.0 - SA, -1)):
        X, Y = pw.m(u_ + BELT_TIP + SA, v_ + 2.0 + SA)
        add(f'<path d="M{X - 4:.1f},{Y:.1f} L{X:.1f},{Y + 7 * d_:.1f} L{X + 4:.1f},{Y:.1f} Z" fill="{MARK}"/>')
X, Y = pw.m(BELT_TIP + SA, pw.h / 2)
text(X, Y + 4, "HIPBELT", size=11, weight=700, anchor="middle")
pw.dims()
X, Y = pw.m(pw.w / 2, 0)
for k_, t_ in enumerate(["one piece, 25 end to end: 4 tall across the back, tapering to 3,",
                         "7 past each edge. Notches: center and the back's edges. Cut 1 UltraGrid",
                         "shell, 1 stretch woven lining; 3 pads of 1/2 in foam to the inner",
                         "lines, with 1/2 in gaps for the pivots, just outside the sleeves"]):
    text(X, Y + 18 + 14 * k_, t_, size=10, anchor="middle", fill=MUTED)
gclose()

# ---- lower strap anchor wedge: folds over the strap's bottom webbing; both go into the back corner seam at 45 deg ---
# Cut with a chevron end, so folded along its center both halves of the end lie on one 45 deg line: the corner seam
# catches the wedge and the webbing's end (cut on the same 45) together, and the strap leaves the seam angled up,
# the way it pulls when worn. Folded, it's the same shape flipped over, so one piece serves both corners.
WG_L, WG_W0, WG_W1 = 5.5, 1.75, 1.25            # finished, folded: length along the fold, width at the seam end and at the tip
WG_WEB = 0.625                                   # the lower strap webbing, 16 mm
from shapely.geometry import Polygon as _WPoly
_wf = [(0, 0), (WG_W0, -WG_W0), (WG_L, -WG_W1), (WG_L, WG_W1), (WG_W0, WG_W0)]     # stitch lines, fold along y = 0
_wc = list(_WPoly(_wf).buffer(SA, join_style="mitre").exterior.coords)[:-1]         # cut line, 1/2 out all round
_wx0, _wy0 = min(x_ for x_, _ in _wc), min(y_ for _, y_ in _wc)
WG_CW, WG_CH = max(x_ for x_, _ in _wc) - _wx0, max(y_ for _, y_ in _wc) - _wy0     # the cut piece's size
gopen(p="wedge")
pg = Piece(1590, 498, WG_CW, WG_CH, S)
cyg = -_wy0                                      # the fold
xa = -_wx0                                       # the chevron's point, on the stitch line
twg = lambda poly: "M" + " L".join(pg.P(xa + x_, cyg + y_) for x_, y_ in poly) + " Z"
cut_outline(pg, twg(_wc), ULTRA_F, ULTRA_E)
add(f'<path d="{twg(_wf)}" fill="none" stroke="{STITCH}" stroke-width="1.4" stroke-dasharray="6 4"/>')
_r2 = SA * math.sqrt(2)                          # the raw edge, along the chevron's arm
_wb = [(xa + y_ - _r2, cyg + y_) for y_ in (WG_W1 / 2 - WG_WEB / 2, WG_W1 / 2 + WG_WEB / 2)]
_wb = _wb + [(pg.w + 0.9, _wb[1][1]), (pg.w + 0.9, _wb[0][1])]
add(f'<path d="M{" L".join(pg.P(x_, y_) for x_, y_ in _wb)} Z" fill="#262626" fill-opacity="0.08" '
    f'stroke="#262626" stroke-opacity="0.55" stroke-width="1" stroke-dasharray="4 3"/>')   # the webbing, end cut at 45
pg.line(xa - _r2, cyg, pg.w, cyg, color=MARK, w=1.2, dash="10 3 2 3")
X, Y = pg.m(xa + WG_W0 + 0.3, cyg)
text(X, Y + 11, "fold", size=9, fill=MARK)
X, Y = pg.m(xa + WG_W0 / 2 - 0.25, cyg + WG_W0 / 2 + 0.35)
text(X, Y, "45\u00b0", size=9, anchor="end", fill=MARK)
pg.dims()
X, Y = pg.m(0, 0)
X -= 18                                          # left-aligned: centered, it would run into the door pocket
for k_, (t_, kw_) in enumerate([("STRAP WEDGE", {"weight": 700, "size": 11, "fill": INK}),
                                ("cut 2, Ultra 200X; folds over", {"size": 10, "fill": MUTED}),
                                ("the lower strap webbing; its", {"size": 10, "fill": MUTED}),
                                ("45\u00b0 end and the webbing's go", {"size": 10, "fill": MUTED}),
                                ("into the back corner seam", {"size": 10, "fill": MUTED})]):
    text(X, Y + 18 + 14 * k_, t_, anchor="start", **kw_)
gclose()

# ---- strap backer: UltraGrid, folded in half, behind each wedge's end in the back corner seam -----------------
BK_L, BK_W = 3.0, 2.0                            # cut; folds to 3 x 1, against the side panel's wrong side
gopen(p="strap_backer")
pb = Piece(1566, 676, BK_L, BK_W, S)
cut_outline(pb, pb.rect_path(0, 0, BK_L, BK_W), GRID_F, GRID_E)
pb.line(0, BK_W / 2, BK_L, BK_W / 2, color=MARK, w=1.2, dash="10 3 2 3")
X, Y = pb.m(BK_L, BK_W)
for k_, (t_, kw_) in enumerate([("STRAP BACKER", {"weight": 700, "size": 10, "fill": INK}),
                                ("cut 2, UltraGrid; folds", {"size": 10, "fill": MUTED}),
                                ("in half, behind the", {"size": 10, "fill": MUTED}),
                                ("wedge in the seam", {"size": 10, "fill": MUTED})]):
    text(X + 10, Y + 9 + 13 * k_, t_, **kw_)
gclose()

ROW1_BOTTOM = TOP + PH * S

# ---- exterior back: upper, main and the Cordura lumbar, drawn where they sit; the permanent foam beside -------
R1B = ROW1_BOTTOM + 86
add(f'<line x1="60" y1="{R1B}" x2="{W - 60}" y2="{R1B}" stroke="#ECE7DF" stroke-width="1"/>')
text(60, R1B + 34, "EXTERIOR BACK", size=14, weight=700)
text(200, R1B + 34, "same scale; three pieces against you, over the interior back, drawn where they sit", size=13, fill=MUTED)
R1B_TOP = R1B + 84
_ext = lambda h_: _FA[1] + _FS * (WID / 2 + SA - _FA[0]) - _FA[1] + h_   # the strap seam's height at the cut edge
_GAPV, _GAPH = 2.4, 0.8                                                   # in, between the pieces as drawn
_LROW = WID + 2 * SA
_EX0 = 110
# upper back: from the strap seam up to the top edge, which folds 1/2 under
_up_h0, _up_h1 = _ext(_FA[1] - SA), TOP_SEAM + SA
gopen(p="upper_back")
pup = Piece(_EX0, R1B_TOP, WID + 2 * SA, _up_h1 - _up_h0, S)
tup = lambda poly: "M" + " L".join(pup.P(x_ + WID / 2 + SA, h_ - _up_h0) for x_, h_ in poly) + " Z"
_up_cut = [(-WID / 2 - SA, _ext(_FA[1] - SA)), (0.0, PEAK_H - SA),
           (WID / 2 + SA, _ext(_FA[1] - SA)), (WID / 2 + SA, _up_h1), (-WID / 2 - SA, _up_h1)]
cut_outline(pup, tup(_up_cut), ULTRA_F, ULTRA_E)
add(f'<path d="{tup([(-WID / 2, TOP_SEAM)] + FOLD_PTS + [(WID / 2, TOP_SEAM)])}" fill="none" stroke="{STITCH}" '
    f'stroke-width="1.4" stroke-dasharray="6 4"/>')
gopen(m="topedge")
pup.line(0, TOP_SEAM - _up_h0, pup.w, TOP_SEAM - _up_h0, color=MARK, w=1.2, dash="10 3 2 3")   # top edge folds here
gclose()
for sx_ in (-1, 1):
    for xx_ in (HANDLE_X, LIFT_X, LOOP_X):                                   # what comes out of the top edge
        gopen(m={HANDLE_X: "J", LIFT_X: "G", LOOP_X: "K"}[xx_])
        X, Y = pup.m(WID / 2 + SA + sx_ * xx_, pup.h)
        add(f'<path d="M{X - 4:.1f},{Y:.1f} L{X:.1f},{Y + 7:.1f} L{X + 4:.1f},{Y:.1f} Z" fill="{MARK}"/>')
        gclose()
    for (fx_, fh_), nm_ in ((_FA, "A"), (_FB, "B")):                         # where the straps sandwich in: A and B
        gopen(m=nm_)
        pup.notch(WID / 2 + SA + sx_ * fx_, fh_ - SA - _up_h0, "L" if sx_ < 0 else "R")
        gclose()
pup.dims()
label(pup, [("UPPER BACK", {"weight": 700}), ("cut 1, Ultra 200X", {"fill": MUTED})], pup.h / 2 + 0.55, size=11)
gclose()
# main back: from the lumbar seam up to the strap seam
_mn_h0, _mn_h1 = LUMB_H - SA, PEAK_H + SA
gopen(p="main_back")
pmn = Piece(_EX0, pup.oy + pup.h * S + _GAPV * S, WID + 2 * SA, _mn_h1 - _mn_h0, S)
tmn = lambda poly: "M" + " L".join(pmn.P(x_ + WID / 2 + SA, h_ - _mn_h0) for x_, h_ in poly) + " Z"
_mn_cut = [(-WID / 2 - SA, _mn_h0), (WID / 2 + SA, _mn_h0), (WID / 2 + SA, _ext(_FA[1] + SA)),
           (0.0, PEAK_H + SA), (-WID / 2 - SA, _ext(_FA[1] + SA))]
cut_outline(pmn, tmn(_mn_cut), ULTRA_F, ULTRA_E)
add(f'<path d="{tmn([(-WID / 2, LUMB_H)] + FOLD_PTS + [(WID / 2, LUMB_H)])}" fill="none" stroke="{STITCH}" '
    f'stroke-width="1.4" stroke-dasharray="6 4"/>')
for sx_ in (-1, 1):
    for (fx_, fh_), nm_ in ((_FA, "A"), (_FB, "B")):
        gopen(m=nm_)
        pmn.notch(WID / 2 + SA + sx_ * fx_, fh_ + SA - _mn_h0, "L" if sx_ < 0 else "R")
        gclose()
pmn.dims()
label(pmn, [("MAIN BACK", {"weight": 700}), ("cut 1, Ultra 200X", {"fill": MUTED})], pmn.h / 2 + 0.6)
gclose()
# lumbar: one piece of Cordura, matching the bottom; the hipbelt sews onto it (H, L), never through the interior
_lum_oy = pmn.oy + pmn.h * S + _GAPV * S
gopen(p="lumbar")
plc = Piece(110, _lum_oy, WID + 2 * SA, LUMB_H + 2 * SA, S)
cut_outline(plc, plc.rect_path(0, 0, plc.w, plc.h), CORD_F, CORD_E)
add(f'<path d="{plc.rect_path(SA, SA, plc.w - SA, plc.h - SA)}" fill="none" stroke="{CORD_E}" stroke-width="1.4" stroke-dasharray="6 4"/>')
_hb = f'fill="none" stroke="{MARK}" stroke-width="1.1" stroke-dasharray="10 3 2 3"'
gopen(m="H")
for sg in (-1, 1):                                              # where the hipbelt sews on: H and L
    plc.line(plc.w / 2 + sg * BELT_PIV, SA + BELT_H0, plc.w / 2 + sg * BELT_PIV, SA + BELT_H1, color=MARK, w=1.1, dash="10 3 2 3")
gclose()
gopen(m="L")
for h_ in (BELT_H0 + 0.125, BELT_H1 - 0.125):
    plc.line(plc.w / 2 - BELT_LH, SA + h_, plc.w / 2 + BELT_LH, SA + h_, color=MARK, w=1.1, dash="10 3 2 3")
gclose()
plc.dims()
label(plc, [("LUMBAR", {"weight": 700}), ("Cordura, cut 1", {"fill": MUTED})], plc.h / 2 + 0.45, size=9)
X, Y = plc.m(plc.w / 2, 0)
text(X, Y + 18, "dash-dot: where the hipbelt sews on (H, L)", size=10, anchor="middle", fill=MUTED)
gclose()
# the permanent foam, loose between the layers
FOAM_BW = WID - 2 * FOAM_CLR
FOAM_BH = (TOP_SEAM - 0.375 - FOAM_CLR) - FOAM_CLR
gopen(p="back_foam")
ppd = Piece(110 + _LROW * S + 70, R1B_TOP, FOAM_BW, FOAM_BH, S)
add(f'<path d="{ppd.rect_path(0, 0, ppd.w, ppd.h)}" fill="#EEF0F2" stroke="{MARK}" stroke-width="1.4" stroke-dasharray="6 4"/>')
ppd.dims()
label(ppd, [("BACK FOAM", {"weight": 700}), ("3-6 mm, cut 1", {"fill": MUTED})], FOAM_BH / 2 + 0.6)
X, Y = ppd.m(ppd.w / 2, 0)
text(X, Y + 18, "permanent; loose between", size=10, anchor="middle", fill=MUTED)
text(X, Y + 32, "the layers, caught by no seam", size=10, anchor="middle", fill=MUTED)
gclose()
_bx = ppd.ox + ppd.w * S + 70
prose(True)
for k_, t_ in enumerate([
        "The back is double. The interior back runs the full height and",
        "carries the stay sleeves on its inside. Over it, against you, the",
        "exterior back is three pieces, joined to the interior only around",
        "its edge: the back corner seams, the bottom seam and its top edge.",
        "",
        f"Upper: from the strap seam up to the top edge at [{frac(TOP_SEAM)}], which folds",
        "1/2 in under and stitches through the interior in two rows, across",
        "the stay flaps just below their fold. The load lifters, grab handle",
        "and back top-strap loops come out of that edge (notches).",
        "",
        f"Main: from the strap seam down to the lumbar seam at [{frac(LUMB_H)}]. The",
        "shoulder straps sandwich into the strap seam at A-B (notches); its",
        "allowance is bound with 1 in webbing on the inside.",
        "",
        "Lumbar: one piece of brick red Cordura, matching the bottom. The",
        "hipbelt sews onto it (H, L) and never through the interior back.",
        "",
        "Foam: thin closed-cell, permanent, loose between the layers; cut",
        f"{frac(FOAM_CLR)} in inside the edge seams so none of them catches it."]):
    text(_bx, R1B_TOP + 10 + 20 * k_, t_, size=14)
prose(False)

# ---- roll-top sleeves: a plain strip, folded like bias tape around the Rigilene --------------------
SLX = 780 if INTERACTIVE else 1300
text(SLX, R1B + 34, "ROLL-TOP SLEEVES", size=14, weight=700)
text(SLX + 150, R1B + 34, "same scale", size=13, fill=MUTED)
gopen(p="roll_sleeve")
psl = Piece(SLX + 80, R1B_TOP + 6, SLV_CUT[1], SLV_CUT[0], S)
cut_outline(psl, psl.rect_path(0, 0, psl.w, psl.h), ULTRA_F, ULTRA_E)
_mid = psl.h / 2                                                    # center fold: the sleeve's top edge
_rg = (psl.w - 17.0) / 2                                            # the Rigilene, 17 in, in the channel
add(f'<path d="{psl.rect_path(_rg, _mid + 0.06, psl.w - _rg, _mid + 0.56)}" fill="#9FB8CC" opacity="0.75"/>')
for y_ in (0.25, psl.h - 0.25, _mid):                               # long edges fold 1/4 in, then in half
    psl.line(0, y_, psl.w, y_, color=MARK, w=1.2, dash="10 3 2 3")
_te = (SLV_CUT[1] - SLV_FIN[1]) / 2
for x_ in (_te, psl.w - _te):                                       # ends turn under to the finished length
    psl.line(x_, 0, x_, psl.h, color=MARK, w=1.2, dash="10 3 2 3")
for y_ in (_mid - 0.625, _mid + 0.625):                             # channel, 5/8 below the fold, through both halves
    psl.line(_te, y_, psl.w - _te, y_)
psl.dims()
X, Y = psl.m(psl.w / 2, 0)
_slv_cap = ([("long edges fold 1/4 in, then in half on the center line;", {"size": 10, "fill": MUTED}),
             ("ends turn under 1/2; channel 5/8 below the center fold", {"size": 10, "fill": MUTED}),
             ("holds 1/2 in Rigilene, ~17 in (shaded)", {"size": 10, "fill": MUTED})] if INTERACTIVE else
            [("long edges fold 1/4 to the middle, then it folds in half", {"size": 10, "fill": MUTED}),
             ("on the center line, which becomes its top edge; ends turn", {"size": 10, "fill": MUTED}),
             ("under 1/2. The channel, 5/8 below that fold, holds the", {"size": 10, "fill": MUTED}),
             ("1/2 in Rigilene, ~17 in (shaded). Inside the top edge.", {"size": 10, "fill": MUTED})])
for k_, (t_, kw_) in enumerate([("ROLL-TOP SLEEVE", {"weight": 700, "size": 11, "fill": INK}),
                                ("cut 2, Ultra 200X; 1 x 19 finished", {"size": 10, "fill": MUTED})] + _slv_cap):
    text(X, Y + 18 + 14 * k_, t_, anchor="middle", **kw_)
gclose()
ROW1B_BOTTOM = _lum_oy + plc.h * S + 44
gclose()
SECTIONS["pieces"] = [60, 180, W - 120, round(ROW1B_BOTTOM - 180)]

# ============================== BACK PANEL PLACEMENT ==================================
YB = ROW1B_BOTTOM + 104
prose(True)
add(f'<line x1="60" y1="{YB - 34}" x2="{W - 60}" y2="{YB - 34}" stroke="#D9D4CC" stroke-width="1.5"/>')
text(60, YB, "PLACEMENT", size=16, weight=700)
text(60, YB + 22, "The back's harness side, drawn larger, showing where things attach; E is on the door, M and N on the top band, P on the front, S and T on the sides. Both sides mirror about the center line.",
     size=13, fill=MUTED)
prose(False)
gopen(section="placement")
DS = 30                       # px per inch
WB, WT = 16.0, 26.0           # window, pack heights
DX0, DY0 = 190, YB + 64
bx = lambda xc: DX0 + (6.0 + xc) * DS
by = lambda h: DY0 + (WT - h) * DS
add('<defs><clipPath id="bpwin"><rect x="{:.1f}" y="{:.1f}" width="{:.1f}" height="{:.1f}"/></clipPath></defs>'.format(
    bx(-6), by(WT), 12 * DS, (WT - WB) * DS))
add(f'<rect x="{bx(-6):.1f}" y="{by(WT):.1f}" width="{12 * DS}" height="{(WT - WB) * DS:.1f}" fill="{ULTRA_F}"/>')
for xc in (-6, 6):                                              # cut edges
    add(f'<line x1="{bx(xc):.1f}" y1="{by(WT):.1f}" x2="{bx(xc):.1f}" y2="{by(WB):.1f}" stroke="{ULTRA_E}" stroke-width="1.8"/>')
for h_ in (WB, WT):                                             # break lines
    zz = " ".join(f"{bx(-6 + k * 0.5):.1f},{by(h_) + (3 if k % 2 else -3):.1f}" for k in range(25))
    add(f'<polyline points="{zz}" fill="none" stroke="{MUTED}" stroke-width="1"/>')
for xc in (-5.5, 5.5):                                          # corner seams
    add(f'<line x1="{bx(xc):.1f}" y1="{by(WT):.1f}" x2="{bx(xc):.1f}" y2="{by(WB):.1f}" stroke="{STITCH}" '
        f'stroke-width="1.4" stroke-dasharray="6 4"/>')
add(f'<line x1="{bx(0):.1f}" y1="{by(WT) - 8:.1f}" x2="{bx(0):.1f}" y2="{by(WB) + 8:.1f}" stroke="{MARK}" '
    f'stroke-width="1.2" stroke-dasharray="10 3 2 3"/>')

gopen(m="sleeves")
for sg in (-1, 1):                                              # webbing stay sleeves, inside
    x0_, x1_ = sorted((bx(sg * SLV_X0), bx(sg * SLV_X1)))
    add(f'<rect x="{x0_:.1f}" y="{by(SLV_TOP):.1f}" width="{x1_ - x0_:.1f}" height="{by(WB) - by(SLV_TOP):.1f}" fill="none" '
        f'stroke="{MUTED}" stroke-width="1" stroke-dasharray="3 3" clip-path="url(#bpwin)"/>')
gclose()

tpb = lambda poly: "M" + " L".join(f"{bx(x_):.1f},{by(y_):.1f}" for x_, y_ in poly) + " Z"
for mir in (False, True):
    ghost = strap_shape(0.0, 0.0, 9.0, cap=False, mirror=mir, dx=STRAP_DX)
    add(f'<path d="{tpb(ghost)}" fill="#262626" fill-opacity="0.07" stroke="#262626" stroke-opacity="0.45" '
        f'stroke-width="1" stroke-dasharray="4 3" clip-path="url(#bpwin)"/>')
    top_ = tail_patch(mirror=mir, dx=STRAP_DX)                   # the strap's end, in the seam's bound allowance
    gopen(m="A B")
    add(f'<path d="{tpb(top_)}" fill="#262626" fill-opacity="0.22" stroke="#262626" stroke-width="1.2" stroke-dasharray="3 2"/>')
    gclose()
(Ax, Ay), (Bx, By), (Dx, Dy), (Cx, Cy) = tail_patch(dx=STRAP_DX)
# exterior back seams: the strap seam along A-B (flat between the straps) and the top edge
_sm = f'stroke="{STITCH}" stroke-width="1.6" stroke-dasharray="7 4" fill="none" clip-path="url(#bpwin)"'
gopen(m="strapseam")
add(f'<polyline points="{" ".join(f"{bx(x_):.1f},{by(h_):.1f}" for x_, h_ in [(-6.2, PEAK_H + _FS * 6.2), (0.0, PEAK_H), (6.2, PEAK_H + _FS * 6.2)])}" {_sm}/>')
gclose()
gopen(m="topedge")
add(f'<line x1="{bx(-6):.1f}" y1="{by(TOP_SEAM):.1f}" x2="{bx(6):.1f}" y2="{by(TOP_SEAM):.1f}" {_sm}/>')
text(bx(6) + 10, by(TOP_SEAM) + 4, "exterior's top edge", size=11, fill=STITCH)
gclose()
gopen(m="strapseam")
text(bx(6) + 10, by(FOLD_EDGE_H) + 4, "strap seam", size=11, fill=STITCH)
gclose()
# lifter buckle tabs (G): a short webbing loop standing up out of the top edge, both ends tucked under its fold
for sg in (-1, 1):
    gopen(m="G")
    xa_, xb_ = sorted((sg * (LIFT_X - LIFT_W / 2), sg * (LIFT_X + LIFT_W / 2)))
    add(f'<rect x="{bx(xa_):.1f}" y="{by(TOP_SEAM + LIFT_UP):.1f}" width="{(xb_ - xa_) * DS:.1f}" height="{LIFT_UP * DS:.1f}" '
        f'fill="#262626" fill-opacity="0.22" stroke="#262626" stroke-width="1.4"/>')
    add(f'<rect x="{bx(xa_):.1f}" y="{by(TOP_SEAM):.1f}" width="{(xb_ - xa_) * DS:.1f}" height="{LIFT_TUCK * DS:.1f}" '
        f'fill="none" stroke="#262626" stroke-width="1.1" stroke-dasharray="3 2"/>')          # ends, under the fold
    gclose()
# grab handle ends (J) and back top-strap loops (K): out of the top edge the same way, ends tucked under its fold
for sg in (-1, 1):
    for xc_, w_, up_ in ((HANDLE_X, HANDLE_W, 0.45), (LOOP_X, HANDLE_W, LOOP_UP)):
        gopen(m="J" if xc_ == HANDLE_X else "K")
        xa_, xb_ = sorted((sg * (xc_ - w_ / 2), sg * (xc_ + w_ / 2)))
        add(f'<rect x="{bx(xa_):.1f}" y="{by(TOP_SEAM + up_):.1f}" width="{(xb_ - xa_) * DS:.1f}" height="{up_ * DS:.1f}" '
            f'fill="#262626" fill-opacity="0.22" stroke="#262626" stroke-width="1.4"/>')
        add(f'<rect x="{bx(xa_):.1f}" y="{by(TOP_SEAM):.1f}" width="{(xb_ - xa_) * DS:.1f}" height="{LIFT_TUCK * DS:.1f}" '
            f'fill="none" stroke="#262626" stroke-width="1.1" stroke-dasharray="3 2"/>')
        gclose()
_hy = TOP_SEAM + 0.45                                           # the handle's loop, arcing over between its ends
gopen(m="J")
add(f'<path d="M{bx(-HANDLE_X):.1f},{by(_hy):.1f} C{bx(-HANDLE_X):.1f},{by(_hy + 1.9):.1f} {bx(HANDLE_X):.1f},{by(_hy + 1.9):.1f} '
    f'{bx(HANDLE_X):.1f},{by(_hy):.1f}" fill="none" stroke="#262626" stroke-opacity="0.45" stroke-width="{HANDLE_W * DS:.1f}"/>')
gclose()
_gq, _gt = strap_pt(2.6)
text(bx(_gq[0] + STRAP_DX) + 4, by(_gq[1]), "strap", size=10, anchor="middle", fill=MUTED,
     rot=-math.degrees(math.atan2(_gt[1], _gt[0])))
# lettered marks (right side; the left mirrors)
marks = [("A", Ax, Ay, -0.45, -0.2), ("B", Bx, By, 0.42, 0.3),
         ("G", LIFT_X, TOP_SEAM + LIFT_UP / 2, 0.0, 1.0), ("J", HANDLE_X, TOP_SEAM + 0.2, -0.75, -0.75),
         ("K", LOOP_X, TOP_SEAM + LOOP_UP / 2, 0.85, 0.0)]
for nm, mx_, my_, ox_, oy_ in marks:
    gopen(m=nm)
    add(f'<circle cx="{bx(mx_):.1f}" cy="{by(my_):.1f}" r="3.2" fill="{INK}"/>')
    add(f'<circle cx="{bx(mx_ + ox_):.1f}" cy="{by(my_ + oy_):.1f}" r="8.5" fill="{PAPER}" stroke="{INK}" stroke-width="1"/>')
    text(bx(mx_ + ox_), by(my_ + oy_) + 4, nm, size=11, weight=700, anchor="middle")
    gclose()
X0, X1 = bx(-INNER_GAP / 2), bx(INNER_GAP / 2)                  # 4 in between inner corners
yd = by(Ay - 0.85)                                              # below the folds, clear of the tail boxes
for Xq in (X0, X1):
    add(f'<line x1="{Xq:.1f}" y1="{by(Ay) + 6:.1f}" x2="{Xq:.1f}" y2="{yd + 6:.1f}" stroke="{INK}" stroke-width="0.8"/>')
add(f'<line x1="{X0:.1f}" y1="{yd:.1f}" x2="{X1:.1f}" y2="{yd:.1f}" stroke="{INK}" stroke-width="1"/>')
for Xq, d_ in ((X0, 1), (X1, -1)):
    add(f'<path d="M{Xq:.1f},{yd:.1f} L{Xq + 8 * d_:.1f},{yd - 3.5:.1f} L{Xq + 8 * d_:.1f},{yd + 3.5:.1f} Z" fill="{INK}"/>')
add(f'<rect x="{bx(0) - 13:.1f}" y="{yd - 9:.1f}" width="26" height="16" fill="{ULTRA_F}"/>')
text(bx(0), yd + 4, frac(INNER_GAP), size=13, weight=600, anchor="middle")
for k in range(int(WB) + 1, int(WT)):                           # height ruler, left
    Yk = by(k)
    add(f'<line x1="{bx(-6) - 7:.1f}" y1="{Yk:.1f}" x2="{bx(-6):.1f}" y2="{Yk:.1f}" stroke="{MUTED}" stroke-width="1"/>')
    text(bx(-6) - 11, Yk + 4, f"[{k}]", size=10, anchor="end", fill=MUTED)
# lower window: the bottom of the back, where the hipbelt wings sew on
WB2, WT2 = -SA, 6.5
DY2 = by(WB) + 28
by2 = lambda h: DY2 + (WT2 - h) * DS
add('<defs><clipPath id="bpwin2"><rect x="{:.1f}" y="{:.1f}" width="{:.1f}" height="{:.1f}"/></clipPath></defs>'.format(
    bx(-6), by2(WT2), 12 * DS, (WT2 - WB2) * DS))
add(f'<rect x="{bx(-6):.1f}" y="{by2(WT2):.1f}" width="{12 * DS}" height="{(WT2 - WB2) * DS:.1f}" fill="{ULTRA_F}"/>')
add(f'<path d="M{bx(-6):.1f},{by2(WT2):.1f} L{bx(-6):.1f},{by2(WB2):.1f} L{bx(6):.1f},{by2(WB2):.1f} L{bx(6):.1f},{by2(WT2):.1f}" '
    f'fill="none" stroke="{ULTRA_E}" stroke-width="1.8"/>')
zz = " ".join(f"{bx(-6 + k * 0.5):.1f},{by2(WT2) + (3 if k % 2 else -3):.1f}" for k in range(25))
add(f'<polyline points="{zz}" fill="none" stroke="{MUTED}" stroke-width="1"/>')
add(f'<path d="M{bx(-5.5):.1f},{by2(WT2):.1f} L{bx(-5.5):.1f},{by2(0):.1f} L{bx(5.5):.1f},{by2(0):.1f} L{bx(5.5):.1f},{by2(WT2):.1f}" '
    f'fill="none" stroke="{STITCH}" stroke-width="1.4" stroke-dasharray="6 4"/>')
add(f'<line x1="{bx(0):.1f}" y1="{by2(WT2) - 8:.1f}" x2="{bx(0):.1f}" y2="{by2(WB2) + 8:.1f}" stroke="{MARK}" '
    f'stroke-width="1.2" stroke-dasharray="10 3 2 3"/>')
gopen(m="sleeves")
for sg in (-1, 1):
    x0_, x1_ = sorted((bx(sg * SLV_X0), bx(sg * SLV_X1)))
    add(f'<rect x="{x0_:.1f}" y="{by2(WT2) - 4:.1f}" width="{x1_ - x0_:.1f}" height="{by2(0) - by2(WT2) + 4:.1f}" fill="none" '
        f'stroke="{MUTED}" stroke-width="1" stroke-dasharray="3 3" clip-path="url(#bpwin2)"/>')
gclose()
_bh = (BELT_H1 - BELT_H0) * DS                                  # hipbelt, one piece, across the back and on past the edges
add(f'<rect x="{bx(-5.5):.1f}" y="{by2(BELT_H1):.1f}" width="{11 * DS:.1f}" height="{_bh:.1f}" '
    f'fill="#262626" fill-opacity="0.12" stroke="#262626" stroke-width="1.6"/>')
for sg in (-1, 1):
    x2_, x3_ = sorted((bx(sg * WID / 2), bx(sg * 6.6)))
    add(f'<rect x="{x2_:.1f}" y="{by2(BELT_H1):.1f}" width="{x3_ - x2_:.1f}" height="{_bh:.1f}" '
        f'fill="#262626" fill-opacity="0.07" stroke="#262626" stroke-opacity="0.45" stroke-width="1" stroke-dasharray="4 3" '
        f'clip-path="url(#bpwin2)"/>')
_fm2 = f'fill="none" stroke="{MARK}" stroke-width="1" stroke-dasharray="10 3 2 3" opacity="0.8" clip-path="url(#bpwin2)"'
_f0, _f1 = by2(BELT_H1 - FOAM_IN), by2(BELT_H0 + FOAM_IN)       # foam pads, for reference
add(f'<rect x="{bx(-FOAM_C):.1f}" y="{_f0:.1f}" width="{2 * FOAM_C * DS:.1f}" height="{_f1 - _f0:.1f}" {_fm2}/>')
for sg in (-1, 1):
    x0_, x1_ = sorted((bx(sg * (BELT_PIV + BELT_GAP / 2)), bx(sg * 7.0)))
    add(f'<rect x="{x0_:.1f}" y="{_f0:.1f}" width="{x1_ - x0_:.1f}" height="{_f1 - _f0:.1f}" {_fm2}/>')
_sw = f'stroke="{STITCH}" stroke-width="2.2" stroke-dasharray="7 4"'
gopen(m="H")
for sg in (-1, 1):                                              # attachment: pivot lines (H) and edge lines (L)
    add(f'<line x1="{bx(sg * BELT_PIV):.1f}" y1="{by2(BELT_H1):.1f}" x2="{bx(sg * BELT_PIV):.1f}" y2="{by2(BELT_H0):.1f}" {_sw}/>')
gclose()
gopen(m="L")
for h_ in (BELT_H0 + 0.125, BELT_H1 - 0.125):                 # along the edges, just inside them
    add(f'<line x1="{bx(-BELT_LH):.1f}" y1="{by2(h_):.1f}" x2="{bx(BELT_LH):.1f}" y2="{by2(h_):.1f}" {_sw}/>')
gclose()
add(f'<rect x="{bx(0) - 62:.1f}" y="{by2(3.0) - 16:.1f}" width="124" height="34" fill="#C6C8CB"/>')
text(bx(0), by2(3.0) - 3, "hipbelt, one piece", size=11, anchor="middle")
text(bx(0), by2(3.0) + 12, "center pad", size=10, anchor="middle", fill=MUTED)
for sg in (-1, 1):
    text(bx(sg * 4.75), by2(3.0) + 4, "wing", size=10, anchor="middle")
text(bx(6) + 10, by2(3.0) - 3, "the belt runs on 7 in past each", size=11, fill=MUTED)
text(bx(6) + 10, by2(3.0) + 12, "edge: 25 in end to end", size=11, fill=MUTED)
for k_, (hx, hy) in enumerate(((BELT_PIV, BELT_H0), (BELT_PIV, BELT_H1), (BELT_LH, BELT_H0 + 0.125), (BELT_LH, BELT_H1 - 0.125))):
    gopen(m="H" if k_ < 2 else "L")
    add(f'<circle cx="{bx(hx):.1f}" cy="{by2(hy):.1f}" r="3.2" fill="{INK}"/>')
    gclose()
for nm, mx_ in (("H", BELT_PIV + 0.55), ("L", BELT_LH - 0.5)):
    gopen(m=nm)
    add(f'<circle cx="{bx(mx_):.1f}" cy="{by2(0.5):.1f}" r="8.5" fill="{PAPER}" stroke="{INK}" stroke-width="1"/>')
    text(bx(mx_), by2(0.5) + 4, nm, size=11, weight=700, anchor="middle")
    gclose()
gopen(m="lumbarseam")
add(f'<line x1="{bx(-5.5):.1f}" y1="{by2(LUMB_H):.1f}" x2="{bx(5.5):.1f}" y2="{by2(LUMB_H):.1f}" stroke="{STITCH}" '
    f'stroke-width="1.6" stroke-dasharray="7 4"/>')                       # exterior's lumbar seam: Cordura below
text(bx(6) + 10, by2(LUMB_H) - 3, f"lumbar seam [{frac(LUMB_H)}];", size=11, fill=STITCH)
text(bx(6) + 10, by2(LUMB_H) + 12, "Cordura lumbar below", size=11, fill=STITCH)
gclose()
yd = by2(6.15)                                                  # between the pivot lines, and on to the edge
for Xq in (bx(-BELT_PIV), bx(BELT_PIV)):
    add(f'<line x1="{Xq:.1f}" y1="{by2(BELT_H1) - 4:.1f}" x2="{Xq:.1f}" y2="{yd - 6:.1f}" stroke="{INK}" stroke-width="0.8"/>')
for xa_, xb_, lab_, bw_ in ((-BELT_PIV, BELT_PIV, frac(2 * BELT_PIV), 40),):
    Xa, Xb = bx(xa_), bx(xb_)
    add(f'<line x1="{Xa:.1f}" y1="{yd:.1f}" x2="{Xb:.1f}" y2="{yd:.1f}" stroke="{INK}" stroke-width="1"/>')
    for Xq, d_ in ((Xa, 1), (Xb, -1)):
        add(f'<path d="M{Xq:.1f},{yd:.1f} L{Xq + 8 * d_:.1f},{yd - 3.5:.1f} L{Xq + 8 * d_:.1f},{yd + 3.5:.1f} Z" fill="{INK}"/>')
    add(f'<rect x="{(Xa + Xb) / 2 - bw_ / 2:.1f}" y="{yd - 9:.1f}" width="{bw_}" height="16" fill="{ULTRA_F}"/>')
    text((Xa + Xb) / 2, yd + 4, lab_, size=13, weight=600, anchor="middle")
for k in range(0, int(WT2) + 1):                                # height ruler, left
    Yk = by2(k)
    add(f'<line x1="{bx(-6) - 7:.1f}" y1="{Yk:.1f}" x2="{bx(-6):.1f}" y2="{Yk:.1f}" stroke="{MUTED}" stroke-width="1"/>')
    text(bx(-6) - 11, Yk + 4, f"[{k}]", size=10, anchor="end", fill=MUTED)
text(bx(0), by2(WB2) + 22, "center", size=11, anchor="middle", fill=MARK)
gopen(m="sleeves")
text(bx(SLV_X0) - 4, by2(WB2) + 22, "stay sleeve: 1 in webbing, inside", size=11, fill=MUTED)
gclose()
PLACE_BOTTOM = by2(WB2) + 22
gclose()
SECTIONS["placement"] = [round(bx(-6) - 60), round(DY0 - 20), round(bx(6) + 230 - (bx(-6) - 60)), round(PLACE_BOTTOM + 14 - (DY0 - 20))]

# coordinates table
prose(True)
TB = 760
q8 = lambda v: round(v * 8) / 8
_pt = lambda h: (frac(h + SA), f"[{frac(h)}]")
_span = lambda h0, h1: (f"{frac(h0 + SA)} to {frac(h1 + SA)}", f"[{frac(h0)}] to [{frac(h1)}]")
_TB0, _FR0 = BAND_H - SA, CORD_UP - SA                        # cut bottoms of the top band and the front
rows_b = [
    ("A", "strap in the strap seam, inner edge", frac(q8(Ax)), *_pt(q8(Ay))),
    ("B", "strap in the strap seam, outer edge", frac(q8(Bx)), *_pt(q8(By))),
    ("G", "lifter buckle tab, in the top edge", f"{frac(LIFT_X - LIFT_W / 2)} to {frac(LIFT_X + LIFT_W / 2)}",
     *_span(TOP_SEAM - LIFT_TUCK, TOP_SEAM)),
    ("J", "grab handle end, in the top edge", f"{frac(HANDLE_X - HANDLE_W / 2)} to {frac(HANDLE_X + HANDLE_W / 2)}",
     *_span(TOP_SEAM - LIFT_TUCK, TOP_SEAM)),
    ("K", "back top-strap loop, in the top edge", f"{frac(LOOP_X - HANDLE_W / 2)} to {frac(LOOP_X + HANDLE_W / 2)}",
     *_span(TOP_SEAM - LIFT_TUCK, TOP_SEAM)),
    ("H", "hipbelt pivot lines, on the lumbar", frac(BELT_PIV), *_span(BELT_H0, BELT_H1)),
    ("L", "hipbelt edge lines, on the lumbar", f"center to {frac(BELT_LH)}", f"{frac(BELT_H0 + SA)} and {frac(BELT_H1 + SA)}",
     f"[{frac(BELT_H0)}] and [{frac(BELT_H1)}]"),
    ("E", "door pocket, in the hinge seam", f"{frac(PKT_HW)} each side", "hangs from the seam",
     f"[{frac(ZT - PKT_H)}] to [{frac(ZT)}]"),
    ("M", "front top-strap loops, band seam", f"{frac(FLOOP_X)}, centered",
     f"{frac(BAND_H - SA - _TB0)} to {frac(BAND_H - _TB0)}", f"[{frac(BAND_H - SA)}] to [{frac(BAND_H)}]"),
    ("N", "axe shaft loops, band seam", f"{frac(AXS_X)} each side, centered",
     f"{frac(BAND_H - SA - _TB0)} to {frac(BAND_H - _TB0)}", f"[{frac(BAND_H - SA)}] to [{frac(BAND_H)}]"),
    ("P", "axe loop ends, Cordura seam", "ends 1 in apart", frac(CORD_UP - _FR0), f"[{frac(CORD_UP)}]"),
    ("S", "snowshoe strap tabs, back seam", f"ends {frac(SS_SPLIT)} above and below", f"{frac(SS_H[0] + SA)} and {frac(SS_H[1] + SA)}",
     f"[{frac(SS_H[0])}] and [{frac(SS_H[1])}]"),
    ("T", "snowshoe daisy chains, on bases", f"front corner back ~{frac(SSD_L)}",
     f"{frac(SS_H[0] - SSD_DROP + SA)} and {frac(SS_H[1] - SSD_DROP + SA)}",
     f"[{frac(SS_H[0] - SSD_DROP)}] and [{frac(SS_H[1] - SSD_DROP)}]"),
    ("", "daisy chain bases, sides", "corner seam to corner seam", f"{frac(SS_H[0] + SA)} and {frac(SS_H[1] + SA)}",
     f"[{frac(SS_H[0])}] and [{frac(SS_H[1])}]"),
    ("", "belly band, inside the front", "corner seam to corner seam", frac(BELLY_H - _FR0), f"[{frac(BELLY_H)}]"),
    ("", "stay sleeve edges", "2 1/2 and 3 1/2", f"cut edge to {frac(SLV_TOP + SA)}", f"bottom seam to [{frac(SLV_TOP)}]"),
    ("", "exterior top edge, folded", "full width", *_pt(TOP_SEAM)),
    ("", "exterior strap seam", "along A-B to a center peak", f"{frac(q8(FOLD_EDGE_H) + SA)} to {frac(q8(PEAK_H) + SA)}",
     f"[{frac(q8(FOLD_EDGE_H))}] at edges, [{frac(q8(PEAK_H))}] at center"),
    ("", "exterior lumbar seam", "full width", *_pt(LUMB_H)),
    ("", "band seam, front and sides", "all the way around", "1/2 on each", f"[{frac(BAND_H)}]"),
]
cols_b = [("", 0), ("Mark", 34), ("Across, from center", 270), ("Up, from cut bottom", 450), ("[Pack height]", 620)]
ty_b = YB + 74
for nm, dx_ in cols_b:
    text(TB + dx_, ty_b, nm, size=12, weight=700, fill=MUTED)
add(f'<line x1="{TB}" y1="{ty_b + 8}" x2="{W - 60}" y2="{ty_b + 8}" stroke="#D9D4CC" stroke-width="1"/>')
for i, (nm, what, across, up_, ph_) in enumerate(rows_b):
    yy = ty_b + 32 + i * 27
    if nm:
        add(f'<circle cx="{TB + 9}" cy="{yy - 4.5}" r="8.5" fill="{PAPER}" stroke="{INK}" stroke-width="1"/>')
        text(TB + 9, yy, nm, size=11, weight=700, anchor="middle")
    text(TB + 34, yy, what, size=13)
    text(TB + 270, yy, across, size=13)
    text(TB + 450, yy, up_, size=13)
    text(TB + 620, yy, ph_, size=13)
yy = ty_b + 32 + len(rows_b) * 27 - 8
add(f'<line x1="{TB}" y1="{yy - 10}" x2="{W - 60}" y2="{yy - 10}" stroke="#D9D4CC" stroke-width="1"/>')
notes_b = [
    "Mark the center line first. Every mark repeats on the other side of it.",
    "A-B is where each strap rises from the back; their inner ends sit 4 in apart, as on the Long Haul. The "
    "exterior's strap seam runs along A-B, two straight slopes meeting at a peak at the center, and each strap's "
    "end sandwiches into it: 1/2 in of strap lies in the seam allowance between the upper and main backs, the seam "
    "sews through it, and the allowance, strap end and all, is bound with 1 in webbing and topstitched down. "
    "The strap pulls on both rows in shear, not peel. Its foam stops 1/2 in short of the seam line.",
    "G: each load lifter buckle hangs on a short loop of 16 mm webbing standing up out of the exterior's top edge "
    "[23], right over its stay. Both ends of the loop tuck 1/2 in under the edge's fold and both rows of the top "
    "seam catch them, as on the SWD reference: no box. The lifter itself is the strap's daisy-chain webbing, "
    "carried up through the buckle and back down.",
    "J and K: the grab handle's two ends and each back top-strap loop come out of the top edge the same way, "
    "their ends tucked 1/2 in under its fold and caught by both rows.",
    "Nothing is sewn to the interior back except in a seam: every strap, tab and loop is caught in one of the "
    "exterior's seams, and the hipbelt sews to the exterior's lumbar panel.",
    "H and L: the hipbelt is one piece and sews onto the exterior's Cordura lumbar panel only, never through the "
    "interior back: along a vertical line just outside each stay (H), in the gap between its foam pads, so the wings "
    "pivot there, beside the stays; and along its top and bottom edges across the middle (L). Nothing stitches "
    "through foam, and past H the belt is free, so it doesn't try to wrap the back around you.",
    "The exterior's strap seam and lumbar seam are its own seams: neither stitches through the interior back.",
    "Back corner seams: the side panel and, above the band seam, the top band, the exterior back and the interior "
    "back sew together here. "
    "Each seam catches the snowshoe straps' tabs (S) and the back ends of the daisy chains' bases, laid on the side "
    "panel so they come out pointing forward, and at the bottom the lower shoulder strap webbing and its wedge, laid on the exterior so they come "
    "out on the harness side.",
    f"M and N: the front top-strap loops (M), directly above the zip ends, and the two axe shaft loops (N), side by "
    f"side at center, come up out of the band seam [{frac(BAND_H)}]. Each is a short loop of 16 mm webbing standing "
    f"{frac(SEAM_LOOP_UP)} in above the seam, its ends in the allowance (dashed), caught by the seam. A shock-cord "
    "loop larks-heads onto one axe loop, crosses the shaft and hooks onto the other. P: the axe loop's ends pass "
    "into the Cordura seam 1 in apart.",
    "S and T: each snowshoe strap's tab (S) is a loop whose two ends go into the back corner seam, one just above "
    "and one just below its base's end, so the seam never stacks them. Its daisy chain (T) sews taut onto the front "
    "end of a base of 16 mm webbing that runs across the side panel (dash-dot), its back end caught in the back "
    "corner seam between the tab's ends. The upper base ends in the front corner seam. Nothing sews a daisy chain or its "
    "base to the panel between the seams.",
    f"Belly band: the lower base doesn't stop at the front corner. It passes through the front corner seam, runs "
    f"across the inside of the front at [{frac(BELLY_H)}], over the door opening, through the other front corner "
    "seam and on as the other side's lower base: one piece of webbing from back corner seam to back corner seam, "
    "caught by each corner seam it passes. How the front corner seams press where it passes is decided at the "
    "machine: toward the front center gives the webbing a single bend but lays the allowance over the zip tape's "
    "edge; or clip the allowance above and below the band and press only that stretch toward the front.",
]
yy += 16
for n_ in notes_b:
    lines_ = textwrap.wrap(n_, 104)
    add(f'<circle cx="{TB + 4}" cy="{yy - 5}" r="2.5" fill="{MUTED}"/>')
    for i, ln in enumerate(lines_):
        text(TB + 16, yy + i * 19, ln, size=14)
    yy += 19 * len(lines_) + 10
ROWB_H = round(max(PLACE_BOTTOM, yy) - YB + 60)
prose(False)

# ============================== U-ZIP GEOMETRY ========================================
Y2 = YB + ROWB_H
prose(True)
add(f'<line x1="60" y1="{Y2 - 34}" x2="{W - 60}" y2="{Y2 - 34}" stroke="#D9D4CC" stroke-width="1.5"/>')
text(60, Y2, "FRONT ZIP GEOMETRY", size=16, weight=700)
text(60, Y2 + 22, "Everything is measured off the zip line, the centerline of the teeth.", size=13, fill=MUTED)
prose(False)
gopen(section="zip")
GS = 22
gp = Piece(150, Y2 + 70, 2 * (ZX + FLARE + FLAP + FLAP_HEM) + 2, (ZT + 1) - (ZB - FLARE - FLAP - FLAP_HEM - 0.5), GS)
gcx = gp.w / 2
gh = lambda h: h - (ZB - FLARE - FLAP - FLAP_HEM - 0.5)
layers = [  # (offset, door flare, color, width, dash, label)
    (FLAP + FLAP_HEM, FLARE, ULTRA_E, 1.6, None, "storm flap cut edge, 1 5/8 past the door's zip line"),
    (FLAP, FLARE, ULTRA_E, 1.2, "10 3 2 3", "storm flap's hemmed edge, 7/8 past"),
    (ZFOLD, 0.0, "#2E7D4F", 1.6, "4 3", "front's folded edge, 3/8 back from its cut edge"),
    (0.0, 0.0, STITCH, 2.6, "7 4", "zip line: the front's cut edge, centered on the teeth"),
    (0.0, FLARE, "#3A6EA5", 1.6, None, "door's cut edge, on its zip line, flaring 3/8"),
    (-ZFOLD, FLARE, "#3A6EA5", 1.6, "4 3", "door's folded edge, 3/8 back"),
]
for off, fl, col, wdt, dash, lab in layers:
    d = pts_path(gp, gcx, gh, u_pts(ZX + off, ZR + off, ZT, flare=fl))
    dd = f' stroke-dasharray="{dash}"' if dash else ""
    add(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{wdt}"{dd}/>')
gp.line(gcx - ZX - FLAP - FLAP_HEM - 0.4, gh(ZT), gcx + ZX + FLAP + FLAP_HEM + 0.4, gh(ZT), color=STITCH, w=1.4, dash="7 4")
X, Y = gp.m(gcx + ZX + FLAP + FLAP_HEM + 0.5, gh(ZT))
text(X + 4, Y + 4, f"hinge seam [{frac(ZT)}]: door joins the opening", size=12, fill=STITCH)
# the six layer lines run within 3/16 in of each other along the legs, too close to label at this scale: a window on
# the right leg, drawn 3x beside the U, where each line gets its own dot, level with its label
LX = gp.ox + gp.w * GS + 110
DM = 3 * GS                                                     # detail scale, px per inch
DU0, DU1, DH0, DH1 = -0.45, 2.05, 12.35, 15.35                  # window: across from the zip line; pack heights
wx0, wy0 = gp.m(gcx + ZX + DU0, gh(DH1))
wx1, wy1 = gp.m(gcx + ZX + DU1, gh(DH0))
add(f'<rect x="{wx0:.1f}" y="{wy0:.1f}" width="{wx1 - wx0:.1f}" height="{wy1 - wy0:.1f}" fill="none" stroke="{INK}" '
    f'stroke-width="1"/>')
DX0 = wx1 + 22
DY0 = (wy0 + wy1) / 2 - (DH1 - DH0) * DM / 2
DW, DHt = (DU1 - DU0) * DM, (DH1 - DH0) * DM
dmx = lambda u: DX0 + (u - DU0) * DM
dmy = lambda h: DY0 + (DH1 - h) * DM
for Xa, Ya, Xb, Yb_ in ((wx1, wy0, DX0, DY0), (wx1, wy1, DX0, DY0 + DHt)):     # the window opens out to the detail
    add(f'<line x1="{Xa:.1f}" y1="{Ya:.1f}" x2="{Xb:.1f}" y2="{Yb_:.1f}" stroke="{MUTED}" stroke-width="0.8"/>')
add('<defs><clipPath id="zipdet"><rect x="{:.1f}" y="{:.1f}" width="{:.1f}" height="{:.1f}"/></clipPath></defs>'.format(
    DX0, DY0, DW, DHt))
add(f'<rect x="{DX0:.1f}" y="{DY0:.1f}" width="{DW:.1f}" height="{DHt:.1f}" fill="#FFFFFF" stroke="{INK}" stroke-width="1"/>')
_hs = [DH0 + (DH1 - DH0) * k / 24 for k in range(25)]
for off, fl, col, wdt, dash, lab in layers:
    d = "M" + " L".join(f"{dmx(off + fl * flare_at(h)):.1f},{dmy(h):.1f}" for h in _hs)
    dd = f' stroke-dasharray="{dash * 1}"' if dash else ""
    add(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{wdt * 1.3:.1f}"{dd} clip-path="url(#zipdet)"/>')
text(DX0 + DW / 2, DY0 + DHt + 16, f"detail, 3x: [{frac(DH0)}] to [{frac(DH1)}]", size=11, anchor="middle", fill=MUTED)
_sub = ["1 5/8 past the door's zip line", "7/8 past", "3/8 back from its cut edge",
        "the front's cut edge, centered on the teeth", "on its zip line, flaring 3/8", "3/8 back"]
_nm = ["storm flap cut edge", "storm flap's hemmed edge", "front's folded edge", "zip line", "door's cut edge",
       "door's folded edge"]
LBX = DX0 + DW + 14
for i, (off, fl, col, wdt, dash, lab) in enumerate(layers):     # outermost line's dot highest, so no leaders cross
    h_ = DH1 - (DH1 - DH0) * (i + 0.6) / len(layers)
    ax, ay = dmx(off + fl * flare_at(h_)), dmy(h_)
    add(f'<line x1="{ax:.1f}" y1="{ay:.1f}" x2="{LBX - 4:.1f}" y2="{ay:.1f}" stroke="{col}" stroke-width="1"/>')
    add(f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="3.2" fill="{col}" stroke="#FFFFFF" stroke-width="1"/>')
    text(LBX, ay + 1, _nm[i], size=13, fill=col, weight=600 if off == 0 and not fl else 400)
    text(LBX, ay + 15, _sub[i], size=11, fill=MUTED)
# key dimensions of the zip line
X0, Yb = gp.m(gcx - ZX, gh(ZB) - 0.9)
X1, _ = gp.m(gcx + ZX, gh(ZB) - 0.9)
add(f'<line x1="{X0:.1f}" y1="{Yb + 18:.1f}" x2="{X1:.1f}" y2="{Yb + 18:.1f}" stroke="{INK}" stroke-width="1"/>')
for Xq in (X0, X1):
    add(f'<line x1="{Xq:.1f}" y1="{Yb + 12:.1f}" x2="{Xq:.1f}" y2="{Yb + 24:.1f}" stroke="{INK}" stroke-width="1"/>')
text((X0 + X1) / 2, Yb + 38, "9 in between zip lines", size=13, anchor="middle")
Xl, Ytop = gp.m(gcx - ZX - FLARE - FLAP - FLAP_HEM - 1.0, gh(ZT))
_, Ybot = gp.m(0, gh(ZB))
add(f'<line x1="{Xl:.1f}" y1="{Ytop:.1f}" x2="{Xl:.1f}" y2="{Ybot:.1f}" stroke="{INK}" stroke-width="1"/>')
for Yq in (Ytop, Ybot):
    add(f'<line x1="{Xl - 6:.1f}" y1="{Yq:.1f}" x2="{Xl + 6:.1f}" y2="{Yq:.1f}" stroke="{INK}" stroke-width="1"/>')
text(Xl - 10, (Ytop + Ybot) / 2, f"{frac(ZT - ZB)} in: zip from [{frac(ZB)}] to [{frac(ZT)}]", size=13, anchor="middle", rot=-90)
Xr, Yr = gp.m(gcx + ZR * 0.7071, gh(ZC - ZR * 0.7071))
text((X0 + X1) / 2, Yb + 64, "bottom: one half-circle, 4 1/2 radius", size=12, fill=STITCH, anchor="middle")
text((X0 + X1) / 2, Yb + 80, "on the zip line, no straight run", size=12, fill=STITCH, anchor="middle")
gclose()
SECTIONS["zip"] = [100, round(Y2 + 50), 880, round(Yb + 96 - (Y2 + 50))]
prose(True)
_yn = DY0 + DHt + 46
for k_, t_ in enumerate([
        "Bottom of the U sits 2 in above the Cordura seam.",
        "Front zip: a finished #10 molded-tooth zip, 36 in,",
        "closed-end, two locking sliders set head to head.",
        "Zip edges: door and front are cut on the zip line and",
        "fold 3/8 under onto the tape, about 3/16 clear of the",
        "teeth; the flap's inner edge tucks under the door's",
        "fold. Clip the front's fold around the curve; notch",
        "the door's.",
        f"The door's curve is {frac(round(math.pi * FLARE * 8) / 8)} in longer than the opening's.",
        "Spread it evenly between the notches; it lifts",
        "the zip on edge and the door proud.",
        "The flap's top ends tack down over the zip's ends."]):
    text(LX, _yn + 10 + k_ * 20, t_, size=13, fill=MUTED)

# ============================== CUT LIST ================================================
prose(True)
TX = 960
text(TX, Y2, "CUT LIST", size=16, weight=700)
cols = [("Piece", 0), ("Fabric", 110), ("Qty", 228), ("Cut, W x H", 266), ("Finished", 386), ("Notes", 520)]
ty = Y2 + 34
for name, dx in cols:
    text(TX + dx, ty, name, size=12, weight=700, fill=MUTED)
add(f'<line x1="{TX}" y1="{ty + 8}" x2="{W - 60}" y2="{ty + 8}" stroke="#D9D4CC" stroke-width="1"/>')
rows = [
    ("Inner back", "Ultra 200X", "1", f"12 x {frac(PH)}", "11 x 32", "stay sleeves inside; nothing box-stitched"),
    ("Upper back", "Ultra 200X", "1", f"12 x {frac(_up_h1 - _up_h0)}",
     f"11 x {frac(TOP_SEAM - PEAK_H)}-{frac(TOP_SEAM - FOLD_EDGE_H)}", "exterior; top edge folds 1/2 under"),
    ("Main back", "Ultra 200X", "1", f"12 x {frac(_mn_h1 - _mn_h0)}",
     f"11 x {frac(FOLD_EDGE_H - LUMB_H)}-{frac(PEAK_H - LUMB_H)}", "exterior; strap seam bound with webbing"),
    ("Lumbar", "1000D Cordura", "1", f"12 x {frac(LUMB_H + 2 * SA)}", f"11 x {frac(LUMB_H)}",
     "exterior; the hipbelt sews onto it"),
    ("Back foam", "3-6 mm foam", "1", f"{frac(FOAM_BW)} x {frac(FOAM_BH)}", "same", "permanent; loose between the layers"),
    ("Top band", "Ultra 200X", "1", f"{frac(WW + 2 * SA)} x {frac(TBH)}", f"8 + 11 + 8 x {frac(FIN_H - BAND_H)}",
     f"front corners fold; band seam [{frac(BAND_H)}]"),
    ("Front", "Ultra 200X", "1", f"{frac(WID + 2 * SA)} x {frac(FRH)}", f"11 x {frac(BAND_H - CORD_UP)}", "U opening; on the Cordura"),
    ("Side", "Ultra 200X", "2", f"{frac(DEP + 2 * SA)} x {frac(SDH)}", f"8 x {frac(BAND_H)}", "front corner seams; mirror the marks"),
    ("Door", "Ultra 200X", "1", f"{frac(DW)} x {frac(DH)}", "zip lines 9-9 3/4", f"cut on the zip line; hinge at [{frac(ZT)}]"),
    ("Storm flap", "Ultra 200X", "1", f"{frac(FW)} x {frac(FLH)}", "laps 7/8", "1/2 hem holds the magnet; tack ends"),
    ("Magnet patch", "Ultra 200X", "1", "1 1/4 circle", "same", "inside the front at [3], over its magnet"),
    ("Roll-top sleeve", "Ultra 200X", "2", f"{frac(SLV_CUT[0])} x {frac(SLV_CUT[1])}", f"{frac(SLV_FIN[0])} x {frac(SLV_FIN[1])}",
     "inside the top edge; 1/2 in Rigilene"),
    ("Bottom", "1000D Cordura", "1", "12 x 11", "11 x 8 + 2 up", "fold at the front bottom edge"),
    ("Shoulder strap", "UltraGrid", "2", "S, see piece", f"3-2 x ~{frac(round(STRAP_LEN * 4) / 4)}", "end 1/2 into the strap seam; 18 straight"),
    ("Strap backing", "stretch woven", "2", "S, see piece", "same", "next to you; reverse one"),
    ("Strap pad", "1/2 foam", "2", "inner line", f"tapered, ~{frac(round((STRAP_LEN - 1.0) * 4) / 4)}", "closed-cell; reverse one"),
    ("Door pocket", "Ultra 200X", "1", f"{frac(PKW)} x {frac(PKH)}", f"{frac(2 * PKT_HW)} x {frac(PKT_H)}, 2 layers",
     "top fold in the hinge seam; 6 in zip"),
    ("Hipbelt", "UltraGrid", "1", f"{frac(2 * BELT_TIP + 2 * SA)} x 5", f"{frac(2 * BELT_TIP)} x 4 to 3",
     "one piece; 7 past each edge"),
    ("Belt lining", "stretch woven", "1", "as hipbelt", "same", "next to you"),
    ("Belt center pad", "1/2 foam", "1", "inner line", f"{frac(2 * FOAM_C)} x {frac(4 - 2 * FOAM_IN)}", "covers both stays"),
    ("Belt wing pad", "1/2 foam", "2", "inner line", f"{frac(FOAM_WL)} x {frac(4 - 2 * FOAM_IN)}-{frac(WING_HF - 2 * FOAM_IN)}",
     f"{frac(BELT_GAP)} in gaps at the pivots"),
    ("Strap wedge", "Ultra 200X", "2", f"{frac(WG_CW)} x {frac(WG_CH)}", f"{frac(WG_L)} x {frac(WG_W0)}, folded",
     "over the lower strap webbing; 45\u00b0 into the corner seam"),
    ("Strap backer", "UltraGrid", "2", f"{frac(BK_L)} x {frac(BK_W)}", f"{frac(BK_L)} x {frac(BK_W / 2)}, folded",
     "behind the wedge's end, on the side panel"),
]
for i, r in enumerate(rows):
    yy = ty + 30 + i * 24
    for (name, dx), val in zip(cols, r):
        text(TX + dx, yy, val, size=13, weight=600 if dx == 0 else 400)
yy = ty + 30 + len(rows) * 24 + 6
add(f'<line x1="{TX}" y1="{yy - 14}" x2="{W - 60}" y2="{yy - 14}" stroke="#D9D4CC" stroke-width="1"/>')
text(TX, yy + 8, "Ultra 200X (black), 56 in wide: 1 1/2 yd. UltraGrid (Dark Chili), 55-59 in: 2 ft, strap and belt shells.", size=13)
text(TX, yy + 30, f"Cordura (brick red): 12 x {frac(11 + LUMB_H + 2 * SA)}.  Stretch woven (nylon with elastane): 3/4 yd for backings and lining.", size=13)
text(TX, yy + 52, "Finished body: 11 x 8 (38 in around) x 32 in to the top edge, unrolled.", size=13, fill=MUTED)
prose(False)
ROW_IDS = ["inner_back", "upper_back", "main_back", "lumbar", "back_foam", "top_band", "front", "side", "door", "storm_flap",
           "magnet_patch", "roll_sleeve", "bottom", "strap", "strap_backing", "strap_pad", "door_pocket", "hipbelt",
           "belt_lining", "belt_center_pad", "belt_wing_pad", "wedge", "strap_backer"]
assert len(ROW_IDS) == len(rows)

# ============================== CUT LAYOUT ================================================
# Every cut outline drawn above, placed on each cloth to check the yardage. Fabric coordinates: u along the length
# (left to right, the grain), v across the width (selvages top and bottom). Pieces sit ~1/8 in apart.
from svgpathtools import parse_path as _parse_path
from shapely.geometry import Polygon as _Poly, Point as _Pt
from shapely import affinity as _aff
from shapely.ops import polylabel as _polylabel

_CUT_NAMES = ["inner_back", "side", "front", "side_r", "top_band", "door", "storm_flap", "strap", "bottom", "door_pocket", "hipbelt", "wedge", "backer",
              "upper_back", "main_back", "lumbar", "sleeve"]


def _cut_poly(ox, oy, s, h, d, n=24):
    rings = []
    for sub in _parse_path(d).continuous_subpaths():
        pts = []
        for seg in sub:
            k = 1 if type(seg).__name__ == "Line" else n
            pts += [((z.real - ox) / s, h - (z.imag - oy) / s) for z in (seg.point(i / k) for i in range(k))]
        rings.append(_Poly(pts).buffer(0))
    rings.sort(key=lambda r: -r.area)
    out = rings[0]
    for r in rings[1:]:
        out = out.difference(r)
    return out


assert len(CUTS) == len(_CUT_NAMES), "a cut outline was added or removed; update _CUT_NAMES"
_PIECES = {n_: _cut_poly(*c_) for n_, c_ in zip(_CUT_NAMES, CUTS)}
_PIECES["magnet"] = _Pt(0, 0).buffer(MPD / 2, 32)


def _place(name, u0, v0, rot=0, mirror=False):
    q = _PIECES[name]
    if mirror:
        q = _aff.scale(q, -1, 1, origin=(0, 0))
    q = _aff.affine_transform(q, [0, 1, 1, 0, 0, 0])          # the piece's "up" runs along the length
    if rot:
        q = _aff.rotate(q, rot, origin=(0, 0))
    bx0, by0, _, _ = q.bounds
    return _aff.translate(q, u0 - bx0, v0 - by0)


_g = 0.125                                                     # gap
_UB = 33.0                                                     # where the inner back's length ends, rounded up
_BASE = [                                                      # label, piece, u, v, rotation, reversed
    ("inner back", "inner_back", 0, 0, 0, False),
    ("side", "side", 0, 12 + _g, 0, False),
    ("front", "front", 0, 21.25, 0, False),
    ("door pocket", "door_pocket", 7.5, 23.5, 0, False),        # in the front's U opening
    ("magnet", "magnet", 3.9, 26.625, 0, False),
    ("side", "side_r", 0, 33.375, 0, False),
    ("storm flap", "storm_flap", 0, 42.5, 0, False),
    ("wedge", "wedge", 5.2, 45.5, 0, False),                    # in the storm flap's U
    ("wedge", "wedge", 10.0, 45.5, 0, False),
    ("top band", "top_band", 23 + _g, 12 + _g, 0, False),
    ("main back", "main_back", 17.875, 42.5, 0, False),
]
LAYOUTS = [
    ("ULTRA 200X", "56 in wide: 1 1/2 yd", 56, 54, ULTRA_F, ULTRA_E, _BASE + [
        ("door", "door", _UB, 0, 0, False),
        ("upper back", "upper_back", 34 + _g, 12 + _g, 0, False),
        ("roll-top sleeve, turned", "sleeve", 33.98, 42.5, 90, False),
        ("roll-top sleeve, turned", "sleeve", 33.98, 45.125, 90, False)]),
    ("ULTRAGRID", "55-59 in wide: 2 ft, by the foot", 55, 24, GRID_F, GRID_E, [
        ("shoulder strap", "strap", 0, 0, 0, False),
        ("shoulder strap, reversed", "strap", 0, 6.5, 0, True),
        ("hipbelt", "hipbelt", 0, 13.0, 0, False),
        ("strap backer", "backer", 6.0, 14.0, 90, False),
        ("strap backer", "backer", 6.0, 16.5, 90, False)]),
    ("STRETCH WOVEN", "any width over 18 in: 3/4 yd", 56, 27, "#DCE8DE", "#4E6B55", [
        ("strap backing", "strap", 0, 0, 0, False),
        ("strap backing, reversed", "strap", 0, 6.5, 0, True),
        ("belt lining, turned", "hipbelt", 0, 13.0, 90, False)]),
    ("1000D CORDURA", f"a 12 x {frac(11 + LUMB_H + 2 * SA)} piece", 12, 11 + LUMB_H + 2 * SA, CORD_F, CORD_E, [
        ("bottom", "bottom", 0, 0, 0, False),
        ("lumbar", "lumbar", 11, 0, 0, False)]),
    ("210D PACK CLOTH, PROTOTYPE", "56-60 in wide: 1 3/4 yd, every piece", 56, 63, "#ECE4D4", "#7A6A4F", _BASE + [
        ("shoulder strap", "strap", 34 + _g, 0, 0, False),
        ("shoulder strap, reversed", "strap", 34 + _g, 6.5, 0, True),
        ("strap backing", "strap", 34 + _g, 13.0, 0, False),
        ("strap backing, reversed", "strap", 34 + _g, 19.5, 0, True),
        ("door", "door", 34 + _g, 26.0, 0, False),
        ("bottom", "bottom", 34.25, 36.0, 0, False),
        ("upper back", "upper_back", 45.5, 36.0, 0, False),
        ("lumbar, turned", "lumbar", 40.5, 48.125, 90, False),
        ("hipbelt", "hipbelt", 54.5, 0, 0, False),
        ("belt lining", "hipbelt", 54.5, 26.25, 0, False),
        ("roll-top sleeve", "sleeve", 59.625, 0, 0, False),
        ("roll-top sleeve", "sleeve", 59.625, 20 + _g, 0, False),
        ("strap backer", "backer", 59.625, 42.5, 90, False),
        ("strap backer", "backer", 59.625, 45.0, 90, False)]),
]

LS = 8.5                                                       # px per inch in the layout
LAY_Y = Y2 + 712
prose(True)
add(f'<line x1="60" y1="{LAY_Y - 34}" x2="{W - 60}" y2="{LAY_Y - 34}" stroke="#D9D4CC" stroke-width="1.5"/>')
text(60, LAY_Y, "CUT LAYOUT", size=16, weight=700)
text(60, LAY_Y + 24, "Every piece above, placed on its cloth to check the yardage; drawn smaller than the pieces. The length runs "
     "left to right, selvages top and bottom, and each piece's grain runs with the length unless marked turned.", size=13, fill=MUTED)
text(60, LAY_Y + 44, "Reversed pieces are mirror images, for the face side. Pieces sit about 1/8 in apart.", size=13, fill=MUTED)
prose(False)
_lx = 100
_ly = LAY_Y + 130
_lay_id = lambda lb: {"inner back": "inner_back", "upper back": "upper_back", "main back": "main_back", "top band": "top_band",
                      "storm flap": "storm_flap", "magnet": "magnet_patch", "roll-top sleeve": "roll_sleeve",
                      "shoulder strap": "strap", "strap backing": "strap_backing", "belt lining": "belt_lining",
                      "door pocket": "door_pocket", "strap backer": "strap_backer"}.get(lb.split(", ")[0], lb.split(", ")[0])
_lay_box = {}                                                  # interactive: each set's extent
gopen(section="layout-final")
for title_, sub_, wid_, buy_, fill_, edge_, items_ in LAYOUTS:
    _set = "layout-proto" if title_.startswith("210D") else "layout-final"
    if _set == "layout-proto":
        gclose()
        gopen(section="layout-proto")
    placed_ = [(lb_, _place(nm_, u_, v_, r_, m_)) for lb_, nm_, u_, v_, r_, m_ in items_]
    used_ = max(q_.bounds[2] for _, q_ in placed_)
    for i_, (la_, qa_) in enumerate(placed_):                   # keep the layout honest as the pieces change
        if qa_.bounds[1] < -1e-6 or qa_.bounds[3] > wid_ + 1e-6 or qa_.bounds[2] > buy_ + 1e-6:
            print(f"cut layout {title_}: {la_} runs off the cloth")
        for lb2_, qb_ in placed_[i_ + 1:]:
            if qa_.intersection(qb_).area > 1e-3:
                print(f"cut layout {title_}: {la_} overlaps {lb2_}")
    if title_ == "1000D CORDURA":                              # under the UltraGrid
        fx0, fy0 = _grid_x, _ly + 55 * LS + 120
    else:
        fx0, fy0 = _lx, _ly
    if title_ == "ULTRAGRID":
        _grid_x = _lx
    _b = _lay_box.setdefault(_set, [1e9, 1e9, -1e9, -1e9])
    _b[:] = [min(_b[0], fx0 - 40), min(_b[1], fy0 - 70), max(_b[2], fx0 + buy_ * LS + 12), max(_b[3], fy0 + wid_ * LS + 34)]
    text(fx0, fy0 - 52, title_, size=13, weight=700)
    text(fx0, fy0 - 34, sub_, size=12, fill=MUTED)
    text(fx0, fy0 - 18, f"pieces use {frac(used_)} in of the length", size=12, fill=MUTED)
    add(f'<rect x="{fx0}" y="{fy0}" width="{buy_ * LS:.1f}" height="{wid_ * LS:.1f}" fill="#FFFFFF" stroke="#B9B3AA" '
        f'stroke-width="1.2"/>')
    for k_, yd_ in enumerate(("1/2 yd", "1 yd", "1 1/2 yd", "2 yd")):    # half-yard marks along the bottom
        uu_ = 18 * (k_ + 1)
        if uu_ > buy_ + 1e-6:
            break
        X_ = fx0 + uu_ * LS
        add(f'<line x1="{X_:.1f}" y1="{fy0 + wid_ * LS:.1f}" x2="{X_:.1f}" y2="{fy0 + wid_ * LS + 8:.1f}" stroke="{MUTED}" '
            f'stroke-width="1"/>')
        text(X_, fy0 + wid_ * LS + 22, yd_, size=11, anchor="middle", fill=MUTED)
    xx_ = fx0 - 12                                             # width, on the left
    add(f'<line x1="{xx_}" y1="{fy0}" x2="{xx_}" y2="{fy0 + wid_ * LS:.1f}" stroke="{INK}" stroke-width="1"/>')
    for Y_ in (fy0, fy0 + wid_ * LS):
        add(f'<line x1="{xx_ - 5}" y1="{Y_:.1f}" x2="{xx_ + 5}" y2="{Y_:.1f}" stroke="{INK}" stroke-width="1"/>')
    text(xx_ - 6, fy0 + wid_ * LS / 2, f"{wid_} in", size=12, anchor="middle", rot=-90)
    for lb_, q_ in placed_:
        d_ = ""
        for ring_ in [q_.exterior] + list(q_.interiors):
            d_ += "M" + " L".join(f"{fx0 + a_ * LS:.1f},{fy0 + b_ * LS:.1f}" for a_, b_ in ring_.coords) + " Z "
        gopen(p=_lay_id(lb_))
        add(f'<path d="{d_}" fill="{fill_}" stroke="{edge_}" stroke-width="1.2" fill-rule="evenodd"/>')
        gclose()
    for lb_, q_ in placed_:
        gopen(p=_lay_id(lb_))
        if lb_ == "magnet":                                    # too small to hold its name: label it in the opening
            c_ = q_.centroid
            text(fx0 + c_.x * LS, fy0 + (c_.y - 1.1) * LS, "magnet", size=8, anchor="middle", fill=edge_)
            text(fx0 + c_.x * LS, fy0 + (c_.y + 1.9) * LS, "patch", size=8, anchor="middle", fill=edge_)
            gclose()
            continue
        if lb_ == "strap backer":                              # too small too: one label under the pair
            if lb_ == [l_ for l_, _ in placed_ if l_ == lb_][-1] and q_ is [q2_ for l_, q2_ in placed_ if l_ == lb_][-1]:
                text(fx0 + q_.centroid.x * LS, fy0 + (q_.bounds[3] + 1.2) * LS, "backers", size=8, anchor="middle", fill=edge_)
            gclose()
            continue
        bx0_, by0_, bx1_, by1_ = q_.bounds
        c_ = q_.centroid
        if lb_ == "storm flap":                                # a U: name it along its upper arm
            c_ = _Pt(bx0_ + 0.62 * (bx1_ - bx0_), by0_ + 1.2)
        elif not q_.buffer(-0.4).contains(c_):
            c_ = _polylabel(q_, tolerance=0.05)
        tall_ = (bx1_ - bx0_) < 4.4 and (by1_ - by0_) > (bx1_ - bx0_)
        parts_ = [lb_] if (bx1_ - bx0_) > 15 else lb_.split(", ")
        sz_ = 10 if q_.area > 60 else 9
        for j_, t_ in enumerate(parts_):
            off_ = (j_ - (len(parts_) - 1) / 2) * (sz_ + 2)
            if tall_:
                text(fx0 + c_.x * LS + off_ + 3, fy0 + c_.y * LS, t_, size=sz_, anchor="middle", fill=INK, rot=-90)
            else:
                text(fx0 + c_.x * LS, fy0 + c_.y * LS + off_ + 3, t_, size=sz_, anchor="middle",
                     fill=INK if j_ == 0 else MUTED)
        gclose()
    if title_ != "1000D CORDURA":
        _lx += buy_ * LS + 65
gclose()
for k_, b_ in _lay_box.items():
    SECTIONS[k_] = [round(b_[0]), round(b_[1]), round(b_[2] - b_[0]), round(b_[3] - b_[1])]
LAY_H = 900

# ============================== NOTES =====================================================
Y3 = Y2 + 712 + LAY_H
prose(True)
add(f'<line x1="60" y1="{Y3 - 34}" x2="{W - 60}" y2="{Y3 - 34}" stroke="#D9D4CC" stroke-width="1.5"/>')
text(60, Y3, "HOW THE PIECES GO TOGETHER", size=16, weight=700)
notes = [
    f"The body is four pieces. Below the band seam [{frac(BAND_H)}], the front panel joins the two side panels at "
    "the front corner seams; above it, the top band wraps the sides and front in one piece, folding at the front "
    "corners. The band seam runs all the way around the sides and front. At the back corners, the side panels and "
    "the top band's ends seam to the back.",
    "The Cordura closes the bottom and folds 2 in up the front. The front panel stands on it at the Cordura seam, "
    "and each side panel's front edge is one straight seam: its lowest 2 in to the end of the Cordura (notch), "
    "the rest to the front panel.",
    f"The door's top edge joins the front's U opening along the hinge seam at [{frac(ZT)}], catching the door pocket's "
    "top fold, so the pocket hangs inside the door with no stitching through it (E); the pocket's own 6 in zip "
    "crosses its front face 3/4 in below the seam. The main zip runs around the U "
    "between the door and the opening. The door's zip line flares 3/8 in wider toward the bottom, so around the "
    "curve the zip stands on edge and the door's lower edge stands proud over it.",
    "Both zip edges are cut on the zip line and fold 3/8 in under onto the zip tape, which leaves about 3/16 in "
    "between each fold and the teeth for the sliders; topstitch two rows. The storm flap's inner edge tucks under "
    "the door's fold and is caught in the same stitching, and the flap laps outward 7/8 in all the way around.",
    "The flap's outer edge is hemmed 1/4 in, then 1/2 in. A 3/8 in disc magnet sits in the hem at bottom center, "
    "stitched across the hem on either side; across the bottom the flap hangs over the proud edge. The partner "
    "magnet sits under the small circular patch on the inside of the front at [3]. Tack the flap's top ends down "
    "over the zip's ends.",
    "The top edge folds 3/8 in to the inside, and two sleeves cover it there, one along each side of the flat top; "
    "closed, each side folds out at its center, so the flat top is 19 in wide. Each sleeve's long edges fold "
    "1/4 in to the middle, then it folds in half to 1 in, its ends turn under to 19 in, and a channel 5/8 in below "
    "its top fold holds a 1/2 in Rigilene strip. It stitches on along its top and bottom edges. At each corner a short "
    "piece of 1/2 in webbing through the buckle has one end sewn into each sleeve's end, closing it.",
    "Shoulder straps: shell and stretch woven backing sewn together around the stitch line with the foam pad inside. "
    "The 1 1/2 in tail folds under at the fold line and box-stitches to the inner back at A-B-D-C, pointing down, "
    "under the outer back's fold seam; from the "
    "fold to the webbing is 18 in in a straight line, like the Long Haul.",
    "The back is double: the interior back carries the stay sleeves, inside, and the three-piece exterior goes over "
    "it, against you, joined only around its edge, with the thin foam permanently between (spec item 15).",
    "Stay sleeves, built like the older Long Haul's but in 1 in webbing: sewn down both edges at the "
    "marks. At the bottom it wraps under the stay and "
    "back up 2 in, and the turn runs into the bottom seam allowance, so the bottom seam catches it and the stay "
    "bottoms out on a seam. At the top a separate strip folds over the stay and closes with 3 in of hook and loop: "
    "its tail tucks 1 1/2 in under the sleeve's top, caught by the sleeve's edge stitching, and it runs up "
    "through the exterior's top seam with the lifter tab, so the lifters pull on the whole sleeve. Nothing else may stitch across a sleeve, so the "
    "stay can still come out for shaping. That takes about 1 2/3 yd of webbing and two "
    "3 in hook-and-loop pairs.",
    "Lower shoulder strap webbing: at each bottom corner of the back, a fabric wedge folds over it. The wedge's end "
    "and the webbing's are cut at 45\u00b0 and caught together in the back corner seam, so the strap leaves the seam "
    "angled up, the way it pulls when worn. A box-X just outside the seam ties the wedge to the webbing, so the pull "
    "spreads along the wedge's whole length of seam. Behind it, a strip of UltraGrid folded in half backs the side panel, "
    "so the seam and the welt bite through it as well.",
    "Hipbelt: one piece, 25 in end to end, sized to the wearer: an UltraGrid shell and a stretch woven lining sewn "
    "together around the stitch line, with three 1/2 in foam pads inside. The center pad covers both stays; one "
    "pad fills each wing, and the 1/2 in gaps between them, just outside the stays, are where it sews onto the "
    "exterior's Cordura lumbar panel and pivots (H). Webbing, G-hooks and the bottle sleeve: see the hipbelt sheet.",
    "Webbing (hipbelt, lifters, sternum strap, lower shoulder straps, snowshoe straps, loops and tabs), "
    "cord and buckles are left off; add them where the construction notes show.",
]
_wr = [textwrap.wrap(n_, 104) for n_ in notes]
_hs = [19 * len(l_) + 12 for l_ in _wr]
_k = min(range(1, len(notes)), key=lambda k: max(sum(_hs[:k]), sum(_hs[k:])))
yy_end = []
for NX, chunk in ((60, _wr[:_k]), (920, _wr[_k:])):
    yy = Y3 + 40
    for lines_ in chunk:
        add(f'<circle cx="{NX + 4}" cy="{yy - 5}" r="2.5" fill="{MUTED}"/>')
        for i, ln in enumerate(lines_):
            text(NX + 16, yy + i * 19, ln, size=14)
        yy += 19 * len(lines_) + 12
    yy_end.append(yy)
yy = max(yy_end)

prose(False)

add("</svg>")
open(OUT, "w", encoding="utf-8", newline="\n").write("\n".join(out))
print("wrote", OUT, "row1 bottom", ROW1_BOTTOM, "notes bottom", yy)

if INTERACTIVE:                   # what the site shows as HTML: the cut list, the marks table, the fabrics
    import json
    _fab = {"Ultra 200X": ("black", LAYOUTS[0][1]), "UltraGrid": ("Dark Chili", LAYOUTS[1][1]),
            "stretch woven": ("nylon with elastane", LAYOUTS[2][1]), "1000D Cordura": ("brick red", LAYOUTS[3][1])}
    _mark_ids = {"daisy chain bases, sides": "bases", "belly band, inside the front": "belly",
                 "stay sleeve edges": "sleeves", "exterior top edge, folded": "topedge",
                 "exterior strap seam": "strapseam", "exterior lumbar seam": "lumbarseam",
                 "band seam, front and sides": "bandseam"}
    data_ = {
        "sections": SECTIONS,
        "cuts": [{"id": i_, "piece": r_[0], "fabric": r_[1], "qty": r_[2], "cut": r_[3], "finished": r_[4], "note": r_[5]}
                 for i_, r_ in zip(ROW_IDS, rows)],
        "fabrics": [{"name": k_, "color": c_, "amount": a_} for k_, (c_, a_) in _fab.items()],
        "marks": [{"id": nm or _mark_ids[what], "letter": nm, "what": what, "across": across, "up": up_, "height": ph_}
                  for nm, what, across, up_, ph_ in rows_b],
    }
    jp = OUT.rsplit(".", 1)[0] + ".json"
    open(jp, "w", encoding="utf-8", newline="\n").write(json.dumps(data_, indent=1, ensure_ascii=False) + "\n")
