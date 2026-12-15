# =========================== 3/4 VIEW WITH DIMENSIONS ======================
# Included by draw_pack.py (exec'd in its namespace). Orthographic projection of the pack,
# closed but not rolled, seen from the front and the wearer's right side, slightly above.
# Units: inches. X across the front (+ = wearer's right = viewer's right in the front view), Y up,
# Z front (0) to back (8). Seen from the front-right, so the visible side panel is X = +HX.
import math as _m

TH, PH = _m.radians(30), _m.radians(15)
cT, sT, cP, sP = _m.cos(TH), _m.sin(TH), _m.cos(PH), _m.sin(PH)
K = 28                      # px per inch (top views use 22)
DIM_TOP = 1330
U0, V0 = 700, 2379

HX, DZ = 5.5, 8.0           # half width, depth
TB, TT = 24.0, 32.0         # full body up to TB; top edge TT
TF = TT - 30 / 22           # fabric pressed flat from here up (matches the side view)
EX = 4.0                    # each side panel's front half folds out to +/- (HX + EX) at the top
ZM = DZ / 2                 # the flat top sits at mid-depth

SIDE_F = "#3B3E43"          # side-facing surfaces
EAR_F = "#43464C"
TAPER_F = "#5A5D63"         # front panel tilting back above 24 in


def P(X, Y, Z):
    return (U0 + K * (X * cT + Z * sT), V0 - K * (Y * cP + (-X * sT + Z * cT) * sP))


def _pts(seq):
    return " ".join(f"{u:.1f},{v:.1f}" for u, v in (P(*p) for p in seq))


def poly3(seq, fill, extra=""):
    add(f'<polygon points="{_pts(seq)}" fill="{fill}" {extra}/>')


def line3(seq, stroke=BODY_EDGE, w=2.2, extra=""):
    add(f'<polyline points="{_pts(seq)}" fill="none" stroke="{stroke}" stroke-width="{w}" '
        f'stroke-linejoin="round" {extra}/>')


def front(seq):            # (X, Y) on the front face, Z = 0
    return [(x, y, 0.0) for x, y in seq]


def side(seq):             # (Z, Y) on the wearer's right side panel, X = +HX
    return [(HX, y, z) for z, y in seq]


def rect2(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def u_path(xl, xr, yt, yb, rr, n=10):
    pts = [(xl, yt), (xl, yb + rr)]
    for i in range(1, n + 1):
        a = _m.pi + (_m.pi / 2) * i / n
        pts.append((xl + rr + rr * _m.cos(a), yb + rr + rr * _m.sin(a)))
    pts.append((xr - rr, yb))
    for i in range(1, n + 1):
        a = 1.5 * _m.pi + (_m.pi / 2) * i / n
        pts.append((xr - rr + rr * _m.cos(a), yb + rr + rr * _m.sin(a)))
    pts.append((xr, yt))
    return pts


def arrowhead(tip, frm):
    (u, v), (fu, fv) = tip, frm
    du, dv = u - fu, v - fv
    n = _m.hypot(du, dv) or 1
    du, dv = du / n, dv / n
    L, Wd = 10, 3.6
    bu, bv = u - du * L, v - dv * L
    add(f'<path d="M{u:.1f},{v:.1f} L{bu - dv * Wd:.1f},{bv + du * Wd:.1f} L{bu + dv * Wd:.1f},{bv - du * Wd:.1f} Z" fill="{INK}"/>')


def dim3(a, b, color=INK, w=1.2):
    A, B = P(*a), P(*b)
    add(f'<line x1="{A[0]:.1f}" y1="{A[1]:.1f}" x2="{B[0]:.1f}" y2="{B[1]:.1f}" stroke="{color}" stroke-width="{w}"/>')
    arrowhead(A, B)
    arrowhead(B, A)


def rtext(u, v, s_, ang, size=14, fill=INK, anchor="middle", weight=400, italic=False):
    st = ' font-style="italic"' if italic else ""
    add(f'<text x="{u:.1f}" y="{v:.1f}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
        f'text-anchor="{anchor}"{st} transform="rotate({ang:.1f} {u:.1f} {v:.1f})">{s_}</text>')


def along(a, b):
    A, B = P(*a), P(*b)
    return _m.degrees(_m.atan2(B[1] - A[1], B[0] - A[0]))


def ext3(a, b):
    line3([a, b], stroke=INK, w=1, extra='opacity="0.55"')


# section header
add(f'<line x1="60" y1="{DIM_TOP}" x2="{W - 60}" y2="{DIM_TOP}" stroke="#D9D4CC" stroke-width="1.5"/>')
text(60, DIM_TOP + 38, "3/4 VIEW: DIMENSIONS", size=18, weight=700)
text(60, DIM_TOP + 60, "Front and wearer's right side, closed but not rolled. Inches.",
     size=13, fill=MUTED)

# --- harness, drawn first so the pack hides whatever is behind it ------------------
ZH = DZ + 0.3                                   # harness side of the (double) back
# hipbelt, unbuckled and resting like the back view's: one piece; the wing runs from its pivot 1 7/8 in inside the back's
# edge, past the edge and curving gently forward; the bare webbing carries on to a buckle half
LIFT_X3, TOP_SEAM3 = 3.0, 23.0                    # lifter buckle tab, at the stay top in the top seam
_RW = 7.0                                        # curve of the wing past the back's edge
BIN3 = 1.875                                     # the wing's pivot line, this far inside the back's edge


def _hp(sv, off=0.0):
    """Plan point (X, Z) at arc length sv from the wing's inner end, pushed `off` outward (away from you)."""
    if sv <= BIN3:
        return HX - BIN3 + sv, ZH - off
    a_ = (sv - BIN3) / _RW
    return (HX + (_RW + off) * _m.sin(a_), ZH + _RW - (_RW + off) * _m.cos(a_))


def band3(s0, s1, ylo, yhi, off=0.0, n=24):
    """A vertical band along the belt; ylo/yhi are functions of arc length."""
    ss = [s0 + (s1 - s0) * k / n for k in range(n + 1)]
    top = [(_hp(sv, off)[0], yhi(sv), _hp(sv, off)[1]) for sv in ss]
    bot = [(_hp(sv, off)[0], ylo(sv), _hp(sv, off)[1]) for sv in ss]
    return top + bot[::-1]


WING_S = BIN3 + 7.0                              # pivot to tip: 1 7/8 on the back, 7 past its edge
BY3 = 3.0                                        # belt centerline height


def _wing_h(sv):
    r = 1.5
    if sv <= BIN3:
        return 2.0
    if sv <= WING_S - r:
        return 2.0 - 0.5 * (sv - BIN3) / (WING_S - r - BIN3)
    d = sv - (WING_S - r)
    return _m.sqrt(max(r * r - d * d, 0.0))


# wearer's right shoulder strap, pulled forward as when worn: the side view's profile (Z, Y) with the back
# view's S-curve across (X). The left strap is hidden behind the pack.
_SVP = [(0, 444), (40, 402), (118, 392), (146, 462), (168, 522), (164, 616), (148, 686)]   # side view, px


def _svb(t):
    i, u = (0, t) if t <= 1 else (3, t - 1)
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = _SVP[i:i + 4]
    m = 1 - u
    x = m ** 3 * x0 + 3 * m * m * u * x1 + 3 * m * u * u * x2 + u ** 3 * x3
    y = m ** 3 * y0 + 3 * m * m * u * y1 + 3 * m * u * u * y2 + u ** 3 * y3
    return ZH + x / 22, (880 - y) / 22


_sv = [_svb(2 * k / 60) for k in range(61)]
_svc = [0.0]
for (za, ya), (zb, yb) in zip(_sv, _sv[1:]):
    _svc.append(_svc[-1] + _m.hypot(zb - za, yb - ya))
_clc = [0.0]
for (xa, ya), (xb, yb) in zip(_cl, _cl[1:]):
    _clc.append(_clc[-1] + _m.hypot(xb - xa, yb - ya))


def _clx(f):
    L = f * _clc[-1]
    for i in range(len(_clc) - 1):
        if _clc[i] <= L <= _clc[i + 1] or i == len(_clc) - 2:
            t = (L - _clc[i]) / ((_clc[i + 1] - _clc[i]) or 1)
            return (_cl[i][0] + (_cl[i + 1][0] - _cl[i][0]) * t + STRAP_SHIFT) / 22


_S3 = [(_clx(c / _svc[-1]), y, z) for (z, y), c in zip(_sv, _svc)]
_hw3 = lambda f: 1.5 - 0.5 * f
_sR = [(x + _hw3(c / _svc[-1]), y, z) for (x, y, z), c in zip(_S3, _svc)]
_sL = [(x - _hw3(c / _svc[-1]), y, z) for (x, y, z), c in zip(_S3, _svc)]
_lf = _S3[15]                                                      # lifter leaves the strap atop the shoulder
line3([_lf, (LIFT_X3, TOP_SEAM3, ZH)], stroke=WEB, w=5)
# The strap, drawn as a thick padded strap: its projected centerline, with a visible width that is narrow where it
# turns over the shoulder (seen nearly edge-on), fullest down the chest and tapering to a rounded end at the
# webbing. Toward you is the black stretch woven side; its ~3/4 in padded edge, the Dark Chili shell, shows along
# the outside of the curve.
_P2 = [P(*q) for q in _S3]
_sm2 = lambda t: 0.0 if t <= 0 else 1.0 if t >= 1 else t * t * (3 - 2 * t)
_hwv = lambda f: 0.5 + 0.6 * _sm2((f - 0.12) / 0.4) - 0.42 * _sm2((f - 0.55) / 0.45)     # visible half-width, in
_thv = lambda f: 0.3 + 0.28 * _sm2((f - 0.12) / 0.35)                                     # padded edge, in


def _t2(i):
    a_, b_ = _P2[max(i - 1, 0)], _P2[min(i + 1, len(_P2) - 1)]
    dx_, dy_ = b_[0] - a_[0], b_[1] - a_[1]
    L_ = _m.hypot(dx_, dy_) or 1.0
    return dx_ / L_, dy_ / L_


_F2 = [c / _svc[-1] for c in _svc]
_T2 = [_t2(i) for i in range(len(_P2))]
_N2 = [(ty, -tx) for tx, ty in _T2]                                 # toward the outside of the curve
_edge = lambda k: [(px + nx * K * k(f), py + ny * K * k(f)) for (px, py), (nx, ny), f in zip(_P2, _N2, _F2)]
_eR = _edge(_hwv)                                                   # outer edge of the face
_eL = _edge(lambda f: -_hwv(f))                                     # inner edge
_eW = _edge(lambda f: _hwv(f) + _thv(f))                            # outer edge of the padded wall
_ex, _ey = _P2[-1]
_tx, _ty = _T2[-1]
_nx, _ny = _N2[-1]


def _cap(r_from, r_to, rr, n=10):
    """A rounded end around the strap's tip, from angle a0 to a1 (radians, in the tip's own frame)."""
    out = []
    for k in range(n + 1):
        th = r_from + (r_to - r_from) * k / n
        out.append((_ex + (_nx * _m.cos(th) + _tx * _m.sin(th)) * rr, _ey + (_ny * _m.cos(th) + _ty * _m.sin(th)) * rr))
    return out


_rr = K * _hwv(1.0)
_pp = lambda pts: " ".join(f"{u:.1f},{v:.1f}" for u, v in pts)
_face = _eR + _cap(0.0, _m.pi, _rr)[1:-1] + _eL[::-1]
_wth = K * _thv(1.0)                                                # the padded edge wraps the end and thins out
_wcap = [(_ex + (_nx * _m.cos(th) + _tx * _m.sin(th)) * (_rr + _wth * max(0.0, 1 - th / (0.8 * _m.pi))),
          _ey + (_ny * _m.cos(th) + _ty * _m.sin(th)) * (_rr + _wth * max(0.0, 1 - th / (0.8 * _m.pi))))
         for th in [_m.pi * k / 16 for k in range(17)]]
_wall = _eW + _wcap[1:-1] + _eL[::-1]
add(f'<polygon points="{_pp(_wall)}" fill="url(#chili)" stroke="#141414" stroke-width="1.4" stroke-linejoin="round"/>')
add(f'<polygon points="{_pp(_wall)}" fill="#000" fill-opacity="0.3"/>')                  # the padded edge, in shade
_eM = _edge(lambda f: _hwv(f) + _thv(f) * 0.5)
add(f'<polyline points="{_pp(_eM)}" fill="none" stroke="#1A0B07" stroke-width="1" stroke-dasharray="3 2"/>')  # edge seam
add(f'<polygon points="{_pp(_face)}" fill="#262626" stroke="#141414" stroke-width="1.4" stroke-linejoin="round"/>')
for f_, c_ in ((0.82, "#3A3A3A"), (0.64, "#444444"), (0.47, "#4F4F4F"), (0.31, "#5A5A5A"), (0.16, "#666666")):
    _a = _edge(lambda f, f_=f_: _hwv(f) * f_)
    _b = _edge(lambda f, f_=f_: -_hwv(f) * f_)
    add(f'<polygon points="{_pp(_a + _cap(0.0, _m.pi, _rr * f_)[1:-1] + _b[::-1])}" fill="{c_}" fill-opacity="0.55"/>')
_pi = _edge(lambda f: _hwv(f) - 0.14)                               # the binding's stitch line, just inside each edge
_po = _edge(lambda f: -_hwv(f) + 0.14)
for q_ in (_pi, _po):
    add(f'<polyline points="{_pp(q_)}" fill="none" stroke="#6A6A6A" stroke-width="0.9" stroke-dasharray="2.5 2"/>')
_k = min(range(30, 61), key=lambda i: abs(_S3[i][1] - 16.5))      # sternum strap; its buckle hides behind
_xs, _ys, _zs = _S3[_k]
_sa, _sb = P(-_xs, _ys, _zs), P(_xs, _ys, _zs)                    # it runs to a slider just inside the strap's
_su = ((_sb[0] - _sa[0]) / _m.dist(_sa, _sb), (_sb[1] - _sa[1]) / _m.dist(_sa, _sb))   # inner edge
_st = (_eL[_k][0] - _sa[0]) * _su[0] + (_eL[_k][1] - _sa[1]) * _su[1] + 0.3 * K
_se = (_sa[0] + _su[0] * _st, _sa[1] + _su[1] * _st)
_sh = (P(_xs, _ys - 0.2, _zs)[1] - P(_xs, _ys + 0.2, _zs)[1]) / 2
add(f'<polygon points="{_pp([(_sa[0], _sa[1] - _sh), (_se[0], _se[1] - _sh), (_se[0], _se[1] + _sh), (_sa[0], _sa[1] + _sh)])}" '
    f'fill="{WEB}" stroke="#111" stroke-width="0.8"/>')
add(f'<rect x="{_se[0] - 0.17 * K:.1f}" y="{_se[1] - 0.42 * K:.1f}" width="{0.34 * K:.1f}" height="{0.84 * K:.1f}" rx="2" '
    f'fill="{HW}" stroke="#111" stroke-width="0.9"/>')
# padded wing
poly3(band3(0.0, WING_S, lambda v: BY3 - _wing_h(v), lambda v: BY3 + _wing_h(v), n=60), "url(#chili)",
      f'stroke="{BODY_EDGE}" stroke-width="2" stroke-linejoin="round"')
# G-hook near the wing's front, 1/2 in inside its edge; the webbing rides over its body and under its outer bar
_g1 = WING_S - 0.5
_g0 = _g1 - 35 / 25.4
_WEND = WING_S + 2.2
METAL, METAL_E, SLOT = "#C9CCD1", "#6E737A", "#2E3135"
_t = 0.17                                            # the hook is a frame, as on the hipbelt sheet: under the webbing
_mb = dict(off=0.1)                                  # its top bar (stopping short of the outer bar: the mouth), bottom
_mk = f'stroke="{METAL_E}" stroke-width="0.9"'       # bar, inboard bar and middle bar
poly3(band3(_g0, _g1 - 0.42, lambda v: BY3 + 1.0 - _t, lambda v: BY3 + 1.0, **_mb), METAL, _mk)
poly3(band3(_g0, _g1, lambda v: BY3 - 1.0, lambda v: BY3 - 1.0 + _t, **_mb), METAL, _mk)
poly3(band3(_g0, _g0 + _t, lambda v: BY3 - 1.0, lambda v: BY3 + 1.0, **_mb), METAL, _mk)
poly3(band3((_g0 + _g1) / 2 - 0.08, (_g0 + _g1) / 2 + 0.08, lambda v: BY3 - 1.0, lambda v: BY3 + 1.0, **_mb), METAL, _mk)
poly3(band3(BIN3 + 0.35, _WEND, lambda v: BY3 - 0.75, lambda v: BY3 + 0.75, off=0.15, n=40), WEB,
      'stroke="#111" stroke-width="1"')
_a0, _a1 = BIN3 + 0.35, BIN3 + 1.85                  # webbing anchor near the back of the wing, box-X stitched
_c = [_hp(_a0, 0.17), _hp(_a1, 0.17)]
_bx = [(_c[0][0], BY3 + 0.6, _c[0][1]), (_c[1][0], BY3 + 0.6, _c[1][1]),
       (_c[1][0], BY3 - 0.6, _c[1][1]), (_c[0][0], BY3 - 0.6, _c[0][1])]
line3(_bx + [_bx[0]], stroke="#9A9A9A", w=1.3)
line3([_bx[0], _bx[2]], stroke="#9A9A9A", w=1.3)
line3([_bx[1], _bx[3]], stroke="#9A9A9A", w=1.3)
poly3(band3(_g1 - _t, _g1, lambda v: BY3 - 1.0, lambda v: BY3 + 1.0, off=0.22), METAL, _mk)   # outer bar, over the webbing
poly3(band3(_g1 - 0.3, _g1, lambda v: BY3 + 1.0 - _t, lambda v: BY3 + 1.0, off=0.22), METAL, _mk)   # its lip; mouth open above
poly3(band3(_WEND, _WEND + 1.1, lambda v: BY3 - 0.95, lambda v: BY3 + 0.95, off=0.2), HW,
      'stroke="#111" stroke-width="1.2"')                                       # buckle half
# lower strap webbing: from its anchor in the wedge at the bottom corner up through the adjuster at the strap's
# end, outside the wing; pull tail beside it
_E3 = _S3[-1]
_C3 = (HX + 0.05, 0.6, ZH)
_d3 = [c - e for c, e in zip(_C3, _E3)]
_n3 = _m.sqrt(sum(v * v for v in _d3))
_d3 = [v / _n3 for v in _d3]
_A3 = tuple(e + v * 1.1 for e, v in zip(_E3, _d3))
line3([_E3, _C3], stroke=WEB, w=6)
line3([(_A3[0] + 0.3, _A3[1], _A3[2]), tuple(a + v * 1.3 + (0.3 if i == 0 else 0) for i, (a, v) in enumerate(zip(_A3, _d3)))],
      stroke=WEB, w=5)
_pa, _pb = P(*_A3), P(*_C3)
buckle(_pa[0], _pa[1], w=16, h=10, rot=round(_m.degrees(_m.atan2(_pb[1] - _pa[1], _pb[0] - _pa[0])) - 90))

# --- surfaces, back to front -------------------------------------------------
# back half of the right side panel, folding out above 24 in (only a sliver shows)
poly3([(HX, TB, ZM), (HX, TB, DZ), (HX, TF, ZM), (HX, TT, ZM), (HX + EX, TT, ZM)], SIDE_F)
line3([(HX, TB, DZ), (HX, TF, ZM)])
# side panel (wearer's right)
poly3(side([(0, 0), (DZ, 0), (DZ, TB), (0, TB)]), SIDE_F)
poly3([(HX, 1.1, DZ - 0.1), (HX, 0.77, DZ + 0.8), (HX, 0.36, DZ + 0.8), (HX, 0.27, DZ - 0.1)], "#3A3D42",
      f'stroke="{BODY_EDGE}" stroke-width="1.5"')                                # strap wedge, at the corner
poly3(side([(0, 0), (DZ, 0), (DZ, 0.3), (0, 0.3)]), BOTTOM)
# front half of the right side panel, folding out to the flat top
poly3([(HX, TB, 0), (HX, TF, ZM), (HX, TT, ZM), (HX + EX, TT, ZM), (HX, TB, ZM)], EAR_F)
line3([(HX, TB, ZM), (HX + EX, TT, ZM)])
# front half of the left side panel (its lower part is hidden behind the front)
poly3([(-HX, TB, 0), (-HX, TF, ZM), (-HX, TT, ZM), (-HX - EX, TT, ZM), (-HX, TB, ZM)], EAR_F)
line3([(-HX, TB, ZM), (-HX - EX, TT, ZM)])
# front face and Cordura
poly3(front(rect2(-HX, 0, HX, TB)), BODY)
poly3(front(rect2(-HX, 0, HX, 2.0)), BOTTOM)
line3(front([(-HX, 2.0), (HX, 2.0)]), stroke="#1d1a19", w=1.5, extra='stroke-dasharray="4 3"')
# front panel tilting back to the flat top
poly3([(-HX, TB, 0), (HX, TB, 0), (HX, TF, ZM), (HX, TT, ZM), (-HX, TT, ZM), (-HX, TF, ZM)], TAPER_F)
line3(front([(-HX, TB), (HX, TB)]), w=1.4, extra='opacity="0.5"')
# top edge, stiffened by the Rigilene sleeves
poly3([(-HX - EX, TT - 0.5, ZM), (HX + EX, TT - 0.5, ZM), (HX + EX, TT, ZM), (-HX - EX, TT, ZM)], BODY_EDGE)

# band seam, around the front and side: the top band above, the front and side panels below
_bs3 = 'stroke-dasharray="5 4"'
line3(front([(-HX, 22.0), (HX, 22.0)]), stroke="#A4A8AE", w=1.5, extra=_bs3)
line3(side([(0, 22.0), (DZ, 22.0)]), stroke="#A4A8AE", w=1.5, extra=_bs3)
# outlines
line3(front([(-HX, 0), (HX, 0)]))
line3(front([(HX, 0), (HX, TB)]))
line3(front([(-HX, 0), (-HX, TB)]))
line3(side([(0, 0), (DZ, 0), (DZ, TB)]))
line3([(-HX, TB, 0), (-HX, TF, ZM), (-HX, TT, ZM)])
line3([(HX, TB, 0), (HX, TF, ZM), (HX, TT, ZM)])
line3([(-HX - EX, TT, ZM), (HX + EX, TT, ZM)])

# --- front details --------------------------------------------------------------
ZX, ZTOP, ZBOT = 4.5, 19.25, (880 - 792) / 22
ZC3 = ZBOT + ZX                   # the bottom of the U is one half-circle


def u_pts3(a, b, top, n=40):
    arc = [(a * _m.cos(t), ZC3 + b * _m.sin(t)) for t in (_m.pi + _m.pi * k / n for k in range(1, n))]
    return [(-a, top), (-a, ZC3)] + arc + [(a, ZC3), (a, top)]


_fo3 = u_pts3(ZX + 0.875, ZX + 0.375 + 0.875, ZTOP)   # storm flap 7/8 in; the panel stands proud 3/8 at the bottom
poly3(front(_fo3 + u_pts3(ZX - 0.18, ZX + 0.375 - 0.18, ZTOP)[::-1]), FLAP, 'fill-opacity="0.55"')
line3(front(_fo3), stroke=FLAP, w=1.6, extra='stroke-dasharray="5 3"')
for s_ in (-1, 1):                                # top ends tacked down over the zip ends
    line3(front([(s_ * (ZX + 0.1), ZTOP - 0.28), (s_ * (ZX + 0.78), ZTOP - 0.28)]), stroke="#9A9A9A", w=3)
line3(front(u_pts3(ZX, ZX, ZTOP)), stroke=ZIP, w=9)
_my = ZC3 - (ZX + 0.375 + 0.875) + 0.42             # pair of small magnets at bottom center
poly3(front([(0.2 * _m.cos(t), _my + 0.2 * _m.sin(t)) for t in (2 * _m.pi * k / 16 for k in range(16))]), "#2E2E2E",
      'stroke="#B9BDC3" stroke-width="1.4"')
line3(front(u_pts3(ZX, ZX, ZTOP)), stroke="#5A5A5A", w=9, extra='stroke-dasharray="2 3"')
line3(front([(-ZX, ZTOP), (ZX, ZTOP)]), stroke=STAY, w=2, extra='stroke-dasharray="3 5"')
for xx in (-ZX, ZX):
    poly3(front(rect2(xx - 0.3, ZTOP - 0.18, xx + 0.3, ZTOP + 0.18)), ZIP)
for th in (24, 34):                                # parked together a little off to one side (wearer's left)
    px, py = -ZX * _m.sin(_m.radians(th)), ZC3 - ZX * _m.cos(_m.radians(th))
    poly3(front(rect2(px - 0.32, py - 0.32, px + 0.32, py + 0.32)), "#2E2E2E", 'stroke="#000" stroke-width="1"')
    ang = _m.radians(5)
    tab_ = [(-0.25, -0.18), (0.25, -0.18), (0.25, -1.55), (-0.25, -1.55)]
    rot = [(px + x * _m.cos(ang) - y * _m.sin(ang), py + x * _m.sin(ang) + y * _m.cos(ang)) for x, y in tab_]
    poly3(front(rot), "#2E2E2E", 'stroke="#000" stroke-width="1"')


def loop3(seq):
    poly3(seq, WEB, 'stroke="#000" stroke-width="0.8"')


# top-strap loops directly above the zip ends and the two axe shaft loops at center, all standing up out of the band
# seam; the shock-cord loop larks-heads onto the left axe loop and hooks onto the right one; ax loop on the Cordura
for xx in (-ZX, ZX, -0.5, 0.5):
    poly3(front(rect2(xx - 0.3125, 22.0, xx + 0.3125, 22.75)), WEB, 'stroke="#000" stroke-width="0.8"')
    poly3(front(rect2(xx - 0.36, 21.93, xx + 0.36, 22.07)), "#141414")
_cd3 = [(-0.5, 22.45), (-0.25, 22.95), (0.2, 22.95), (0.47, 22.5)]
line3(front(_cd3), stroke="#111", w=3.6)
line3(front(_cd3), stroke="#A9ADB3", w=2.0)
poly3(front(rect2(-0.72, 22.36, -0.28, 22.54)), "#A9ADB3", 'stroke="#111" stroke-width="0.8"')   # larks head
line3(front([(0.62, 22.6), (0.36, 22.6), (0.3, 22.48), (0.36, 22.36), (0.62, 22.36)]), stroke="#111", w=2.6)  # the hook
_AXC = 0.8125                                       # 16 mm ax loop: leg centers, ends ~1 in apart
_ax_cl = [(-_AXC, 2.0), (-_AXC, 1.0)] + [(-_AXC * _m.cos(_m.pi * k / 20), 1.0 - 0.73 * _m.sin(_m.pi * k / 20))
                                         for k in range(1, 20)] + [(_AXC, 1.0), (_AXC, 2.0)]
_L, _R = [], []
for k_, (x_, y_) in enumerate(_ax_cl):
    (xa, ya), (xb, yb) = _ax_cl[max(k_ - 1, 0)], _ax_cl[min(k_ + 1, len(_ax_cl) - 1)]
    n_ = _m.hypot(xb - xa, yb - ya) or 1
    nx_, ny_ = -(yb - ya) / n_, (xb - xa) / n_
    _L.append((x_ + nx_ * 0.3125, y_ + ny_ * 0.3125))
    _R.append((x_ - nx_ * 0.3125, y_ - ny_ * 0.3125))
poly3(front(_L + _R[::-1]), WEB, 'stroke="#000" stroke-width="1.2"')

# --- side panel details (wearer's right) ---------------------------------------
line3(side([(7.36, 0.25), (7.36, 21.8)]), stroke=STAY, w=2.6, extra='stroke-dasharray="9 6"')
for yy in (9.0, 21.0):
    poly3(side(rect2(6.7, yy - 0.3, DZ, yy + 0.3)), WEB, 'stroke="#000" stroke-width="0.8"')   # the tab, out of the seam
    line3(side([(0, yy), (DZ, yy)]), stroke="#5A5E64", w=13)          # the base, corner seam to corner seam
    line3(side([(0, yy), (DZ, yy)]), stroke="#2B2B2B", w=10)
    tz = [0.18 + 0.91 * i for i in range(4)]                          # flush, taut daisy chain on the base's front end
    line3(side([(tz[0] - 0.1, yy), (tz[-1] + 0.1, yy)]), stroke="#6A6E74", w=15)
    line3(side([(tz[0] - 0.1, yy), (tz[-1] + 0.1, yy)]), stroke="#1A1A1A", w=12)
    for z_ in tz:
        line3(side([(z_, yy - 0.26), (z_, yy + 0.26)]), stroke="#9A9A9A", w=2.2)
    _gm, _gk = "#C9CCD1", 'stroke="#6E737A" stroke-width="0.8"'      # G-hook frame; its mouth opens at the front-top
    for r_ in ((1.25, yy + 0.27, 2.05, yy + 0.42), (1.1, yy - 0.42, 2.05, yy - 0.27), (1.9, yy - 0.42, 2.05, yy + 0.42),
               (1.1, yy - 0.42, 1.25, yy + 0.2), (1.52, yy - 0.42, 1.66, yy + 0.42)):
        poly3(side(rect2(*r_)), _gm, _gk)
    poly3(side(rect2(1.6, yy - 0.23, 6.3, yy + 0.23)), "#111")        # strap: from the front hook's bar to the back one's
    line3(side([(6.0, yy - 0.2), (5.75, yy - 0.8), (5.25, yy - 1.3)]), stroke="#111", w=7)   # pull tail
    _mz = lambda z: 6.3 + (1.575 - z)                                 # the gated G-hook: the front hook, mirrored
    for z0, y0, z1, y1 in ((1.25, yy + 0.27, 2.05, yy + 0.42), (1.1, yy - 0.42, 2.05, yy - 0.27),
                           (1.9, yy - 0.42, 2.05, yy + 0.42), (1.1, yy - 0.42, 1.25, yy + 0.2),
                           (1.52, yy - 0.42, 1.66, yy + 0.42)):
        poly3(side(rect2(_mz(z1), y0, _mz(z0), y1)), HW, 'stroke="#111" stroke-width="0.8"')

# roll-top end tabs with buckle halves
for s_ in (-1, 1):
    x0_ = s_ * (HX + EX)
    line3([(x0_, TT - 0.25, ZM), (x0_ + s_ * 0.64, TT - 0.25, ZM)], stroke=WEB, w=11)
    xa, xb = sorted((x0_ + s_ * 0.64, x0_ + s_ * 1.64))
    poly3([(xa, TT - 0.59, ZM), (xb, TT - 0.59, ZM), (xb, TT + 0.09, ZM), (xa, TT + 0.09, ZM)], HW,
          'stroke="#111" stroke-width="1.2"')

# --- dimensions -----------------------------------------------------------------
# width and depth, below the bottom edges
ext3((-HX, -0.3, 0), (-HX, -2.6, 0))
ext3((HX, -0.3, 0), (HX, -2.6, 0))
ext3((HX, -0.3, DZ), (HX, -2.6, DZ))
dim3((-HX, -2.2, 0), (HX, -2.2, 0))
dim3((HX, -2.2, 0), (HX, -2.2, DZ))
u, v = P(0, -2.2, 0)
rtext(u, v + 20, "11 in wide", along((-HX, 0, 0), (HX, 0, 0)))
u, v = P(HX, -2.2, DZ / 2)
rtext(u + 6, v + 20, "8 in deep", along((HX, 0, 0), (HX, 0, DZ)))

# flat top width, above
for s_ in (-1, 1):
    ext3((s_ * (HX + EX), TT + 0.5, ZM), (s_ * (HX + EX), TT + 2.4, ZM))
dim3((-HX - EX, TT + 2.0, ZM), (HX + EX, TT + 2.0, ZM))
u, v = P(0, TT + 2.0, ZM)
rtext(u, v - 9, "19 in flat top (11 in front + 4 in of each side panel)", along((-1, TT, ZM), (1, TT, ZM)))

# height rod right of the side panel (mid-depth plane): 24 in full body + 8 in that folds and rolls
RX = 21.0
line3([(RX - 0.8, 0, ZM), (RX + 0.8, 0, ZM)], stroke=INK, w=1.4)
dim3((RX, 0, ZM), (RX, TB, ZM))
dim3((RX, TB, ZM), (RX, TT, ZM))
ext3((HX + 0.5, TB, ZM), (RX + 0.4, TB, ZM))
ext3((HX + EX + 1.8, TT, ZM), (RX + 0.4, TT, ZM))
u, v = P(RX, TB / 2, ZM)
text(u + 12, v, "24 in", size=14, weight=600)
text(u + 12, v + 18, "full body", size=13, fill=MUTED)
u, v = P(RX, (TB + TT) / 2, ZM)
text(u + 12, v - 4, "8 in", size=14, weight=600)
text(u + 12, v + 14, "folds flat and rolls", size=13, fill=MUTED)
u, v = P(RX, TT, ZM)
text(u + 12, v - 14, "32 in overall, unrolled", size=14, weight=600)

# front feature heights: ordinate scale off the front corner
OX = -8.6
dim3((OX, 0, 0), (OX, TB, 0))
ext3((-HX - 0.5, 0, 0), (OX - 0.4, 0, 0))
ext3((-HX - 0.2, TB, 0), (OX - 0.4, TB, 0))
marks = [(2.0, "2", "Cordura up the front"),
         (ZBOT, "4", "bottom of the zip U"),
         (ZTOP, "~19 1/4", "zip top, panel hinge"),
         (22.0, "22", "band seam: front loops, axe loops")]
for yy, num, lab in marks:
    ext3((-HX - 0.6, yy, 0), (OX - 0.35, yy, 0))
for yy, num, lab in marks + [(TB, "24", "full body")]:
    u, v = P(OX, yy, 0)
    text(u - 14, v + 5, f"{num} in", size=14, weight=600, anchor="end")
    text(u - 14 - 9 * (len(num) + 3) - 6, v + 5, lab, size=13, fill=MUTED, anchor="end")

# zip width, on the face
LIGHT = "#F3E7DD"
dim3((-ZX, 12.0, 0), (ZX, 12.0, 0), color=LIGHT, w=1.2)
u, v = P(0, 12.0, 0)
text(u, v - 8, "zip U 9 in wide", size=13, fill=LIGHT, anchor="middle")

# side panel heights, on the panel
_sa = along((HX, 0, 0), (HX, 0, DZ))
for yy in (9.0, 21.0):
    u, v = P(HX, yy + 0.75, 4.6) if yy < 20 else P(HX, yy - 0.95, 3.6)   # the upper one sits just under the band seam
    rtext(u, v, f"strap {yy:.0f} in", _sa, size=12, fill=LIGHT, italic=True)
u, v = P(HX, 12.0, 6.75)
rtext(u, v, "stay, to ~22 in", -90, size=12, fill=LIGHT, italic=True)

# --- not visible in this view ----------------------------------------------------
NX, NY = 1470, DIM_TOP + 120
text(NX, NY, "NOT VISIBLE IN THIS VIEW", size=14, weight=700, fill=MUTED)
notes = [
    "Torso 18.5 in.",
    "Two stays ~22 in, bottom to the load lifters.",
    "Back top-strap loops ~8 in apart, just outboard of the stay tops, coming up out of the exterior back's top edge (~23 in). Front pair ~9 in apart.",
    "Zip pocket hanging inside the door from its hinge seam, ~6.5 x 4 in; holds a car key fob.",
    "Left shoulder strap and hipbelt wing (the right ones show past the back); bottle sleeves. See the hipbelt sheet.",
    "Snowshoe straps on both side panels; compression straps without snowshoes.",
    "Belly band across the inside of the front at ~9 in: the lower snowshoe daisy bases, carried on through the front corner seams.",
    "Packed and rolled: stands ~25 in, ~47 L by SWD’s formula.",
]
y_ = NY + 28
for n_ in notes:
    lines_ = textwrap.wrap(n_, 36)
    for i, ln in enumerate(lines_):
        text(NX, y_ + i * 19, ln, size=14)
    y_ += 19 * len(lines_) + 10
