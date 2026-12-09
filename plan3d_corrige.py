#!/usr/bin/env python3
# Rendu 3D corrigé du RDC LOT A 01 (VILLA CYMA, NICE CIMIEZ)
# conforme au plan 2D "PV A 01" (échelle ~57 pt/m extraite du PDF).
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection, Line3DCollection

S = 57.0  # pt par metre (plan PDF)
OX, OY = 150.0, 160.0  # origine pt -> metres

def M(px, py):
    return ((px - OX) / S, (py - OY) / S)

# ---------------------------------------------------------------- géométrie
ROOMS = {
    "CHAMBRE 1": dict(box=M(187, 173) + M(402, 349), color="#efd9b4", label="CHAMBRE 1\n10,95 m²"),
    "SEJOUR":    dict(box=M(253, 350) + M(543, 637), color="#f7f1dd", label="SEJOUR\n35,61 m²"),
    "HALL":      dict(box=M(546, 414) + M(644, 486), color="#e8e8e8", label=""),
    "SDE":       dict(box=M(556, 287) + M(642, 396), color="#cfe4f2", label="SDE\n3,27 m²"),
    "WC":        dict(box=M(596, 184) + M(642, 284), color="#cfe4f2", label="WC\n1,35 m²"),
    "ENTREE":    dict(box=M(556, 184) + M(596, 284), color="#efe9dc", label="ENTREE"),
    "CHAMBRE 2": dict(box=M(546, 488) + M(750, 641), color="#efd9b4", label="CHAMBRE 2\n8,98 m²"),
}
SEJOUR_L = M(405, 235) + M(543, 350)          # partie haute du séjour (L) + faux plafond
TERRASSE = M(150, 400) + M(310, 640)          # à l'ouest du séjour
JARDIN   = M(757, 250) + M(897, 470)          # à l'est du bâtiment
H = 2.5

# ---------------------------------------------------------------- helpers
def quad_pts(p0, p1, t0, t1, z0, z1, off0, off1):
    ax_ = np.array(p0, float); bx = np.array(p1, float)
    L = np.linalg.norm(bx - ax_); d = (bx - ax_) / L
    n = np.array([-d[1], d[0]])
    a = ax_ + d * t0 + n * off0; b = ax_ + d * t1 + n * off0
    c = ax_ + d * t1 + n * off1; e = ax_ + d * t0 + n * off1
    return [(*a, z0), (*b, z0), (*c, z0), (*e, z0)]

def flat_quad(x0, y0, x1, y1, z, color, ec="none", lw=0.0, alpha=1.0):
    ax.add_collection3d(Poly3DCollection([[(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]],
                       facecolors=color, edgecolors=ec, linewidths=lw, alpha=alpha))

def add_box(x0, y0, x1, y1, z0, z1, color, alpha=1.0, ec="k", lw=0.3):
    f = [[(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)],
         [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)],
         [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)],
         [(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)],
         [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)]]
    ax.add_collection3d(Poly3DCollection(f, facecolors=color, edgecolors=ec,
                                         linewidths=lw, alpha=alpha))

def wall(p0, p1, openings, thick=0.12, color="#e6e1d5"):
    ax_ = np.array(p0, float); bx = np.array(p1, float)
    L = np.linalg.norm(bx - ax_)
    cur = 0.0; segs = []
    for s, e, typ in sorted(openings):
        if s > cur: segs.append((cur, s, "plein"))
        segs.append((s, e, typ)); cur = e
    if cur < L: segs.append((cur, L, "plein"))
    for s, e, typ in segs:
        if typ == "plein":
            ax.add_collection3d(Poly3DCollection([quad_pts(p0, p1, s, e, 0, H, -thick/2, thick/2)],
                               facecolors=color, edgecolors="k", linewidths=0.4))
        elif typ == "porte":
            for z0, z1 in [(0, 0.06), (2.10, H)]:
                ax.add_collection3d(Poly3DCollection([quad_pts(p0, p1, s, e, z0, z1, -thick/2, thick/2)],
                                   facecolors="#b98d5a", edgecolors="k", linewidths=0.4))
            ax.add_collection3d(Poly3DCollection([quad_pts(p0, p1, s, e, 0.06, 2.10, thick/2, thick/2)],
                               facecolors="#c9a06a", edgecolors="k", linewidths=0.4))
        else:  # fenetre / pf
            zb, zt = (0.95, 2.10) if typ == "fenetre" else (0.0, 2.10)
            for z0, z1 in [(0, zb), (zt, H)]:
                if z1 > z0:
                    ax.add_collection3d(Poly3DCollection([quad_pts(p0, p1, s, e, z0, z1, -thick/2, thick/2)],
                                       facecolors=color, edgecolors="k", linewidths=0.4))
            ax.add_collection3d(Poly3DCollection([quad_pts(p0, p1, s, e, zb, zt, -thick/2, thick/2)],
                               facecolors="#bfe3f2", edgecolors="#5a8fa8", linewidths=0.7, alpha=0.55))

# ---------------------------------------------------------------- scène
fig = plt.figure(figsize=(16, 10), dpi=110)
ax = fig.add_subplot(111, projection="3d")
ax.set_proj_type("persp")
ax.computed_zorder = False  # ordre de dessin manuel (peintre)

gx0, gy0, gx1, gy1 = -3.5, -2.5, 15.0, 11.5

# 1) terrain
flat_quad(gx0, gy0, gx1, gy1, 0.0, "#d9d6cd")
# 2) jardin (est) + terrasse (ouest)
jx0, jy0, jx1, jy1 = JARDIN
flat_quad(jx0, jy0, jx1, jy1, 0.02, "#7fa860", ec="#5c7f45", lw=0.5)
tx0, ty0, tx1, ty1 = TERRASSE
flat_quad(tx0, ty0, tx1, ty1, 0.03, "#cbb99a", ec="#a08a67", lw=0.5)
for xx in np.arange(tx0 + 0.55, tx1, 0.55):
    ax.plot([xx, xx], [ty0, ty1], [0.035, 0.035], color="#a08a67", lw=0.4)
for yy in np.arange(ty0 + 0.55, ty1, 0.55):
    ax.plot([tx0, tx1], [yy, yy], [0.035, 0.035], color="#a08a67", lw=0.4)
# 3) sols des pièces
for name, r in ROOMS.items():
    x0, y0, x1, y1 = r["box"]
    flat_quad(x0, y0, x1, y1, 0.04, r["color"], ec="#9a9a9a", lw=0.4)
sx0, sy0, sx1, sy1 = SEJOUR_L
flat_quad(sx0, sy0, sx1, sy1, 0.04, ROOMS["SEJOUR"]["color"], ec="#9a9a9a", lw=0.4)

# 4) mobilier / végétation
# chambre 1
bx0, by0, bx1, by1 = ROOMS["CHAMBRE 1"]["box"]
add_box(bx0 + 0.15, by0 + 0.15, bx0 + 1.75, by0 + 2.1, 0.04, 0.52, "#c9885f")
add_box(bx0 + 0.15, by0 + 0.15, bx0 + 1.75, by0 + 0.65, 0.52, 0.64, "#e8e0d0")
add_box(bx1 - 0.55, by0 + 0.15, bx1 - 0.15, by0 + 0.55, 0.04, 0.45, "#a97c50")
add_box(bx1 - 0.55, by0 + 0.75, bx1 - 0.15, by0 + 1.15, 0.04, 0.45, "#a97c50")
# chambre 2
bx0, by0, bx1, by1 = ROOMS["CHAMBRE 2"]["box"]
add_box(bx1 - 1.6, by0 + 0.15, bx1 - 0.15, by0 + 2.0, 0.04, 0.52, "#c9885f")
add_box(bx1 - 1.6, by0 + 0.15, bx1 - 0.15, by0 + 0.65, 0.52, 0.64, "#e8e0d0")
add_box(bx0 + 0.12, by0 + 0.12, bx0 + 0.62, by1 - 0.12, 0.04, 2.0, "#a97c50")
# séjour
sx0, sy0, sx1, sy1 = ROOMS["SEJOUR"]["box"]
add_box(sx1 - 2.6, sy1 - 0.85, sx1 - 0.2, sy1 - 0.15, 0.04, 0.44, "#6f8fa8")
add_box(sx1 - 1.7, sy1 - 1.9, sx1 - 0.7, sy1 - 1.1, 0.04, 0.37, "#8a6f4d")
add_box(sx0 + 0.9, sy0 + 0.5, sx0 + 2.3, sy0 + 1.1, 0.04, 0.76, "#7a5c3e")
for cx in np.linspace(sx0 + 1.05, sx0 + 2.15, 3):
    add_box(cx - 0.18, sy0 + 1.25, cx + 0.18, sy0 + 1.7, 0.04, 0.47, "#7a5c3e")
# SDE : douche + lavabo
bx0, by0, bx1, by1 = ROOMS["SDE"]["box"]
add_box(bx1 - 0.85, by0 + 0.08, bx1 - 0.05, by0 + 0.88, 0.04, 0.08, "#bcd8e8", ec="#5a8fa8", lw=0.6)
add_box(bx1 - 0.72, by0 + 0.21, bx1 - 0.18, by0 + 0.75, 0.08, 1.9, "#cfe9f5", alpha=0.45, ec="#5a8fa8")
add_box(bx0 + 0.06, by1 - 0.5, bx0 + 0.5, by1 - 0.06, 0.04, 0.87, "#eeeeee")
# WC : cuvette + lave-mains
bx0, by0, bx1, by1 = ROOMS["WC"]["box"]
add_box(bx1 - 0.62, by1 - 0.68, bx1 - 0.12, by1 - 0.28, 0.04, 0.42, "#f5f5f5")
add_box(bx1 - 0.62, by1 - 0.28, bx1 - 0.12, by1 - 0.18, 0.37, 0.77, "#f5f5f5")
add_box(bx0 + 0.06, by0 + 0.3, bx0 + 0.32, by0 + 0.7, 0.62, 0.87, "#f5f5f5")
# hall : étagères (ETEL)
bx0, by0, bx1, by1 = ROOMS["HALL"]["box"]
add_box(bx0 + 0.03, by0 + 0.03, bx0 + 0.33, by1 - 0.03, 0.04, 1.9, "#b09a78")
# entree : paillasson
bx0, by0, bx1, by1 = ROOMS["ENTREE"]["box"]
flat_quad(bx0 + 0.06, by0 + 0.5, bx1 - 0.06, by0 + 1.1, 0.05, "#9a4f3f")
# terrasse : table + chaises
cxm, cym = (tx0 + tx1) / 2 + 0.15, (ty0 + ty1) / 2
add_box(cxm - 0.45, cym - 0.45, cxm + 0.45, cym + 0.45, 0.64, 0.72, "#a97c50")
add_box(cxm - 0.06, cym - 0.06, cxm + 0.06, cym + 0.06, 0.04, 0.64, "#7a5c3e")
for dx, dy in [(-0.75, 0), (0.75, 0), (0, -0.75), (0, 0.75)]:
    add_box(cxm + dx - 0.17, cym + dy - 0.17, cxm + dx + 0.17, cym + dy + 0.17, 0.04, 0.44, "#a97c50")
# jardin : arbres + arbustes
for (tx_, ty_, r_) in [(jx0 + 0.7, jy0 + 0.9, 0.5), (jx1 - 0.8, jy1 - 1.0, 0.42)]:
    add_box(tx_ - 0.06, ty_ - 0.06, tx_ + 0.06, ty_ + 0.06, 0.02, 1.5, "#6b4f2e", ec="none")
    u, v = np.mgrid[0:2*np.pi:14j, 0:np.pi:8j]
    ax.plot_surface(tx_ + r_*np.cos(u)*np.sin(v), ty_ + r_*np.sin(u)*np.sin(v),
                    1.55 + r_*np.cos(v), color="#4f7f3a", linewidth=0, alpha=0.95)
for (sx_, sy_) in [(jx0 + 0.6, jy1 - 0.5), (jx1 - 0.6, jy0 + 0.5), ((jx0+jx1)/2, (jy0+jy1)/2 + 0.4)]:
    add_box(sx_ - 0.22, sy_ - 0.22, sx_ + 0.22, sy_ + 0.22, 0.02, 0.47, "#5c8f45", ec="none")

# 5) murs
YN = M(0, 178)[1]; YS = M(0, 641)[1]; Y350 = M(0, 350)[1]
# nord : porte BTD
wall((M(187, 0)[0], YN), (M(757, 0)[0], YN),
     openings=[(M(556, 0)[0] - M(187, 0)[0], M(596, 0)[0] - M(187, 0)[0], "porte")])
# ouest : chambre 1 (VR + PF) puis façade vitrée séjour/terrasse (PF puis VR)
xw = M(180, 0)[0]
wall((xw, YN), (xw, Y350),
     openings=[(M(0, 210)[1] - YN, M(0, 245)[1] - YN, "fenetre"),
               (M(0, 262)[1] - YN, M(0, 330)[1] - YN, "pf")])
wall((xw, Y350), (xw, M(0, 500)[1]),
     openings=[(M(0, 420)[1] - Y350, M(0, 480)[1] - Y350, "pf")])
wall((xw, M(0, 500)[1]), (xw, YS),
     openings=[(M(0, 555)[1] - M(0, 500)[1], M(0, 610)[1] - M(0, 500)[1], "fenetre")])
# sud : séjour (VR + allège) et chambre 2 (VR + allège)
wall((M(317, 0)[0], YS), (M(757, 0)[0], YS),
     openings=[(M(480, 0)[0] - M(317, 0)[0], M(525, 0)[0] - M(317, 0)[0], "fenetre"),
               (M(630, 0)[0] - M(317, 0)[0], M(675, 0)[0] - M(317, 0)[0], "fenetre")])
# est : mur plein côté jardin
wall((M(753, 0)[0], YN), (M(753, 0)[0], YS), openings=[])
# intérieurs
wall((M(402, 0)[0], YN), (M(402, 0)[0], Y350),
     openings=[(M(0, 250)[1] - YN, M(0, 320)[1] - YN, "porte")])
wall((M(402, 0)[0], Y350), (M(543, 0)[0], Y350), openings=[])
wall((M(544, 0)[0], Y350), (M(544, 0)[0], YS),
     openings=[(M(0, 495)[1] - Y350, M(0, 565)[1] - Y350, "porte")])
wall((M(596, 0)[0], M(0, 184)[1]), (M(596, 0)[0], M(0, 284)[1]), openings=[])
wall((M(556, 0)[0], M(0, 284)[1]), (M(642, 0)[0], M(0, 284)[1]), openings=[])
wall((M(588, 0)[0], M(0, 284)[1]), (M(588, 0)[0], M(0, 397)[1]), openings=[])
wall((M(556, 0)[0], M(0, 397)[1]), (M(642, 0)[0], M(0, 397)[1]),
     openings=[(M(610, 0)[0] - M(556, 0)[0], M(642, 0)[0] - M(556, 0)[0], "porte")])
wall((M(543, 0)[0], M(0, 486)[1]), (M(644, 0)[0], M(0, 486)[1]), openings=[])
wall((M(644, 0)[0], M(0, 284)[1]), (M(644, 0)[0], M(0, 486)[1]),
     openings=[(M(0, 420)[1] - M(0, 284)[1], M(0, 470)[1] - M(0, 284)[1], "porte")])
wall((M(556, 0)[0], M(0, 184)[1]), (M(556, 0)[0], M(0, 397)[1]),
     openings=[(M(0, 200)[1] - M(0, 184)[1], M(0, 260)[1] - M(0, 184)[1], "porte")])

# 6) aménagements extérieurs du jardin (grillage, gabions, caniveau)
posts = [(jx1, t) for t in np.linspace(jy0, jy1, 7)] + \
        [(t, jy1) for t in np.linspace(jx0, jx1, 8)]
for (px_, py_) in posts:
    add_box(px_ - 0.03, py_ - 0.03, px_ + 0.03, py_ + 0.03, 0, 1.5, "#8a8a8a", ec="none")
fence = [[(px_, py_, 1.5) for (px_, py_) in posts[:7]],
         [(px_, py_, 1.5) for (px_, py_) in posts[7:]]]
ax.add_collection3d(Line3DCollection(fence, colors="#8a8a8a", linewidths=1.2))
for i in range(4):
    gx = jx0 + 0.35 + i * 0.75
    add_box(gx, jy0 - 0.28, gx + 0.65, jy0, 0, 0.65, "#9d9d94", ec="#6f6f68", lw=0.6)
flat_quad(jx0, jy1 + 0.02, jx1, jy1 + 0.22, 0.03, "#4a4a4a")

# 7) textes
def add_text(x, y, z, txt, color="k", fs=8.5, weight="bold"):
    ax.text(x, y, z, txt, color=color, fontsize=fs, fontweight=weight, ha="center", va="center")

for name, r in ROOMS.items():
    x0, y0, x1, y1 = r["box"]
    if r["label"]:
        add_text((x0 + x1)/2, (y0 + y1)/2, 0.08, r["label"])
add_text((sx0 + sx1)/2 + 0.3, (sy0 + sy1)/2, 0.08, ROOMS["SEJOUR"]["label"], fs=10)
add_text((SEJOUR_L[0]+SEJOUR_L[2])/2, (SEJOUR_L[1]+SEJOUR_L[3])/2, 0.08, "faux plafond", fs=6.5, weight="normal", color="#777")
add_text((tx0 + tx1)/2, (ty0 + ty1)/2, 0.08, "TERRASSE\n9,50 m²", color="#5c4a2e", fs=9)
add_text((jx0 + jx1)/2, (jy0 + jy1)/2 + 1.0, 0.08, "JARDIN\n65 m²", color="#23400f", fs=10)
add_text(jx1 + 0.45, (jy0 + jy1)/2, 1.7, "grillage séparatif", fs=7, weight="normal", color="#555")
add_text((jx0 + jx1)/2, jy0 - 0.75, 0.9, "gabions", fs=7, weight="normal", color="#555")
add_text((jx0 + jx1)/2, jy1 + 0.65, 0.55, "caniveau à grille", fs=7, weight="normal", color="#333")
add_text(M(576, 0)[0], YN + 0.55, 1.35, "BTD (entrée)", fs=7.5, weight="normal", color="#6b4f2e")
add_text(M(678, 0)[0], M(0, 391)[1], 2.9, "circulation / ascenseur en face opposée", fs=7, weight="normal", color="#666")

ax.text2D(0.06, 0.93, "N ↑", transform=ax.transAxes, fontsize=13, fontweight="bold")
fig.text(0.5, 0.965, "VILLA CYMA – NICE CIMIEZ  |  RDC – LOT A 01 (3P)  |  PLAN 3D CORRIGÉ SELON PV A 01",
         ha="center", fontsize=13, fontweight="bold")
fig.text(0.5, 0.937, "Jardin 65 m² à l'EST (côté ascenseur : grillage séparatif, gabions, caniveau à grille)  •  "
         "Terrasse 9,50 m² à l'OUEST du séjour  •  WC 1,35 m² séparé de la SDE 3,27 m²  •  61,46 m² habitables",
         ha="center", fontsize=9, color="#444")

ax.set_xlim(gx0, gx1); ax.set_ylim(gy0, gy1); ax.set_zlim(-0.2, 6.5)
ax.set_box_aspect((gx1 - gx0, gy1 - gy0, 3.4))
ax.view_init(elev=36, azim=-100)
ax.set_axis_off()
plt.savefig("/workspace/plan_3d_corrige.png", bbox_inches="tight", facecolor="white")
print("saved /workspace/plan_3d_corrige.png")
