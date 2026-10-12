#!/usr/bin/env python3
"""Statics, 2nd homework - worked solution generator.

Computes the support reactions of the L-shaped frame (roller on a 45 deg
surface at A, hinge at B) and writes solution.html with true-scale SVG
figures. If headless Chromium is available it also prints solution.pdf.

    python3 make_solution.py

Coordinates: origin at A, x to the right, y upwards, moments positive
counter-clockwise. Lengths in m, forces in kN, moments in kNm.
"""
import html
import math
import pathlib
import re
import shutil
import subprocess

HERE = pathlib.Path(__file__).resolve().parent

# ----------------------------------------------------------------- data ---
a, b, c = 0.2, 0.7, 0.5          # m
F1, F0 = 30.0, 25.0              # kN
pmax, M0 = 80.0, 1.9             # kN/m, kNm

P = pmax * b / 2                 # resultant of the triangular load
xP = a + c + b / 3               # its line of action (max of p is at B)
xB, yB = a + c, a                # hinge B
xD = a + c + b                   # free end D


def reactions(m0):
    """Support reactions for a given M0 -> (Ax, Ay, Bx, By).

    The roller at A rolls on a 45 deg surface, so its reaction is normal to
    it: Ax = Ay = A.  Sum of moments about B (A sits at (-(a+c), -a) from B):
        -c*A + c*F1 - (b/3)*P - m0 + 2*m0 = 0
    """
    A = F1 - b * P / (3 * c) + m0 / c
    return A, A, -F0 - A, F1 + P - A


def moment_about_A(m0, Bx, By):
    """Residual of the sum of moments about A (should be 0)."""
    return (-a * F0 - a * F1 - xP * P - m0 + 2 * m0
            + xB * By - yB * Bx)


R1 = reactions(M0)
R2 = reactions(0.0)
for r, m0 in ((R1, M0), (R2, 0.0)):
    Ax, Ay, Bx, By = r
    assert abs(Ax + F0 + Bx) < 1e-9
    assert abs(Ay - F1 - P + By) < 1e-9
    assert abs(moment_about_A(m0, Bx, By)) < 1e-9

# --- three-force construction for M0 = 0 ---
Rx, Ry = F0, -(F1 + P)                     # resultant of the active loads
R_mag = math.hypot(Rx, Ry)
xS = (F1 * a + P * xP) / (F1 + P)          # line of F1+P (Varignon)
S = (xS, a)                                # F0 acts along y = a -> R through S
t = (a - xS) / (Rx - Ry)                   # R line meets A line (y = x)
K = (xS + t * Rx, a + t * Ry)
assert abs(K[0] - K[1]) < 1e-9
BK_angle = math.degrees(math.atan2(K[1] - yB, K[0] - xB))
assert abs(BK_angle - math.degrees(math.atan2(R2[3], R2[2]))) < 1e-9

# funicular (rope) polygon for F1 and P, pole on the right at mid height
H = 40.0                                   # pole distance, kN
half = (F1 + P) / 2
s0 = -half / H                             # slopes of the rope segments
s1 = (F1 - half) / H
s2 = half / H
y1 = -0.12                                 # where s0 meets the F1 line
Q1 = (a, y1)
Q2 = (xP, y1 + s1 * (xP - a))
xT = (Q2[1] - y1 - s2 * xP + s0 * a) / (s0 - s2)
T_pt = (xT, y1 + s0 * (xT - a))   # T: apex of the rope polygon
assert abs(xT - xS) < 1e-9

# ------------------------------------------------------------ SVG kit ---
BLUE, RED, GREY, PURPLE, GREEN = "#1f3fd1", "#c62828", "#777", "#7b1fa2", "#2e7d32"
FONT = "'Liberation Serif','FreeSerif','Times New Roman',serif"


def unit(dx, dy):
    n = math.hypot(dx, dy)
    return dx / n, dy / n


def label_markup(s, size):
    """'F_0| = 25 kN' -> italic 'F' with subscript '0', upright rest."""
    sym, _, rest = s.partition("|")
    sub_dy, sub_fs = 0.32 * size, 0.70 * size
    out, pending = [], False
    for part in re.split(r"(_\{[^}]*\}|_[A-Za-z0-9])", sym):
        if not part:
            continue
        if part.startswith("_"):
            txt = part[2:-1] if part.startswith("_{") else part[1:]
            out.append(f'<tspan dy="{sub_dy:.2f}" font-size="{sub_fs:.2f}">'
                       f"{html.escape(txt)}</tspan>")
            pending = True
        else:
            dy = f' dy="{-sub_dy:.2f}"' if pending else ""
            out.append(f'<tspan font-style="italic"{dy}>{html.escape(part)}</tspan>')
            pending = False
    if rest:
        dy = f' dy="{-sub_dy:.2f}"' if pending else ""
        out.append(f'<tspan font-style="normal"{dy}>{html.escape(rest)}</tspan>')
    return "".join(out)


class Fig:
    def __init__(self, w, h):
        self.w, self.h, self.el = w, h, []

    def add(self, s):
        self.el.append(s)

    def line(self, p, q, col="#000", w=0.3, dash=None, cap="round"):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<line x1="{p[0]:.3f}" y1="{p[1]:.3f}" x2="{q[0]:.3f}" '
                 f'y2="{q[1]:.3f}" stroke="{col}" stroke-width="{w}" '
                 f'stroke-linecap="{cap}"{d}/>')

    def path(self, d, col="#000", w=0.3, fill="none", dash=None, extra=""):
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<path d="{d}" stroke="{col}" stroke-width="{w}" '
                 f'fill="{fill}"{ds} {extra}/>')

    def polyline(self, pts, col="#000", w=0.3, fill="none", close=False, dash=None):
        d = "M" + " L".join(f"{x:.3f},{y:.3f}" for x, y in pts) + (" Z" if close else "")
        self.path(d, col, w, fill, dash, 'stroke-linejoin="round"')

    def head(self, tip, d, col, L=2.6, W=0.95):
        nx, ny = -d[1], d[0]
        bx, by = tip[0] - L * d[0], tip[1] - L * d[1]
        pts = [tip, (bx + W * nx, by + W * ny), (bx - W * nx, by - W * ny)]
        self.polyline(pts, col, 0.05, col, close=True)

    def arrow(self, p, q, col, w=0.5, L=2.6, W=0.95, dash=None):
        d = unit(q[0] - p[0], q[1] - p[1])
        end = (q[0] - 0.8 * L * d[0], q[1] - 0.8 * L * d[1])
        self.line(p, end, col, w, dash, cap="butt")
        self.head(q, d, col, L, W)

    def text(self, p, s, size=3.5, anchor="middle", col="#000", weight="normal"):
        self.add(f'<text x="{p[0]:.3f}" y="{p[1]:.3f}" font-size="{size}" '
                 f'text-anchor="{anchor}" dominant-baseline="middle" '
                 f'fill="{col}" font-weight="{weight}">{label_markup(s, size)}</text>')

    def circle(self, p, r, col="#000", fill="#fff", w=0.3):
        self.add(f'<circle cx="{p[0]:.3f}" cy="{p[1]:.3f}" r="{r}" '
                 f'stroke="{col}" stroke-width="{w}" fill="{fill}"/>')

    def arc_arrow(self, ctr, r, a1, a2, col, w=0.55):
        """Circular arrow from angle a1 to a2 (deg, CCW positive)."""
        sgn = 1 if a2 > a1 else -1
        L = 2.4
        da = math.degrees(0.8 * L / r)
        pt = lambda ang: (ctr[0] + r * math.cos(math.radians(ang)),
                          ctr[1] - r * math.sin(math.radians(ang)))
        p1, p2 = pt(a1), pt(a2 - sgn * da)
        large = 1 if abs(a2 - sgn * da - a1) > 180 else 0
        sweep = 0 if sgn > 0 else 1
        self.path(f"M{p1[0]:.3f},{p1[1]:.3f} A{r},{r} 0 {large} {sweep} "
                  f"{p2[0]:.3f},{p2[1]:.3f}", col, w)
        tip, base = pt(a2), pt(a2 - sgn * 1.2 * da)
        self.head(tip, unit(tip[0] - base[0], tip[1] - base[1]), col, L, 0.95)

    def hdim(self, x1, x2, y, label, ext=(), size=3.3, col="#000"):
        """Horizontal dimension line at height y; ext = [(x, y_from), ...]."""
        for ex, ey in ext:
            self.line((ex, ey), (ex, y + (1.5 if y > ey else -1.5)), col, 0.18)
        self.line((x1 + 1.5, y), (x2 - 1.5, y), col, 0.18)
        self.head((x1, y), (-1, 0), col, 1.8, 0.55)
        self.head((x2, y), (1, 0), col, 1.8, 0.55)
        self.text(((x1 + x2) / 2, y - 2.2), label, size, col=col)

    def vdim(self, y1, y2, x, label, ext=(), size=3.3, col="#000", side=1):
        for ex, ey in ext:
            self.line((ex, ey), (x + 1.5 * side, ey), col, 0.18)
        top, bot = min(y1, y2), max(y1, y2)
        self.line((x, top + 1.5), (x, bot - 1.5), col, 0.18)
        self.head((x, top), (0, -1), col, 1.8, 0.55)
        self.head((x, bot), (0, 1), col, 1.8, 0.55)
        self.text((x + 1.2 * side, (y1 + y2) / 2), label, size,
                  anchor="start" if side > 0 else "end", col=col)

    def ground(self, p, q, side=1, n=None, col="#000"):
        """Support surface p-q hatched on its left (side=1) / right side."""
        d = unit(q[0] - p[0], q[1] - p[1])
        nrm = (d[1] * side, -d[0] * side)          # hatch side normal
        L = math.hypot(q[0] - p[0], q[1] - p[1])
        n = n or max(3, int(L / 1.6))
        self.line(p, q, col, 0.45)
        for i in range(n + 1):
            s = i * L / n
            o = (p[0] + d[0] * s, p[1] + d[1] * s)
            hd = unit(nrm[0] - d[0], nrm[1] - d[1])
            self.line(o, (o[0] + 1.6 * hd[0], o[1] + 1.6 * hd[1]), col, 0.2)

    def svg(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}mm" '
                f'height="{self.h}mm" viewBox="0 0 {self.w} {self.h}" '
                f'font-family="{FONT}">' + "".join(self.el) + "</svg>")


def axes(f, o, L=8):
    f.arrow(o, (o[0] + L, o[1]), "#000", 0.25, 1.8, 0.6)
    f.arrow(o, (o[0], o[1] - L), "#000", 0.25, 1.8, 0.6)
    f.text((o[0] + L + 1.5, o[1]), "x", 3.2, "start")
    f.text((o[0] + 1.4, o[1] - L + 0.5), "y", 3.2, "start")


# --------------------------------------------------- shared structure ---
K_LEN = 100.0                               # 1:10 -> 100 mm per m


def make_T(ox, oy):
    return lambda x, y: (ox + K_LEN * x, oy - K_LEN * y)


def draw_frame(f, T, light=False):
    pts = [T(0, 0), T(0, a), T(xD, a)]
    if light:
        f.polyline(pts, "#999", 1.0)
    else:
        f.polyline(pts, "#111", 1.5)
        f.polyline(pts, "#8a8a8a", 0.6)


def draw_supports(f, T, light=False):
    col = "#999" if light else "#000"
    A, B = T(0, 0), T(xB, yB)
    # roller at A on a surface inclined at 45 deg (normal = (1, 1)/sqrt2)
    t = (1 / math.sqrt(2), 1 / math.sqrt(2))      # screen dir of (1,-1)
    off = (-0.9 / math.sqrt(2), 0.9 / math.sqrt(2))
    p = (A[0] + off[0] - 6 * t[0], A[1] + off[1] - 6 * t[1])
    q = (A[0] + off[0] + 5 * t[0], A[1] + off[1] + 5 * t[1])
    f.ground(p, q, side=-1, col=col)
    f.circle(A, 0.75, col)
    # hinge at B
    f.polyline([B, (B[0] - 3.5, B[1] + 5.5), (B[0] + 3.5, B[1] + 5.5)], col, 0.4,
               "#fff" if not light else "none", close=True)
    f.ground((B[0] + 5, B[1] + 5.5), (B[0] - 5, B[1] + 5.5), side=1, col=col)
    f.circle(B, 1.1, col)


def draw_loads(f, T, m0_on=True, values=False):
    C, B, D = T(0, a), T(xB, yB), T(xD, a)
    v = (lambda s: s) if values else (lambda s: s.split("|")[0])
    # F0 -> along the beam axis, applied at the corner C
    f.arrow((C[0] - 17, C[1]), (C[0] - 0.9, C[1]), BLUE, 0.6)
    if values:
        f.text((C[0] - 9, C[1] + 3.4), "F_0| = 25 kN", 3.4)
    else:
        f.text((C[0] - 10, C[1] - 3.2), "F_0", 3.4)
    # F1 down at x = a
    X1 = T(a, a)
    f.arrow((X1[0], X1[1] - 16), (X1[0], X1[1] - 0.9), BLUE, 0.6)
    f.text((X1[0] + 1.3, X1[1] - 12), v("F_1| = 30 kN"), 3.4, "start")
    # triangular load, p_max at B -> 0 at D
    hp = 14.0
    top = (B[0], B[1] - 0.8 - hp)
    n = 22
    for i in range(1, n):
        x = B[0] + (D[0] - B[0]) * i / n
        h = hp * (1 - i / n)
        f.line((x, B[1] - 0.8), (x, B[1] - 0.8 - h), "#aaa", 0.2)
    f.polyline([(B[0], B[1] - 0.8), top, (D[0], D[1] - 0.8)], "#000", 0.35)
    f.arrow((B[0] + 4, top[1] + 3), (B[0] + 4, B[1] - 1.5), BLUE, 0.6)
    f.text((B[0] + 6, top[1] + 4.5), "p", 3.6, "start")
    if values:
        f.text((B[0] - 1.5, top[1] + 1.5), "p_{max}| = 80 kN/m", 3.2, "end")
    if m0_on:
        f.arc_arrow(C, 5.2, 150, -25, BLUE)
        if values:
            f.text((C[0] - 4.5, C[1] - 7.5), "M_0| = 1.9 kNm", 3.4, "end")
        else:
            f.text((C[0] + 6.5, C[1] - 6.3), "M_0", 3.4, "start")
        f.arc_arrow(D, 5.2, 205, 385, BLUE)
        f.text((D[0] - 2, D[1] + 9.5), v("2M_0| = 3.8 kNm"), 3.4, "middle")


# ------------------------------------------- Fig 1: scaled structure ---
def fig_structure():
    f = Fig(186, 80)
    T = make_T(26, 62)
    A, C, B, D = T(0, 0), T(0, a), T(xB, yB), T(xD, a)
    draw_supports(f, T)
    draw_frame(f, T)
    draw_loads(f, T)
    # 45 deg annotation at A
    r = 9
    pa = (A[0] + r * math.cos(math.radians(90)), A[1] - r * math.sin(math.radians(90)))
    pb = (A[0] + r * math.cos(math.radians(135)), A[1] - r * math.sin(math.radians(135)))
    f.line(A, (A[0] - 11 / math.sqrt(2), A[1] - 11 / math.sqrt(2)), "#000", 0.2)
    f.path(f"M{pa[0]:.3f},{pa[1]:.3f} A{r},{r} 0 0 0 {pb[0]:.3f},{pb[1]:.3f}", "#000", 0.2)
    f.text((A[0] - 6.3, A[1] - 11.5), "|45°", 3.0)
    f.text((A[0] - 3.5, A[1] + 5), "A", 3.8)
    f.text((B[0], B[1] + 11), "B", 3.8)
    f.text((C[0] - 2.5, C[1] + 4), "C", 3.4, "end")
    f.text((D[0] + 2, D[1] - 3.5), "D", 3.4, "start")
    # dimensions
    yd = C[1] - 31
    X1 = T(a, a)
    f.hdim(C[0], X1[0], yd, "a| = 0.2 m", ext=[(C[0], C[1] - 8)])
    f.hdim(X1[0], B[0], yd, "c| = 0.5 m", ext=[(X1[0], X1[1] - 17)])
    f.hdim(B[0], D[0], yd, "b| = 0.7 m", ext=[(B[0], B[1] - 17), (D[0], D[1] - 3)])
    f.vdim(A[1], C[1], A[0] + 13, "a", ext=[(A[0] + 1.5, A[1])])
    axes(f, (T(1.02, 0)[0], A[1] + 6))
    # scale bar 0 ... 0.5 m
    x0, yb = T(0.16, 0)[0], A[1] + 9
    f.line((x0, yb), (x0 + 50, yb), "#000", 0.3)
    for i in range(6):
        f.line((x0 + 10 * i, yb - 1), (x0 + 10 * i, yb + 1), "#000", 0.25)
    f.text((x0, yb + 3.4), "|0", 2.9)
    f.text((x0 + 50, yb + 3.4), "|0.5 m", 2.9)
    f.text((x0 + 25, yb + 3.6), "|length scale 1:10", 2.9)
    return f.svg()


# ------------------------------------------ Fig 2: free-body diagram ---
def fig_fbd():
    f = Fig(186, 74)
    T = make_T(30, 52)
    A, C, B, D = T(0, 0), T(0, a), T(xB, yB), T(xD, a)
    draw_frame(f, T)
    draw_loads(f, T, values=True)
    # resultant of the distributed load
    Xp = T(xP, a)
    f.arrow((Xp[0], Xp[1] - 21), (Xp[0], Xp[1] - 0.9), PURPLE, 0.45, dash="1.6,0.9")
    f.text((Xp[0] + 1.3, Xp[1] - 18.5), "P| = 28 kN", 3.3, "start", PURPLE)
    f.hdim(B[0], Xp[0], B[1] - 25, "b/3", ext=[(B[0], B[1] - 17), (Xp[0], Xp[1] - 22)],
           col=PURPLE, size=3.0)
    # reactions
    f.line((A[0] - 10, A[1] + 10), (A[0] + 14, A[1] - 14), RED, 0.25, dash="2.2,0.7,0.4,0.7")
    f.text((A[0] + 4, A[1] - 3), "|line of A: 45°, ⊥ surface", 2.8, "start", RED)
    f.arrow((A[0] - 13, A[1]), (A[0] - 0.9, A[1]), RED, 0.6)
    f.text((A[0] - 11, A[1] - 2.8), "A_x", 3.5, col=RED)
    f.arrow((A[0], A[1] + 13), (A[0], A[1] + 0.9), RED, 0.6)
    f.text((A[0] + 1.6, A[1] + 10), "A_y", 3.5, "start", RED)
    f.text((A[0] - 2, A[1] + 4), "A", 3.6, "end")
    f.arrow((B[0] - 13, B[1]), (B[0] - 1.2, B[1]), RED, 0.6)
    f.text((B[0] - 8, B[1] - 3.2), "B_x", 3.5, col=RED)
    f.arrow((B[0], B[1] + 13), (B[0], B[1] + 1.2), RED, 0.6)
    f.text((B[0] + 1.6, B[1] + 10), "B_y", 3.5, "start", RED)
    f.circle(B, 0.9)
    f.text((B[0] - 2, B[1] + 4.5), "B", 3.6, "end")
    f.text((C[0] + 2, C[1] + 4), "C", 3.4, "start")
    f.text((D[0] + 2, D[1] - 3.5), "D", 3.4, "start")
    axes(f, (T(1.12, 0)[0], A[1] + 4))
    return f.svg()


# --------------------------- Fig 3: three-force structural diagram ---
def fig_three_force():
    f = Fig(186, 112)
    T = make_T(24, 65)
    A, C, B, D = T(0, 0), T(0, a), T(xB, yB), T(xD, a)
    draw_supports(f, T, light=True)
    draw_frame(f, T, light=True)
    X1, Xp, Sp, Kp = T(a, a), T(xP, a), T(*S), T(*K)
    # active loads (M0 = 0)
    f.arrow((C[0] - 15, C[1]), (C[0] - 0.9, C[1]), BLUE, 0.5)
    f.text((C[0] - 9, C[1] - 3), "F_0", 3.4, col=BLUE)
    f.arrow((X1[0], X1[1] - 13), (X1[0], X1[1] - 0.8), BLUE, 0.5)
    f.text((X1[0] - 1.3, X1[1] - 10), "F_1", 3.4, "end", BLUE)
    f.arrow((Xp[0], Xp[1] - 13), (Xp[0], Xp[1] - 0.8), BLUE, 0.5)
    f.text((Xp[0] + 1.3, Xp[1] - 10), "P", 3.4, "start", BLUE)
    # lines of action of F1 and P, rope polygon
    Q1p, Q2p, Tp = T(*Q1), T(*Q2), T(*T_pt)
    f.line((X1[0], X1[1] + 1), (X1[0], Q1p[1] + 4), GREY, 0.2, "1.2,0.8")
    f.line((Xp[0], Xp[1] + 1), (Xp[0], Q2p[1] + 4), GREY, 0.2, "1.2,0.8")
    left = T(a - 0.11, y1 - s0 * 0.11)
    right = T(xP + 0.11, Q2[1] + s2 * 0.11)
    f.line(left, Tp, GREEN, 0.3)
    f.line(Q1p, Q2p, GREEN, 0.3)
    f.line(right, Tp, GREEN, 0.3)
    f.text((left[0] - 0.8, left[1] - 1.5), "0", 3.2, "end", GREEN)
    f.text((0.7 * Q1p[0] + 0.3 * Q2p[0], 0.7 * Q1p[1] + 0.3 * Q2p[1] - 2.2), "1", 3.2, col=GREEN)
    f.text((right[0] + 0.8, right[1] - 1.5), "2", 3.2, "start", GREEN)
    for q in (Q1p, Q2p):
        f.circle(q, 0.5, GREEN, GREEN)
    f.circle(Tp, 0.6, GREEN, GREEN)
    f.text((Tp[0] + 1.6, Tp[1] + 2.4), "T", 3.3, "start", GREEN)
    # line of F1 + P through T, up to S on the beam axis
    f.line(Tp, Sp, PURPLE, 0.3, "1.6,0.9")
    f.text((Tp[0] + 1.5, Tp[1] - 17), "F_1| + P = 58 kN", 3.1, "start", PURPLE)
    f.hdim(A[0], Sp[0], Tp[1] + 7, "|0.554 m", ext=[(A[0], A[1] + 7), (Sp[0], Tp[1] + 1)],
           size=3.0)
    # line of R through S
    up, dn = T(*(S[0] - 0.29 * Rx / -Ry, a + 0.29)), T(*(S[0] + 0.14 * Rx / -Ry, a - 0.14))
    f.line(dn, up, PURPLE, 0.3, "3,0.8")
    Rd = unit(Rx, -Ry)                 # screen direction of R
    f.arrow((Sp[0] - 15 * Rd[0], Sp[1] - 15 * Rd[1]), (Sp[0] - 0.8 * Rd[0], Sp[1] - 0.8 * Rd[1]),
            PURPLE, 0.55)
    f.text((Sp[0] - 6.5, Sp[1] - 9), "R", 3.6, "end", PURPLE)
    f.circle(Sp, 0.6, PURPLE, PURPLE)
    f.text((Sp[0] - 1.5, Sp[1] + 3.2), "S", 3.3, "end", PURPLE)
    # line of A (45 deg through A) and line of B (through B and K)
    endA = T(0.53, 0.53)
    f.line(A, endA, RED, 0.3, "2.2,0.7,0.4,0.7")
    f.text((endA[0] + 1, endA[1] - 1), "line of A", 3.0, "start", RED)
    dBK = unit(K[0] - xB, K[1] - yB)
    endB = T(K[0] + 0.1 * dBK[0], K[1] + 0.1 * dBK[1])
    startB = T(xB - 0.06 * dBK[0], yB - 0.06 * dBK[1])
    f.line(startB, endB, RED, 0.3, "2.2,0.7,0.4,0.7")
    f.text((endB[0] - 1, endB[1] - 1), "line of B", 3.0, "end", RED)
    f.circle(Kp, 0.75, RED, RED)
    f.text((Kp[0] + 2.6, Kp[1] + 0.2), "K", 3.6, "start", RED)
    f.text((Kp[0] - 3, Kp[1] + 0.2), f"|({K[0]:.3f}; {K[1]:.3f}) m", 2.8, "end", RED)
    f.text((A[0] - 2.5, A[1] + 4.5), "A", 3.6, "end")
    f.text((B[0] + 6, B[1] + 3.5), "B", 3.6, "start")
    f.text((C[0] - 2.5, C[1] + 4), "C", 3.3, "end")
    return f.svg()


# --------------------------------------- Fig 3b: pole figure (rays) ---
def fig_pole():
    f = Fig(66, 80)
    k = 1.0                                     # 1 mm per kN (1 cm = 10 kN)
    o = (12, 10)
    p1, p2, p3 = o, (o[0], o[1] + k * F1), (o[0], o[1] + k * (F1 + P))
    O = (o[0] + k * H, o[1] + k * half)
    f.arrow(p1, p2, BLUE, 0.5)
    f.arrow(p2, p3, BLUE, 0.5)
    f.text((p1[0] - 1.5, (p1[1] + p2[1]) / 2), "F_1", 3.3, "end", BLUE)
    f.text((p2[0] - 1.5, (p2[1] + p3[1]) / 2), "P", 3.3, "end", BLUE)
    for i, p in enumerate((p1, p2, p3)):
        f.line(O, p, GREEN, 0.25, "1.4,0.8")
        m = (0.55 * O[0] + 0.45 * p[0], 0.55 * O[1] + 0.45 * p[1])
        f.text((m[0], m[1] - 2), str(i), 3.1, col=GREEN)
    f.circle(O, 0.7, GREEN, GREEN)
    f.text((O[0] + 1.8, O[1]), "O", 3.4, "start", GREEN)
    f.hdim(o[0], O[0], o[1] + k * (F1 + P) + 6, f"H| = {H:.0f} kN",
           ext=[(O[0], O[1] + 1.5)], size=3.0, col=GREEN)
    f.text((o[0] + 22, 3.5), "|1 cm ≙ 10 kN", 2.9)
    return f.svg()


# --------------------------------------------- Fig 4: force diagram ---
FK = 2.0                                        # mm per kN (1 cm = 5 kN)


def fig_force():
    f = Fig(150, 140)
    o = (40, 12)
    P_ = lambda fx, fy: (o[0] + FK * fx, o[1] - FK * fy)
    Ax, Ay, Bx, By = R2
    p0, p1, p2, p3 = P_(0, 0), P_(F0, 0), P_(F0, -F1), P_(F0, -F1 - P)
    p4 = P_(F0 + Ax, -F1 - P + Ay)
    # construction: parallels to the A line (from 3) and to BK (from 0)
    dA = unit(1, -1)
    f.line(p3, (p3[0] + 62 * dA[0], p3[1] + 62 * dA[1]), RED, 0.18, "1,0.8")
    dB = unit(xB - K[0], -(yB - K[1]))
    f.line(p0, (p0[0] + 128 * dB[0], p0[1] + 128 * dB[1]), RED, 0.18, "1,0.8")
    # components of A2 and B2
    f.line(p3, (p4[0], p3[1]), GREY, 0.2, "0.8,0.6")
    f.line((p4[0], p3[1]), p4, GREY, 0.2, "0.8,0.6")
    f.text(((p3[0] + p4[0]) / 2, p3[1] + 3), f"A_{{2x}}| ≈ {Ax:.1f} kN", 2.9, col=GREY)
    f.text((p4[0] + 1.3, (p3[1] + p4[1]) / 2), f"A_{{2y}}| ≈ {Ay:.1f} kN", 2.9, "start", GREY)
    f.line(p4, (p0[0], p4[1]), GREY, 0.2, "0.8,0.6")
    f.text((p0[0] + 20, p4[1] + 3.2), f"B_{{2x}}| ≈ {kN(Bx, 1)} kN", 2.9, col=GREY)
    f.line(p0, (p0[0], p4[1]), GREY, 0.2, "0.8,0.6")
    f.text((p0[0] - 1.3, (p0[1] + p4[1]) / 2), f"B_{{2y}}| ≈ {By:.1f} kN", 2.9, "end", GREY)
    # load polygon and closing triangle
    f.arrow(p0, p1, BLUE, 0.55)
    f.arrow(p1, p2, BLUE, 0.55)
    f.arrow(p2, p3, BLUE, 0.55)
    f.arrow(p0, p3, PURPLE, 0.45, dash="2,0.8")
    f.arrow(p3, p4, RED, 0.65)
    f.arrow(p4, p0, RED, 0.65)
    f.text(((p0[0] + p1[0]) / 2, p0[1] - 2.6), f"F_0| = {F0:.0f} kN", 3.2, col=BLUE)
    f.text((p1[0] + 1.4, (p1[1] + p2[1]) / 2), f"F_1| = {F1:.0f} kN", 3.2, "start", BLUE)
    f.text((p2[0] + 1.4, p2[1] + 12), f"P| = {P:.0f} kN", 3.2, "start", BLUE)
    mR = ((p0[0] + p3[0]) / 2, (p0[1] + p3[1]) / 2)
    f.text((mR[0] - 2.2, mR[1] + 2), "R", 3.6, "end", PURPLE)
    mA = ((p3[0] + p4[0]) / 2, (p3[1] + p4[1]) / 2)
    f.text((mA[0] + 2, mA[1] + 2.6), "A_2", 3.6, "start", RED)
    mB = ((p4[0] + p0[0]) / 2, (p4[1] + p0[1]) / 2)
    f.text((mB[0] + 2.2, mB[1] - 2.2), "B_2", 3.6, "start", RED)
    for p in (p0, p1, p2, p3, p4):
        f.circle(p, 0.45, "#000", "#000")
    f.text((p0[0] - 1.5, p0[1] - 2), "0", 3.0, "end")
    f.text((p1[0] + 1.5, p1[1] - 2), "1", 3.0, "start")
    f.text((p2[0] - 1.5, p2[1]), "2", 3.0, "end")
    f.text((p3[0] - 1.5, p3[1] + 2), "3", 3.0, "end")
    f.text((p4[0] + 1.6, p4[1] - 1.5), "4", 3.0, "start")
    f.text((p3[0] + 9, p3[1] - 1.8), "|45°", 2.7, col=RED)
    # force scale bar 0 ... 20 kN
    x0, yb = o[0], 136
    f.line((x0, yb), (x0 + 40, yb), "#000", 0.3)
    for i in range(5):
        f.line((x0 + 10 * i, yb - 1), (x0 + 10 * i, yb + 1), "#000", 0.25)
    f.text((x0, yb - 3), "|0", 2.9)
    f.text((x0 + 40, yb - 3), "|20 kN", 2.9)
    f.text((x0 + 44, yb), "|force scale 1 cm ≙ 5 kN", 2.9, "start")
    return f.svg()


# ------------------------------------------------------------- report ---
def kN(v, d=3):
    return f"{v:.{d}f}".replace("-", "−")


def build_html():
    A1x, A1y, B1x, B1y = R1
    A2x, A2y, B2x, B2y = R2
    mag = lambda x, y: math.hypot(x, y)
    ang = lambda x, y: math.degrees(math.atan2(y, x))
    Rang = math.degrees(math.atan2(-Ry, Rx))
    # true-scale lengths for hand drawing
    mm = lambda v: v * FK
    A2m, B2m = mag(A2x, A2y), mag(B2x, B2y)
    graph = [round(v, 1) for v in R2]

    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>Statics HW2 solution</title>
<style>
@page {{ size: A4; margin: 12mm; }}
html {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
body {{ font-family: {FONT}; font-size: 10.5pt; line-height: 1.38; color: #111;
       background: #fff; margin: 0; }}
h1 {{ font-size: 17pt; margin: 0 0 1mm; }}
h2 {{ font-size: 12.5pt; margin: 5mm 0 1.5mm; border-bottom: 0.3mm solid #999; }}
h3 {{ font-size: 11pt; margin: 3mm 0 1mm; }}
p, li {{ margin: 1mm 0; }}
.sub {{ color: #555; margin-bottom: 3mm; }}
figure {{ margin: 2mm 0 3mm; break-inside: avoid; }}
figcaption {{ font-size: 9pt; color: #444; margin-top: 0.5mm; }}
.row {{ display: flex; gap: 4mm; align-items: flex-start; break-inside: avoid; }}
.col {{ flex: 1; }}
h2, h3 {{ break-after: avoid; }}
.eq {{ margin: 1.2mm 0 1.2mm 6mm; }}
.res {{ font-weight: bold; }}
table {{ border-collapse: collapse; margin: 2mm 0; break-inside: avoid; }}
td, th {{ border: 0.25mm solid #444; padding: 1mm 2.2mm; text-align: center; }}
th {{ background: #eee; font-weight: normal; }}
td.l {{ text-align: left; }}
.note {{ font-size: 9.5pt; color: #333; }}
.pb {{ break-before: page; }}
ul {{ padding-left: 6mm; margin: 1mm 0; }}
</style></head><body>

<h1>Statics &ndash; 2nd homework: worked solution</h1>
<div class="sub">Data: a = {a} m, b = {b} m, c = {c} m, F<sub>1</sub> = {F1:.0f} kN,
F<sub>0</sub> = {F0:.0f} kN, p<sub>max</sub> = {pmax:.0f} kN/m, M<sub>0</sub> = {M0} kNm.
Coordinates: origin at A, x to the right, y up; moments positive counter-clockwise.</div>

<h2>Reading the sketch</h2>
<ul>
<li><b>A &ndash; roller</b> on a surface inclined at 45&deg;. A roller can only push
perpendicular to its surface, so the reaction acts along the 45&deg; line through A
(direction (1;&nbsp;1)/&radic;2): <b>A<sub>x</sub> = A<sub>y</sub></b>, one unknown.</li>
<li><b>B &ndash; hinge</b>: two unknowns, B<sub>x</sub> and B<sub>y</sub>.
Three unknowns, three equilibrium equations: the structure is statically determinate.</li>
<li>Points: A(0;&nbsp;0), corner C(0;&nbsp;{a}), B({xB:.1f};&nbsp;{yB}), free end D({xD:.1f};&nbsp;{a}).</li>
<li>F<sub>0</sub> = 25 kN acts at C in +x, along the beam axis. M<sub>0</sub> = 1.9 kNm at C is
<b>clockwise</b>. F<sub>1</sub> = 30 kN acts downward at x = a. 2M<sub>0</sub> = 3.8 kNm at D is <b>counter-clockwise</b>.</li>
<li>Triangular load: p<sub>max</sub> at B, zero at D. Its resultant is
P = &frac12;&middot;p<sub>max</sub>&middot;b = &frac12;&middot;80&middot;0.7 = <b>{P:.0f} kN</b> (downward),
acting b/3 = {b/3:.4f} m right of B, at x<sub>P</sub> = a + c + b/3 = {xP:.4f} m.</li>
</ul>

<h2>1. Scaled diagram of the structure</h2>
<figure>{fig_structure()}
<figcaption>Fig. 1 &ndash; Structure at length scale 1:10 (1 cm &#8793; 0.1 m). Load arrows are
symbolic (not to force scale). Print at 100&nbsp;% (no &ldquo;fit to page&rdquo;) to keep the scale.</figcaption></figure>

<h3>Key lengths for drawing by hand (true scale)</h3>
<ul class="note">
<li>Structure, 1:10: a = 20 mm, c = 50 mm, b = 70 mm. P is {b/3*K_LEN:.1f} mm right of B.
S is {xS*K_LEN:.1f} mm right of A&rsquo;s vertical, on the beam axis. K is ({K[0]*K_LEN:.1f}; {K[1]*K_LEN:.1f}) mm from A.</li>
<li>Force diagram, 1 cm &#8793; 5 kN: F<sub>0</sub> = {mm(F0):.0f} mm &rarr;, F<sub>1</sub> = {mm(F1):.0f} mm &darr;,
P = {mm(P):.0f} mm &darr;, R = {mm(R_mag):.1f} mm. A<sub>2</sub> = {mm(A2m):.1f} mm at 45&deg;.
B<sub>2</sub> = {mm(B2m):.1f} mm at {180 - BK_angle:.1f}&deg; above the &minus;x direction.</li>
</ul>

<h2>2. Free-body diagram and reaction forces (M<sub>0</sub> = {M0} kNm)</h2>
<figure>{fig_fbd()}
<figcaption>Fig. 2 &ndash; Free-body diagram: supports replaced by A<sub>x</sub>, A<sub>y</sub>
(with A<sub>x</sub> = A<sub>y</sub>) and B<sub>x</sub>, B<sub>y</sub>, all assumed positive.
The distributed load is replaced by its resultant P (dashed) for the equations.</figcaption></figure>

<p>Moment about B. This eliminates B<sub>x</sub> and B<sub>y</sub>. A lies at (&minus;(a+c); &minus;a)
from B, so the moment of A about B is a&middot;A<sub>x</sub> &minus; (a+c)&middot;A<sub>y</sub> = &minus;c&middot;A<sub>1</sub>
(with A<sub>x</sub> = A<sub>y</sub> = A<sub>1</sub>). F<sub>0</sub> passes through B, so it has no moment about B.</p>
<div class="eq">&Sigma;M<sub>B</sub> = &minus;c&middot;A<sub>1</sub> + c&middot;F<sub>1</sub> &minus; (b/3)&middot;P &minus; M<sub>0</sub> + 2M<sub>0</sub> = 0</div>
<div class="eq">&minus;0.5&middot;A<sub>1</sub> + 0.5&middot;30 &minus; 0.2333&middot;28 + 1.9 = 0
&nbsp;&rArr;&nbsp; A<sub>1</sub> = 30 &minus; 13.067 + 3.8 = <span class="res">{kN(A1x)} kN</span></div>
<div class="eq">&rArr; <span class="res">A<sub>1x</sub> = A<sub>1y</sub> = {kN(A1x)} kN</span>,
&nbsp; |A<sub>1</sub>| = {kN(mag(A1x, A1y), 2)} kN (up-right at 45&deg;)</div>
<div class="eq">&Sigma;F<sub>x</sub> = A<sub>1x</sub> + F<sub>0</sub> + B<sub>1x</sub> = 0
&nbsp;&rArr;&nbsp; <span class="res">B<sub>1x</sub> = &minus;25 &minus; {A1x:.3f} = {kN(B1x)} kN</span> (points left)</div>
<div class="eq">&Sigma;F<sub>y</sub> = A<sub>1y</sub> &minus; F<sub>1</sub> &minus; P + B<sub>1y</sub> = 0
&nbsp;&rArr;&nbsp; <span class="res">B<sub>1y</sub> = 30 + 28 &minus; {A1y:.3f} = {kN(B1y)} kN</span></div>
<div class="eq">|B<sub>1</sub>| = {kN(mag(B1x, B1y), 2)} kN, at {ang(B1x, B1y):.1f}&deg; from +x.</div>
<p class="note">Check with &Sigma;M<sub>A</sub>:
&minus;a&middot;F<sub>0</sub> &minus; a&middot;F<sub>1</sub> &minus; x<sub>P</sub>&middot;P &minus; M<sub>0</sub> + 2M<sub>0</sub>
+ (a+c)&middot;B<sub>1y</sub> &minus; a&middot;B<sub>1x</sub>
= &minus;5 &minus; 6 &minus; 26.133 + 1.9 + {xB*B1y:.3f} + {-a*B1x:.3f} = 0 &#10003;</p>

<h2>3. Case M<sub>0</sub> = 0</h2>
<h3>Equilibrium equations again (for the comparison)</h3>
<div class="eq">A<sub>2</sub> = F<sub>1</sub> &minus; P&middot;b/(3c) = 30 &minus; 13.067 =
<span class="res">{kN(A2x)} kN</span> &nbsp;&rArr;&nbsp; <span class="res">A<sub>2x</sub> = A<sub>2y</sub> = {kN(A2x)} kN</span>,
|A<sub>2</sub>| = {kN(mag(A2x, A2y), 2)} kN</div>
<div class="eq"><span class="res">B<sub>2x</sub> = &minus;25 &minus; {A2x:.3f} = {kN(B2x)} kN</span>, &nbsp;
<span class="res">B<sub>2y</sub> = 58 &minus; {A2y:.3f} = {kN(B2y)} kN</span>, &nbsp;
|B<sub>2</sub>| = {kN(mag(B2x, B2y), 2)} kN at {ang(B2x, B2y):.1f}&deg;</div>

<h3>(a) Three-force equilibrium, by drawing</h3>
<div class="row"><div class="col">
<p><b>Step 1: replace the active loads with one resultant R.</b> F<sub>1</sub> and P are parallel.
Their resultant is 58 kN downward. Find its line with a rope (funicular) polygon:</p>
<ul>
<li>Draw the load line F<sub>1</sub>, P (Fig. 3b) and pick any pole O. The figure uses H = {H:.0f} kN at mid-height. Draw rays 0, 1, 2.</li>
<li>In the structure (Fig. 3), draw rope segment 0 &#8741; ray 0 up to the line of F<sub>1</sub>. Continue with 1 &#8741; ray 1 to the
line of P, then 2 &#8741; ray 2. The first and last segments meet at T. The vertical line through T is the
line of F<sub>1</sub>&nbsp;+&nbsp;P, at x = {xS:.3f} m.</li>
<li>Check (Varignon): x = (F<sub>1</sub>&middot;a + P&middot;x<sub>P</sub>)/(F<sub>1</sub>+P) = (6 + 26.133)/58 = {xS:.4f} m.</li>
</ul></div>
<figure>{fig_pole()}
<figcaption>Fig. 3b &ndash; Load line of F<sub>1</sub>, P<br>with pole O, rays 0, 1, 2.</figcaption></figure>
</div>
<p>F<sub>0</sub> acts along the beam axis (y = a). It meets the line of F<sub>1</sub>&nbsp;+&nbsp;P at
<b>S({xS:.3f}; {a})</b>, so R passes through S:
R = F<sub>0</sub> + F<sub>1</sub> + P = (25; &minus;58) kN, |R| = {R_mag:.2f} kN, {Rang:.1f}&deg; below the horizontal.</p>
<p><b>Step 2: concurrency.</b> R, A and B are three non-parallel forces in equilibrium, so their lines of action meet in one
point. The line of A is the 45&deg; line through A. It meets the line of R at
<b>K({K[0]:.3f}; {K[1]:.3f}) m</b>. So the line of B is BK, at {BK_angle:.1f}&deg; from +x.</p>

<figure>{fig_three_force()}
<figcaption>Fig. 3 &ndash; Structural diagram for M<sub>0</sub> = 0 (length scale 1:10). Green: rope polygon for
F<sub>1</sub>, P. Purple: lines of F<sub>1</sub>+P and of R. Red: lines of the reactions, meeting at K.</figcaption></figure>

<p><b>Step 3: force diagram (Fig. 4, 1 cm &#8793; 5 kN).</b> Draw F<sub>0</sub> ({mm(F0):.0f} mm), F<sub>1</sub>
({mm(F1):.0f} mm) and P ({mm(P):.0f} mm) head to tail. Together they give R = 0&rarr;3 ({mm(R_mag):.1f} mm). From point 3, draw a
parallel to the line of A (45&deg;). From point 0, draw a parallel to BK. They meet at point 4. Going round the triangle head to tail:
3&rarr;4 is A<sub>2</sub> and 4&rarr;0 is B<sub>2</sub>.</p>

<figure>{fig_force()}
<figcaption>Fig. 4 &ndash; Force diagram for M<sub>0</sub> = 0 (1 cm &#8793; 5 kN):
R = {R_mag:.1f} kN, A<sub>2</sub> = {A2m:.1f} kN, B<sub>2</sub> = {B2m:.1f} kN.
Dashed red: the parallels to the line of A and to BK. Grey: components.</figcaption></figure>

<p>Measured on the force diagram: A<sub>2</sub> &asymp; {mm(A2m):.1f} mm &rarr; {A2m:.1f} kN,
with legs {mm(A2x):.1f} mm &rarr; A<sub>2x</sub> = A<sub>2y</sub> &asymp; {graph[0]:.1f} kN.
B<sub>2</sub> &asymp; {mm(B2m):.1f} mm &rarr; {B2m:.1f} kN, with legs {mm(-B2x):.1f} mm (to the left) and {mm(B2y):.1f} mm (up), so
B<sub>2x</sub> &asymp; {kN(graph[2], 1)} kN and B<sub>2y</sub> &asymp; {graph[3]:.1f} kN.</p>

<h3>(b) Comparison</h3>
<table>
<tr><th></th><th>A<sub>2x</sub> [kN]</th><th>A<sub>2y</sub> [kN]</th><th>B<sub>2x</sub> [kN]</th><th>B<sub>2y</sub> [kN]</th><th>|A<sub>2</sub>| [kN]</th><th>|B<sub>2</sub>| [kN]</th></tr>
<tr><td class="l">equilibrium equations</td><td>{kN(A2x)}</td><td>{kN(A2y)}</td><td>{kN(B2x)}</td><td>{kN(B2y)}</td><td>{kN(A2m, 2)}</td><td>{kN(B2m, 2)}</td></tr>
<tr><td class="l">force diagram</td><td>{kN(graph[0], 1)}</td><td>{kN(graph[1], 1)}</td><td>{kN(graph[2], 1)}</td><td>{kN(graph[3], 1)}</td><td>{A2m:.1f}</td><td>{B2m:.1f}</td></tr>
</table>
<p>The graphical and analytical results agree. The only difference is drawing accuracy:
&plusmn;0.5 mm on the diagram is &plusmn;0.25 kN, under 1&nbsp;%.
The graphical results also confirm the directions. A<sub>2</sub> points up-right (the roller pushes on the frame).
B<sub>2</sub> points up-left, so B<sub>2x</sub> &lt; 0.
Compared with case 1, the couples M<sub>0</sub> (clockwise) and 2M<sub>0</sub> (counter-clockwise) add up to +M<sub>0</sub>.
That extra M<sub>0</sub>/c = 3.8 kN is the whole difference in A, and therefore in B<sub>x</sub> and B<sub>y</sub>.</p>

<h2>Results</h2>
<table>
<tr><th>A<sub>1x</sub> [kN]</th><th>A<sub>1y</sub> [kN]</th><th>B<sub>1x</sub> [kN]</th><th>B<sub>1y</sub> [kN]</th>
<th>A<sub>2x</sub> [kN]</th><th>A<sub>2y</sub> [kN]</th><th>B<sub>2x</sub> [kN]</th><th>B<sub>2y</sub> [kN]</th></tr>
<tr><td>{kN(A1x, 2)}</td><td>{kN(A1y, 2)}</td><td>{kN(B1x, 2)}</td><td>{kN(B1y, 2)}</td>
<td>{kN(A2x, 2)}</td><td>{kN(A2y, 2)}</td><td>{kN(B2x, 2)}</td><td>{kN(B2y, 2)}</td></tr>
<tr><td colspan="4" class="l" style="text-align:right">From the force diagram:</td>
<td>{kN(graph[0], 1)}</td><td>{kN(graph[1], 1)}</td><td>{kN(graph[2], 1)}</td><td>{kN(graph[3], 1)}</td></tr>
</table>


</body></html>
"""


def main():
    out = HERE / "solution.html"
    out.write_text(build_html(), encoding="utf-8")
    print("wrote", out)
    for r, name in ((R1, "M0 = 1.9"), (R2, "M0 = 0  ")):
        print(f"{name}: Ax = Ay = {r[0]:.3f}  Bx = {r[2]:.3f}  By = {r[3]:.3f} kN")
    chrome = (shutil.which("chromium") or shutil.which("google-chrome")
              or next((str(p) for p in pathlib.Path("/opt/pw-browsers").glob(
                  "chromium-*/chrome-linux/chrome")), None))
    if chrome:
        pdf = HERE / "solution.pdf"
        subprocess.run([chrome, "--headless", "--no-sandbox", "--disable-gpu",
                        "--no-pdf-header-footer", f"--print-to-pdf={pdf}",
                        out.as_uri()], check=True, capture_output=True)
        print("wrote", pdf)


if __name__ == "__main__":
    main()
