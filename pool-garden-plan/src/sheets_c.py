"""Variante C - prise d'eau au puisard, pompe de piscine au compartiment CT, deux tubes : planches VC-01 à VC-08.

Author: AbodyStudio Limited - https://abodystudio.com/
"""
import math

import sheets as SH
from sheets import S, frame, table, band_north, tree, rect_uv, pool_xy, U_ANG
from model import *  # noqa: F401,F403
import model as M
import variant_b as B
import variant_c as C
import sheets_b as SB
from sheets_b import (Iso, iso_box, iso_cyl, iso_tube, _poly, place_callouts, valve, check, gauge, pump_sym, callout, sec_mark,
                      rot_view, draw_cascade_plan, route, _earth, _offset_poly, _brk, money, CASC_V, CASC_MID)
from variant_c import PIT, CAGE, PUMP, STUB_Z, A0_Y, INTAKE, DRAIN, RV, AL, OUTLET, ROUTES, WALL_OUT, R as RC
from variant_b import COFFRET, CASCADE, SLOT, CASC_BACK, NE_A2, SE_A2

SB.TUBE.update({
    "t0": ("#3c4a55", "A0 aspiration : puisard → pompe"),
    "t2": ("#8a5a2b", "Tube 2 → jardin"),
    "t1": ("#1b8a5a", "Tube 1 → cascade → bassin"),
})
TUBE = SB.TUBE

VC_SHEETS = [
    ("VC-01", "Puisard et prise d'eau", "Vue rapprochée : cage, crépine, aspiration A0, principe", "s.é."),
    ("VC-02", "Plan général du bassin", "Puisard et cage, cascade et compartiment CT, réseaux", "1/50"),
    ("VC-03", "Coupes A-A et B-B", "Coupe longitudinale, coupe dans l'axe du puisard, aciers", "1/50"),
    ("VC-04", "Puisard et cage", "Plan, coupes, crépine d'aspiration et détail de la cage", "1/20 - 1/10 - 1/5"),
    ("VC-05", "Pompe de piscine et compartiment CT", "Coupe D-D, coupe E-E du compartiment, pompe, boîtier AL, exigences", "1/25 - 1/20 - 1/10"),
    ("VC-06", "Tubes 1 et 2, cascade, compartiment CT", "Tracés, coupe cascade - puisard, plan du compartiment, pertes de charge", "1/200 - 1/25 - 1/20"),
    ("VC-07", "Sécurité électrique", "Volumes, boîtier AL, unifilaire, liaisons", "1/100 - s.é."),
    ("VC-08", "Nomenclature et coûts", "Composants, coûts, exploitation, options", "-"),
    ("PL-01", "Plan de masse", "Implantation sur le plan topographique", "1/250"),
    ("PL-02", "Plan d'aménagement des abords", "Piscine, plage, jardins, allée et poulailler", "1/100"),
    ("PL-05", "Détails béton armé et nomenclature des aciers", "Paroi, radier, chaînage, margelle (inchangés)", "1/20"),
]
ZF = FLOOR_DEEP
fin = FINISH
INK = "var(--ink)"
WATER_C = "#1683a8"


def _pts(pts):
    return " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)


# ==========================================================================
# Axonometric close-up of the pit (pool-local a = x from the NW wall, b = y from the SW wall)
# ==========================================================================

ISO_EXT = dict(xa=-0.70, xb=0.85, ya=1.25, yb=3.75, zb=-3.30, zt=-2.30)
RISER_X = RV["pu"] - POOL["u0"]          # pool-local x of the suction riser behind the NW wall


def fit_iso(S_, box):
    """ox, oy so that the pit view fits centred in box = (x0, y0, x1, y1)."""
    e = ISO_EXT
    I = Iso(0, 0, S_, z0=e["zt"])
    pts = [I(a, b, z) for a in (e["xa"], e["xb"]) for b in (e["ya"], e["yb"]) for z in (e["zb"], ZF + 0.34)]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return ((box[0] + box[2]) / 2 - (min(xs) + max(xs)) / 2, (box[1] + box[3]) / 2 - (min(ys) + max(ys)) / 2)


def draw_intake_iso(s, I):
    """Suction A0: puddle-flange stub through the NW wall, perforated intake strainer lying in the pit."""
    ya, za = A0_Y, STUB_Z
    r = INTAKE["D"] / 2
    x0, x1 = INTAKE["x0"], INTAKE["x1"]
    iso_tube(s, I, [(-0.02, ya, za), (x0, ya, za)], "t0", 0.063, arrows=False)
    iso_cyl(s, I, "a", (ya, za), 0.050, -0.012, 0.012, body="#9aa6ae", cap="#c0c9d0", n=20, w=0.2)
    iso_cyl(s, I, "a", (ya, za), r, x0, x1, body="#c3ccd3", cap="#e3e8ec", n=28, w=0.3)
    for k_ in range(5):
        xx = x0 + 0.015 + k_ * (x1 - x0 - 0.03) / 4
        for t in range(-40, 140, 22):
            px, py = I(xx, ya + r * math.cos(math.radians(t)), za + r * math.sin(math.radians(t)))
            s.add(f'<ellipse cx="{px:.2f}" cy="{py:.2f}" rx="0.32" ry="0.22" style="fill:#2c3840"/>')
    x_, y_ = I(x1, ya, za)
    for k_ in range(-2, 3):
        a_, b_ = I(x1, ya + k_ * r / 3, za - r * math.sqrt(1 - (k_ / 3) ** 2)), I(x1, ya + k_ * r / 3, za + r * math.sqrt(1 - (k_ / 3) ** 2))
        s.line(a_, b_, "k w1")


def draw_pit_iso(s, S_, box):
    ox, oy = fit_iso(S_, box)
    e = ISO_EXT
    I = Iso(ox, oy, S_, z0=e["zt"])
    x0, x1, y0, y1 = PIT["x0"], PIT["x1"], PIT["y0"], PIT["y1"]
    zpf = PIT["floor"]
    zt = e["zt"]                     # cut level of the walls in the view
    yA, yB = e["ya"], e["yb"]        # extent of the pool shown
    xB = e["xb"]
    wall0 = -(fin + WALL)
    zslab = ZF - fin - SLAB
    zpit_s = zpf - fin - 0.20
    # earth / backfill behind the NW wall (cut face) and the wall itself
    iso_box(s, I, e["xa"], yA, e["zb"], wall0, yB, zt, top="#e7e1d6", fa="#d9d1c3", fb="#cfc6b6")
    iso_box(s, I, wall0, yA, zslab, 0.0, yB, zt, top="#c9d1d6", fa="#e7f3f8", fb="#bfc8ce")
    # pool floor (top face) with the pit opening, and its slab edges at the front
    _poly(s, [I(0, yA, ZF), I(xB, yA, ZF), I(xB, yB, ZF), I(0, yB, ZF)], "#dceef5")
    _poly(s, [I(x0, y0, ZF), I(x1, y0, ZF), I(x1, y1, ZF), I(x0, y1, ZF)], "#ffffff")
    _poly(s, [I(xB, yA, ZF), I(xB, yB, ZF), I(xB, yB, zslab), I(xB, yA, zslab)], "#c9d1d6")
    _poly(s, [I(0, yB, ZF), I(xB, yB, ZF), I(xB, yB, zslab), I(0, yB, zslab)], "#bfc8ce")
    for i in range(1, 9):
        xx = i * xB / 9
        if not (x0 - 1e-6 <= xx <= x1 + 1e-6):
            s.line(I(xx, yA, ZF), I(xx, yB, ZF), "k w1")
    # pit interior: back faces (x = 0 and y = y0), floor
    _poly(s, [I(0, y0, ZF), I(0, y1, ZF), I(0, y1, zpf), I(0, y0, zpf)], "#bfe2ef")
    _poly(s, [I(0, y0, ZF), I(x1, y0, ZF), I(x1, y0, zpf), I(0, y0, zpf)], "#a9d6e8")
    _poly(s, [I(0, y0, zpf), I(x1, y0, zpf), I(x1, y1, zpf), I(0, y1, zpf)], "#d3ecf5")
    # suction A0 behind the wall: horizontal to the riser, then up to the compartment CT (dashed: inside the backfill)
    pts = [I(wall0, A0_Y, STUB_Z), I(RISER_X, A0_Y, STUB_Z), I(RISER_X, A0_Y, zt)]
    s.add(f'<polyline points="{_pts(pts)}" style="fill:none;stroke:{TUBE["t0"][0]};stroke-width:{0.063 * S_:.2f};stroke-linejoin:round;opacity:.45"/>')
    # cage frame (rim) on the floor
    _poly(s, [I(x0 - 0.03, y0 - 0.03, ZF + 0.002), I(x1 + 0.03, y0 - 0.03, ZF + 0.002), I(x1 + 0.03, y1 + 0.03, ZF + 0.002), I(x0 - 0.03, y1 + 0.03, ZF + 0.002)], "none", stroke="var(--ink)", w=0.8)
    draw_intake_iso(s, I)
    # front cut of the pit box (x = x1 face and y = y1 face): section of the caisson
    _poly(s, [I(x1, y0 - 0.20, ZF), I(x1, y1 + 0.20, ZF), I(x1, y1 + 0.20, zpit_s), I(x1, y0 - 0.20, zpit_s)], "none", stroke="#5b6b76", w=0.25, extra=";stroke-dasharray:1.4 .9")
    _poly(s, [I(-0.0, y1, ZF), I(x1, y1, ZF), I(x1, y1, zpf), I(0, y1, zpf)], "none", stroke="#5b6b76", w=0.25, extra=";stroke-dasharray:1.4 .9")
    _poly(s, [I(x1, y0 - 0.20, zpf - fin), I(x1, y1 + 0.20, zpf - fin), I(x1, y1 + 0.20, zpit_s), I(x1, y0 - 0.20, zpit_s)], "url(#cc)", stroke="var(--ink)", w=0.3)
    _poly(s, [I(-0.0, y1 + 0.20, zpf - fin), I(x1 + 0.20, y1 + 0.20, zpf - fin), I(x1 + 0.20, y1 + 0.20, zpit_s), I(0, y1 + 0.20, zpit_s)], "url(#cc)", stroke="var(--ink)", w=0.3)
    s.line(I(x1, y0, ZF), I(x1, y0, zpf), "memb")
    s.line(I(0, y1, ZF), I(0, y1, zpf), "memb")
    # cage lifted for the view
    zl = ZF + 0.32
    for (xx, yy) in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        s.line(I(xx, yy, ZF), I(xx, yy, zl), "k w1 dash")
    _poly(s, [I(x0, y0, zl), I(x1, y0, zl), I(x1, y1, zl), I(x0, y1, zl)], "#b8c2c9", stroke="var(--ink)", w=0.5, extra=";fill-opacity:.55")
    _poly(s, [I(x1, y0, zl), I(x1, y1, zl), I(x1, y1, zl - 0.03), I(x1, y0, zl - 0.03)], "#8e9aa3", w=0.3)
    _poly(s, [I(x0, y1, zl), I(x1, y1, zl), I(x1, y1, zl - 0.03), I(x0, y1, zl - 0.03)], "#7d8b95", w=0.3)
    nx, ny = 7, 30
    s.line(I(x0, (y0 + y1) / 2, zl), I(x1, (y0 + y1) / 2, zl), "k w2")
    for i in range(nx):
        for j in range(ny):
            xx = x0 + (i + 0.5 + (0.5 if j % 2 else 0)) * (x1 - x0) / (nx + 0.5)
            yy = y0 + (j + 0.5) * (y1 - y0) / ny
            x_, y_ = I(xx, yy, zl)
            s.add(f'<ellipse cx="{x_:.2f}" cy="{y_:.2f}" rx="0.62" ry="0.36" style="fill:#3c4a55;opacity:.75"/>')
    # flow arrows: pool water through the cage, into the strainer
    mk = f"arw-{s.id}"
    s.add(f'<defs><marker id="{mk}" viewBox="0 0 6 6" refX="5" refY="3" markerWidth="4" markerHeight="4" orient="auto"><path d="M0 0 L6 3 L0 6 z" fill="{WATER_C}"/></marker></defs>')
    for (xx, yy) in ((0.18, 2.10), (0.32, 2.70), (0.20, 3.10)):
        a_, b_ = I(xx, yy, ZF + 0.22), I(xx, yy, ZF - 0.10)
        s.add(f'<line x1="{a_[0]:.2f}" y1="{a_[1]:.2f}" x2="{b_[0]:.2f}" y2="{b_[1]:.2f}" style="stroke:{WATER_C};stroke-width:.5;marker-end:url(#{mk})"/>')
    x_, y_ = I(RISER_X, A0_Y, zt)
    s.line((x_ - 2.6, y_ + 1.0), (x_ + 2.6, y_ - 1.0), "k w2")
    return I


def pit_items():
    x0, x1, y0, y1 = PIT["x0"], PIT["x1"], PIT["y0"], PIT["y1"]
    zl = ZF + 0.32
    wall0 = -(fin + WALL)
    return [
        ("CG", (x1 - 0.05, (y0 + y1) / 2 + 0.3, zl), f"Cage inox 316L perforée {CAGE['L'] * 1000:.0f} × {CAGE['W'] * 1000:.0f}, 2 panneaux, trous Ø8 (soulevée)"),
        ("CA", (x1 + 0.03, y1, ZF), "Cadre scellé au radier, vis inviolables : cage au ras du fond"),
        ("CR", ((INTAKE["x0"] + INTAKE["x1"]) / 2, A0_Y, STUB_Z + INTAKE["D"] / 2), f"Crépine d'aspiration inox Ø{INTAKE['D'] * 1000:.0f} perforée, au bout de A0"),
        ("FC", (0.0, A0_Y, STUB_Z), "Fourreau à collerette + bague hydrogonflante dans le voile NO"),
        ("A0", (RISER_X, A0_Y, -2.45), f"Aspiration A0 Ø63 : remonte derrière le voile jusqu'à la pompe, dans le compartiment CT ({RV['z_in']:+.2f})"),
        ("EA", (0.32, 2.70, ZF + 0.10), "L'eau du bassin traverse la cage et entre dans la crépine"),
        ("PU", (x1, y0 + 0.15, PIT["floor"]), f"Puisard {CAGE['L']:.2f} × {CAGE['W']:.2f} × {PIT['depth']:.2f}, fond {PIT['floor']:+.2f}"),
        ("CS", (x1, y1 + 0.20, PIT["floor"] - 0.10), "Caisson BA 0.20 + membrane continue du bassin"),
        ("RA", (0.75, 3.60, ZF), f"Fond du bassin {ZF:+.2f} (grand fond, 1.80 m d'eau)"),
        ("SE", (wall0 / 2, 2.40, -2.30), "Aucun appareil électrique dans le puisard ni dans le bassin, hors projecteurs 12 V"),
    ]


def pump_mini(s, x, yb, w=9.0, h=5.0):
    """Small pool-pump symbol for diagrams: motor, volute, pot with lid (side view), base at yb."""
    s.rect(x, yb - 0.8, w, 0.8, "k w1 fk")
    s.add(f'<rect x="{x + 0.3:.2f}" y="{yb - h * 0.78:.2f}" width="{w * 0.42:.2f}" height="{h * 0.56:.2f}" rx=".5" style="fill:#c9d1d7;stroke:var(--ink);stroke-width:.3"/>')
    s.add(f'<circle cx="{x + w * 0.56:.2f}" cy="{yb - h * 0.50:.2f}" r="{h * 0.36:.2f}" style="fill:#c5d4de;stroke:var(--ink);stroke-width:.3"/>')
    s.add(f'<rect x="{x + w * 0.70:.2f}" y="{yb - h * 0.82:.2f}" width="{w * 0.27:.2f}" height="{h * 0.82 - 0.8:.2f}" style="fill:#dde7ee;stroke:var(--ink);stroke-width:.3"/>')
    s.add(f'<rect x="{x + w * 0.68:.2f}" y="{yb - h:.2f}" width="{w * 0.31:.2f}" height="{h * 0.18:.2f}" style="fill:#7cc3dc;fill-opacity:.5;stroke:{WATER_C};stroke-width:.3"/>')
    return (x + w, yb - h * 0.52), (x + w * 0.56, yb - h * 0.86)


def draw_principle(s, x0, y0, w, h):
    """Whole path, not to scale: pit (intake under the cage) -> A0 -> compartiment CT (VA, pump, tee, V1, V2) -> tube 1 -> cascade
    above the pit -> pool ; tube 2 -> soakaway / orchard. The cascade and the CT are at the deep end, on the right."""
    wl = y0 + 22
    xl, xr = x0 + 30, x0 + w - 96      # pool: shallow (SE, steps) on the left, deep (NW, pit + cascade) on the right
    yd, ys = y0 + h - 8, y0 + 38
    s.pl([(xl, wl), (xl, ys), (xl + (xr - xl) * 0.25, ys), (xr - (xr - xl) * 0.25, yd), (xr - 12, yd), (xr - 12, yd + 6), (xr - 2, yd + 6), (xr - 2, yd), (xr, yd), (xr, wl)], "k w1 fw", True)
    s.pl([(xl, wl - 4), (xl, ys), (xl + (xr - xl) * 0.25, ys), (xr - (xr - xl) * 0.25, yd), (xr - 12, yd), (xr - 12, yd + 6), (xr - 2, yd + 6), (xr - 2, yd), (xr, yd), (xr, wl - 17)], "k w4")
    s.line((xl, wl), (xr, wl), "k w2")
    for i in range(10):
        s.add(f'<ellipse cx="{xr - 11 + i:.2f}" cy="{yd + 0.3:.2f}" rx="0.3" ry="0.2" style="fill:var(--ink)"/>')
    s.line((xr - 12, yd), (xr - 2, yd), "k w3")
    s.add(f'<rect x="{xr - 9.5:.2f}" y="{yd + 2.6:.2f}" width="5" height="2.4" rx=".6" style="fill:#c3cdd4;stroke:var(--ink);stroke-width:.3"/>')
    s.t(xr - 7, yd + 10, "PUISARD + CRÉPINE (prise d'eau)", "t tiny2 b", "middle")
    s.t((xl + xr) / 2, wl + 9, "BASSIN", "t lab b red-t")
    s.t(xl + 10, wl - 6, "petit bain, escalier", "t tiny", "start")
    # cascade wall on the deep end, lip over the water, sheet falling back above the pit
    s.rect(xr, wl - 17, 8, 21, "red w3 fcc")
    s.line((xr + 3, wl - 13), (xr - 3, wl - 13), "red w4")
    s.add(f'<path d="M{xr - 3:.2f} {wl - 13:.2f} q -2.4 0.6 -2.8 13" style="fill:none;stroke:{WATER_C};stroke-width:.8"/>')
    s.t(xr + 4, wl - 20, "CASCADE", "t tiny2 b red-t")
    # compartment CT beside the cascade: VA, pump (above the water line), tee, V1 (tube 1), V2 (tube 2)
    cx0, cx1 = xr + 8, xr + 40
    s.rect(cx0, wl - 17, cx1 - cx0, 29, "k w2 fs")
    s.t((cx0 + cx1) / 2, wl - 20, "COMPARTIMENT CT (à clé)", "t tiny2 b")
    s.line((cx0 - 1, wl), (cx1 + 1, wl), "k w1 dash")
    s.t(cx1 + 1.6, wl + 0.6, "plan d'eau", "t tiny", "start", size=1.7)
    (ix, iy), (ox, oy) = pump_mini(s, cx0 + 3, wl - 1.2, 13, 7)
    s.t(cx0 + 9.5, wl + 3.4, "POMPE A 230 V", "t tiny2 b", "middle", size=2.0)
    # suction A0: from the pit up behind the wall, VA, into the pump (from the right)
    ax = cx1 - 6
    s.add(f'<polyline points="{xr - 2:.2f},{yd + 3.8:.2f} {ax:.2f},{yd + 3.8:.2f} {ax:.2f},{iy:.2f} {ix:.2f},{iy:.2f}" style="fill:none;stroke:{TUBE["t0"][0]};stroke-width:1.6;stroke-linejoin:round"/>')
    valve(s, ax - 2.6, iy, r=1.1)
    s.t(ax - 2.6, iy - 2.0, "VA", "t tiny", "middle", size=1.7)
    s.t(ax + 1.5, yd - 6, "A0", "t tiny2 b", "start")
    # discharge to the tee, V1 to the cascade, V2 to the garden
    tx, ty = ox, wl - 10
    s.add(f'<polyline points="{ox:.2f},{oy:.2f} {tx:.2f},{ty:.2f}" style="fill:none;stroke:{TUBE["t0"][0]};stroke-width:1.4"/>')
    s.add(f'<polyline points="{tx:.2f},{ty:.2f} {xr + 3:.2f},{ty:.2f} {xr + 3:.2f},{wl - 13:.2f}" style="fill:none;stroke:{TUBE["t1"][0]};stroke-width:1.4;stroke-linejoin:round"/>')
    s.add(f'<polyline points="{tx:.2f},{ty:.2f} {cx1 + 30:.2f},{ty:.2f}" style="fill:none;stroke:{TUBE["t2"][0]};stroke-width:1.4;stroke-dasharray:3 1"/>')
    valve(s, tx - 3.6, ty, r=1.2)
    valve(s, tx + 6.5, ty, r=1.2)
    s.t(tx - 3.6, ty - 2.2, "V1", "t tiny2 b")
    s.t(tx + 6.5, ty - 2.2, "V2", "t tiny2 b")
    s.t(xr - 30, wl - 26, "TUBE 1 : vers la cascade, l'eau retombe dans le bassin", "t tiny2 b", "middle")
    # tube 2 : CT -> garden (orchard, soakaway)
    bx = x0 + w - 12
    s.add(f'<polyline points="{cx1 + 30:.2f},{ty:.2f} {bx:.2f},{ty:.2f} {bx:.2f},{yd + 2:.2f}" style="fill:none;stroke:{TUBE["t2"][0]};stroke-width:1.6;stroke-linejoin:round;stroke-dasharray:3 1"/>')
    s.circ(bx, yd + 5, 3.2, "k w2 fst")
    s.t(bx - 1, yd + 11.5, "puits perdu / verger", "t tiny2", "end")
    s.t(bx + 3.5, (wl + yd) / 2 + 4, "TUBE 2 : vers le jardin", "t tiny2 b", "middle", -90)
    # electrical: box AL on a post (230 V to the pump in CT, 12 V for the lights and the control), fed from the villa
    ax_ = cx1 + 12
    s.rect(ax_, ys + 10, 12, 7, "k w2 fs")
    s.t(ax_ + 6, ys + 14.8, "AL", "t tiny2 b")
    s.t(ax_ + 14, ys + 12.6, "230 V pompe", "t tiny", "start")
    s.t(ax_ + 14, ys + 15.4, "12 V projecteurs", "t tiny", "start")
    s.line((ax_ + 6, ys + 17), (ax_ + 6, ys + 28), "elec w2")
    s.t(ax_ + 7.5, ys + 27, "230 V villa", "t tiny", "start")
    s.pl([(ax_, ys + 14), (cx1 - 3, ys + 14), (cx1 - 3, wl - 6)], "elec w2")
    s.t(cx1 - 2, ys + 12.2, "porte ouverte = pompe coupée", "t tiny", "start", size=1.7)
    s.line((x0, wl - 4), (xl, wl - 4), "k w1")
    s.line((cx1, wl - 4), (x0 + w, wl - 4), "k w1")


VC01_BOX = (24, 24, 206, 168)


def vc01():
    s = S("c1")
    s.t(24, 16, "VUE RAPPROCHÉE DU PUISARD - écorché, sans échelle (cage représentée soulevée, voiles avant transparents)", "t cl", "start")
    I = draw_pit_iso(s, 50, VC01_BOX)
    items = pit_items()
    place_callouts(s, I, items, bounds=(22, 20, 208, 172), dist=17, r=2.6)
    s.t(214, 22, "VOTRE SCHÉMA : UNE POMPE, DEUX TUBES", "t cl red-t", "start")
    for i, t_ in enumerate(["L'eau est prise au point le plus bas, sous une cage",
                            "métallique ajourée. La pompe n'est plus dans l'eau :",
                            f"pompe de piscine {C.U_PUMP:.0f} V auto-amorçante avec préfiltre,",
                            "au sec dans le compartiment CT fermé à clé, au bout",
                            "de la cascade. Tube 1 : vers la cascade, l'eau retombe",
                            "dans le bassin. Tube 2 : dehors, vers le jardin.",
                            "Ni local, ni filtre, ni skimmer. Dans l'eau : seulement",
                            "les projecteurs 12 V. La porte de CT coupe la pompe."]):
        s.t(214, 28 + i * 4.3, t_, "t tiny2", "start", size=2.3)
    rows = [(str(i + 1), t_) for i, (_, _, t_) in enumerate(items)]
    s.t(214, 66, "REPÈRES DE LA VUE", "t cl", "start")
    table(s, 214, 68, ("N°", "Élément"), rows, (7, 92), rh=4.1, size=2.2, align="ll")
    s.t(24, 178, "PRINCIPE DES DEUX TUBES - sans échelle", "t cl", "start")
    draw_principle(s, 24, 186, 288, 92)
    return _frame(s, "VC-01", "VC-01 Puisard et prise d'eau")


# ==========================================================================
# 2D views of pump A (pool pump with strainer basket), shared by VC-05 and the page figure
# ==========================================================================

# shade bands across the diameter: (from, to) as fractions of the radius, -1 = upper edge on the sheet
STEEL2 = [(-1.0, -0.80, "#8c98a1"), (-0.80, -0.50, "#dfe5e9"), (-0.50, -0.22, "#f8fafb"), (-0.22, -0.02, "#c3ccd3"),
          (-0.02, 0.14, "#9ba7b0"), (0.14, 0.48, "#e3e8ec"), (0.48, 0.80, "#bcc6cd"), (0.80, 1.0, "#86929b")]
DARK2 = [(-1.0, -0.4, "#4a565e"), (-0.4, 0.4, "#2a3339"), (0.4, 1.0, "#161c20")]
PLAST2 = [(-1.0, -0.62, "#8fa3b1"), (-0.62, -0.18, "#dde7ee"), (-0.18, 0.30, "#c5d4de"), (0.30, 0.72, "#a9bcc9"), (0.72, 1.0, "#7f94a3")]
MOTOR2 = [(-1.0, -0.70, "#6f7d87"), (-0.70, -0.30, "#c9d1d7"), (-0.30, 0.05, "#e9eef1"), (0.05, 0.45, "#aeb9c1"), (0.45, 1.0, "#76848e")]
PVC2 = [(-1.0, -0.5, "#c9d1d6"), (-0.5, 0.25, "#fbfcfd"), (0.25, 1.0, "#bfc8ce")]


def bands2(s, xa, xb, zc, r, pal=STEEL2, w=0.3):
    xa, xb = min(xa, xb), max(xa, xb)
    for (f0, f1, col) in pal:
        s.add(f'<rect x="{xa:.2f}" y="{zc + f0 * r:.2f}" width="{xb - xa:.2f}" height="{(f1 - f0) * r:.2f}" style="fill:{col};stroke:{col};stroke-width:.04"/>')
    s.add(f'<rect x="{xa:.2f}" y="{zc - r:.2f}" width="{xb - xa:.2f}" height="{2 * r:.2f}" style="fill:none;stroke:var(--ink);stroke-width:{w}"/>')


def vbands(s, xa, xb, ya, yb, pal=PLAST2, w=0.3):
    """Vertical cylinder seen from the side: shading bands across x, from ya (top) to yb (bottom)."""
    xa, xb = min(xa, xb), max(xa, xb)
    c, r = (xa + xb) / 2, (xb - xa) / 2
    for (f0, f1, col) in pal:
        s.add(f'<rect x="{c + f0 * r:.2f}" y="{ya:.2f}" width="{(f1 - f0) * r:.2f}" height="{yb - ya:.2f}" style="fill:{col};stroke:{col};stroke-width:.04"/>')
    s.add(f'<rect x="{xa:.2f}" y="{ya:.2f}" width="{xb - xa:.2f}" height="{yb - ya:.2f}" style="fill:none;stroke:var(--ink);stroke-width:{w}"/>')


def pool_pump_side(s, X, zb, k):
    """Pump A seen from the side: X(p) -> screen x for pump-local p (0 = motor fan end, L = end of the inlet nozzle),
    zb = screen y of the base, k = mm per m. Returns the screen points of the inlet, the outlet and the parts."""
    pm = PUMP
    Z = lambda z: zb - z * k
    lw = max(0.30 * k / 100, 0.15)
    zc = Z(pm["z_axis"])
    seg = lambda a, b: (min(X(a), X(b)), max(X(a), X(b)))
    # plastic base with two feet
    xa, xb = seg(0.04, 0.60)
    s.add(f'<rect x="{xa:.2f}" y="{Z(0.035):.2f}" width="{xb - xa:.2f}" height="{0.035 * k:.2f}" rx="{0.006 * k:.2f}" style="fill:#3c4a55;stroke:var(--ink);stroke-width:{lw:.2f}"/>')
    for (a_, b_) in ((0.10, 0.26), (0.34, 0.44)):
        xa, xb = seg(a_, b_)
        s.add(f'<path d="M{xa:.2f} {Z(0.035):.2f} L{xa + 0.02 * k:.2f} {Z(pm["z_axis"] - pm["r_motor"] * 0.6):.2f} L{xb - 0.02 * k:.2f} {Z(pm["z_axis"] - pm["r_motor"] * 0.6):.2f} L{xb:.2f} {Z(0.035):.2f} z" style="fill:#4a565e;stroke:var(--ink);stroke-width:{lw * 0.7:.2f}"/>')
    # fan cover with its slots
    xa, xb = seg(*pm["fan"])
    bands2(s, xa, xb, zc, 0.085 * k, DARK2, lw)
    for f in (-0.55, -0.2, 0.15, 0.5):
        s.line((xa + 0.008 * k, zc + f * 0.085 * k), (xb - 0.008 * k, zc + f * 0.085 * k), "k w1")
    # motor with axial cooling fins
    xa, xb = seg(*pm["motor"])
    r = pm["r_motor"] * k
    bands2(s, xa, xb, zc, r, MOTOR2, lw)
    for f in (-0.78, -0.56, -0.34, -0.12, 0.10, 0.32, 0.54, 0.76):
        s.add(f'<line x1="{xa + 0.01 * k:.2f}" y1="{zc + f * r:.2f}" x2="{xb - 0.01 * k:.2f}" y2="{zc + f * r:.2f}" style="stroke:#5b6b76;stroke-width:{lw * 0.5:.2f}"/>')
    # terminal box with cable gland on top of the motor
    xa, xb = seg(0.13, 0.23)
    s.add(f'<rect x="{xa:.2f}" y="{zc - r - 0.045 * k:.2f}" width="{xb - xa:.2f}" height="{0.05 * k:.2f}" rx="{0.005 * k:.2f}" style="fill:#aeb9c1;stroke:var(--ink);stroke-width:{lw:.2f}"/>')
    tb = ((xa + xb) / 2, zc - r - 0.045 * k)
    # motor plate
    xa, xb = seg(0.16, 0.25)
    s.add(f'<rect x="{xa:.2f}" y="{zc - 0.25 * r:.2f}" width="{xb - xa:.2f}" height="{0.5 * r:.2f}" style="fill:#f3f5f6;stroke:#8c98a1;stroke-width:{lw * 0.5:.2f}"/>')
    # flange (motor / pump body)
    xa, xb = seg(*pm["flange"])
    bands2(s, xa, xb, zc, 0.10 * k, DARK2, lw)
    # volute (larger round housing) and its outlet socket on top
    xa, xb = seg(*pm["volute"])
    rv = pm["r_volute"] * k
    bands2(s, xa, xb, zc, rv, PLAST2, lw)
    xa, xb = seg(pm["p_out"] - 0.0375, pm["p_out"] + 0.0375)
    vbands(s, xa, xb, Z(pm["z_out"]), zc - rv + 0.2, PVC2, lw)
    s.line((xa, Z(pm["z_out"] - 0.02)), (xb, Z(pm["z_out"] - 0.02)), "k w1")
    # strainer pot, transparent lid with locking ring, basket seen through
    xa, xb = seg(*pm["pot"])
    vbands(s, xa, xb, Z(pm["pot_top"]), Z(0.035), PLAST2, lw)
    s.add(f'<rect x="{xa - 0.008 * k:.2f}" y="{Z(pm["pot_top"] + pm["lid"]):.2f}" width="{xb - xa + 0.016 * k:.2f}" height="{pm["lid"] * k:.2f}" rx="{0.008 * k:.2f}" style="fill:#7cc3dc;fill-opacity:.35;stroke:{WATER_C};stroke-width:{lw:.2f}"/>')
    s.add(f'<rect x="{xa - 0.012 * k:.2f}" y="{Z(pm["pot_top"] + 0.012):.2f}" width="{xb - xa + 0.024 * k:.2f}" height="{0.014 * k:.2f}" style="fill:#3c4a55;stroke:var(--ink);stroke-width:{lw * 0.6:.2f}"/>')
    s.add(f'<rect x="{xa + 0.025 * k:.2f}" y="{Z(pm["pot_top"] + pm["lid"] - 0.008):.2f}" width="{xb - xa - 0.05 * k:.2f}" height="{0.13 * k:.2f}" style="fill:none;stroke:#5b6b76;stroke-width:{lw * 0.6:.2f};stroke-dasharray:{0.01 * k:.2f} {0.006 * k:.2f}"/>')
    # inlet nozzle (PVC) with union nut
    xa, xb = seg(*pm["nozzle"])
    zi = Z(pm["z_in"])
    bands2(s, xa, xb, zi, 0.0375 * k, PVC2, lw)
    xa, xb = seg(pm["nozzle"][1] - 0.025, pm["nozzle"][1])
    bands2(s, xa, xb, zi, 0.045 * k, DARK2, lw)
    return dict(inlet=(X(pm["nozzle"][1]), zi), outlet=(X(pm["p_out"]), Z(pm["z_out"])), terminal=tb,
                pot=((X(pm["pot"][0]) + X(pm["pot"][1])) / 2, Z(0.15)), lid=((X(pm["pot"][0]) + X(pm["pot"][1])) / 2, Z(pm["pot_top"] + pm["lid"] * 0.6)),
                motor=(X(0.20), zc + 0.4 * r), fan=(X(0.03), zc), volute=(X(0.39), zc + 0.5 * rv), base=(X(0.48), Z(0.018)),
                nozzle=(X(0.62), zi))


def pool_pump_end(s, U, zb, k):
    """Pump A seen from the inlet end (D-D): U(d) -> screen x for the lateral offset d (m), zb = screen y of the base."""
    pm = PUMP
    Z = lambda z: zb - z * k
    lw = max(0.30 * k / 100, 0.15)
    s.add(f'<rect x="{U(-pm["W"] / 2):.2f}" y="{Z(0.035):.2f}" width="{pm["W"] * k:.2f}" height="{0.035 * k:.2f}" style="fill:#3c4a55;stroke:var(--ink);stroke-width:{lw:.2f}"/>')
    s.add(f'<circle cx="{U(0):.2f}" cy="{Z(pm["z_axis"]):.2f}" r="{pm["r_volute"] * k:.2f}" style="fill:#c5d4de;stroke:var(--ink);stroke-width:{lw:.2f}"/>')
    vbands(s, U(-0.08), U(0.08), Z(pm["pot_top"]), Z(0.035), PLAST2, lw)
    s.add(f'<rect x="{U(-0.088):.2f}" y="{Z(pm["pot_top"] + pm["lid"]):.2f}" width="{0.176 * k:.2f}" height="{pm["lid"] * k:.2f}" rx="{0.008 * k:.2f}" style="fill:#7cc3dc;fill-opacity:.35;stroke:{WATER_C};stroke-width:{lw:.2f}"/>')
    s.add(f'<circle cx="{U(0):.2f}" cy="{Z(pm["z_in"]):.2f}" r="{0.045 * k:.2f}" style="fill:#2a3339;stroke:var(--ink);stroke-width:{lw:.2f}"/>')
    s.add(f'<circle cx="{U(0):.2f}" cy="{Z(pm["z_in"]):.2f}" r="{0.0315 * k:.2f}" style="fill:#fbfcfd;stroke:var(--ink);stroke-width:{lw * 0.6:.2f}"/>')


# ==========================================================================
# VC-04  Puisard et cage : plan 1/20, coupes 1/20 et 1/10, détail de la cage 1/5, calcul
# ==========================================================================

def vc04():
    s = S("c4p")
    x0, x1, y0, y1 = PIT["x0"], PIT["x1"], PIT["y0"], PIT["y1"]
    zpf = PIT["floor"]
    wall0 = -(fin + WALL)
    zslab = ZF - fin - SLAB
    zps = zpf - fin - 0.20
    ix0, ix1, ir = INTAKE["x0"], INTAKE["x1"], INTAKE["D"] / 2
    # ---- plan 1/20 : y to the right, x downwards (pool interior at the bottom)
    K = 50
    PX = lambda y: 28 + (y - 1.25) * K
    PY = lambda x: 40 + (x + 0.45) * K
    s.add('<defs><clipPath id="c4pp"><rect x="24" y="30" width="132" height="80"/></clipPath></defs><g clip-path="url(#c4pp)">')
    s.rect(PX(1.25), PY(wall0 - 0.25), 2.5 * K, 0.25 * K, "k w1 fgr")
    s.rect(PX(1.25), PY(wall0), 2.5 * K, WALL * K, "k w3 fcc")
    s.rect(PX(1.25), PY(-fin), 2.5 * K, (1.20 + fin) * K, "k w1 fw")
    s.rect(PX(y0 - 0.20), PY(0), (y1 - y0 + 0.40) * K, (x1 + 0.20) * K, "k w1 dash")
    s.rect(PX(y0), PY(x0), (y1 - y0) * K, (x1 - x0) * K, "k w3 fs")
    s.rect(PX(y0 - 0.03), PY(x0), (y1 - y0 + 0.06) * K, (x1 - x0 + 0.03) * K, "k w1")
    s.add(f'<line x1="{PX(A0_Y):.2f}" y1="{PY(wall0 - 0.25):.2f}" x2="{PX(A0_Y):.2f}" y2="{PY(ix0):.2f}" style="stroke:{TUBE["t0"][0]};stroke-width:{0.063 * K:.2f}"/>')
    s.add(f'<rect x="{PX(A0_Y - ir):.2f}" y="{PY(ix0):.2f}" width="{2 * ir * K:.2f}" height="{(ix1 - ix0) * K:.2f}" style="fill:#c3ccd3;stroke:var(--ink);stroke-width:.35"/>')
    for i in range(6):
        for j in range(3):
            s.circ(PX(A0_Y - ir) + (j + 0.75) * 2 * ir * K / 3.5, PY(ix0) + (i + 0.5) * (ix1 - ix0) * K / 6, 0.35, "k w1 fk")
    s.rect(PX(A0_Y) - 2.6, PY(wall0) - 0.3, 5.2, WALL * K + 0.6, "k w1 dash")
    s.add("</g>")
    for t_, (xx, yy), a in (("A0 → pompe (CT)", (PX(A0_Y) + 2.5, PY(wall0 - 0.28)), "start"), ("BASSIN", (PX(2.50), PY(0.80)), "middle"),
                            ("crépine d'aspiration", (PX(A0_Y + 0.12), PY(ix1) + 3.6), "start")):
        s.t(xx, yy, t_, "t tiny2 b", a)
    s.dim((PX(y0), PY(x1 + 0.03)), (PX(y1), PY(x1 + 0.03)), -4, f"{y1 - y0:.2f}", size=2.4)
    s.dim((PX(y1 + 0.14), PY(x0)), (PX(y1 + 0.14), PY(x1)), 0, f"{x1 - x0:.2f}", size=2.4)
    s.dim((PX(y0), PY(-0.12)), (PX(A0_Y), PY(-0.12)), 0, f"{A0_Y - y0:.2f}", size=2.2)
    s.t(90, 26, "PLAN DU PUISARD (cage déposée)  1/20", "t ct")
    # ---- long section 1/20 along the pit, through the strainer axis, looking NW
    AX = lambda y: 172 + (y - 1.25) * K
    AZ = lambda z: 42 + (-2.50 - z) * K
    s.add('<defs><clipPath id="c4pa"><rect x="168" y="32" width="140" height="68"/></clipPath></defs><g clip-path="url(#c4pa)">')
    s.rect(AX(1.25), AZ(zslab), 2.5 * K, (zslab - (zps - 0.40)) * K, "k w1 fea")
    s.rect(AX(1.25), AZ(ZF - fin), 2.5 * K, SLAB * K, "k w3 fcc")
    s.rect(AX(y0 - 0.20), AZ(ZF - fin), (y1 - y0 + 0.40) * K, (ZF - fin - zps) * K, "k w3 fcc")
    s.rect(AX(y0 - 0.20), AZ(zps), (y1 - y0 + 0.40) * K, (BLIND + HERISSON) * K, "k w1 fst")
    s.rect(AX(1.25), AZ(-2.50), 2.5 * K, (-2.50 - ZF) * K, "k w1 fw")
    s.rect(AX(y0), AZ(ZF), (y1 - y0) * K, PIT["depth"] * K, "k w1 fw")
    s.line((AX(1.25), AZ(ZF)), (AX(y0), AZ(ZF)), "memb")
    s.pl([(AX(y0), AZ(ZF)), (AX(y0), AZ(zpf)), (AX(y1), AZ(zpf)), (AX(y1), AZ(ZF))], "memb")
    s.line((AX(y1), AZ(ZF)), (AX(3.75), AZ(ZF)), "memb")
    s.rect(AX(y0 - 0.03), AZ(ZF + 0.003), (y1 - y0 + 0.06) * K, 0.8, "k w2 fk")
    s.add(f'<circle cx="{AX(A0_Y):.2f}" cy="{AZ(STUB_Z):.2f}" r="{ir * K:.2f}" style="fill:#c3ccd3;stroke:var(--ink);stroke-width:.35"/>')
    s.add(f'<circle cx="{AX(A0_Y):.2f}" cy="{AZ(STUB_Z):.2f}" r="{0.0315 * K:.2f}" style="fill:#fbfcfd;stroke:var(--ink);stroke-width:.25"/>')
    for (yy, zz) in ((2.10, ZF + 0.30), (2.70, ZF + 0.30), (3.20, ZF + 0.30)):
        s.add(f'<line x1="{AX(yy):.2f}" y1="{AZ(zz):.2f}" x2="{AX(yy - 0.25):.2f}" y2="{AZ(zpf + 0.12):.2f}" style="stroke:{WATER_C};stroke-width:.4;stroke-dasharray:1.2 .8"/>')
    s.add("</g>")
    for z, t_, yy in ((ZF, f"{ZF:+.2f}", 3.62), (zpf, f"{zpf:+.2f}", 3.62)):
        s.level(AX(yy), AZ(z), t_, side="r", section=True)
    s.dim((AX(1.32), AZ(ZF)), (AX(1.32), AZ(zpf)), 0, f"{PIT['depth']:.2f}", size=2.4)
    s.t(AX(A0_Y) + 3.4, AZ(STUB_Z) - 3.2, "crépine", "t tiny2 b", "start")
    s.t(AX(2.70), AZ(ZF + 0.36), "l'eau passe par la cage", "t tiny2", "middle")
    s.t(172, AZ(zps - 0.40) + 6, f"Niveaux : fond du bassin {ZF:+.2f} - fond du puisard {zpf:+.2f} - axe de la crépine et de A0 {STUB_Z:+.2f}", "t tiny2", "start", size=2.2)
    s.t(239, 26, "COUPE LONGITUDINALE DU PUISARD  1/20", "t ct")
    # ---- cross section 1/10 along A0, looking NE: strainer, stub through the wall, riser to CT
    K2 = 100
    BX = lambda x: 30 + (x + 0.62) * K2
    BZ = lambda z: 132 + (-2.50 - z) * K2
    s.add('<defs><clipPath id="c4pb"><rect x="24" y="124" width="150" height="88"/></clipPath></defs><g clip-path="url(#c4pb)">')
    s.rect(BX(-0.62), BZ(-2.50), (wall0 + 0.62) * K2, 1.30 * K2, "k w1 fgr")
    s.rect(BX(wall0), BZ(-2.50), WALL * K2, (-2.50 - zslab) * K2, "k w3 fcc")
    s.rect(BX(wall0), BZ(zslab), (x1 + 0.20 - wall0 + 0.40) * K2, (zslab - (zps - 0.40)) * K2, "k w1 fea")
    s.rect(BX(wall0), BZ(ZF - fin), (1.05 - wall0) * K2, SLAB * K2, "k w3 fcc")
    s.rect(BX(wall0), BZ(ZF - fin), (x1 + 0.20 - wall0) * K2, (ZF - fin - zps) * K2, "k w3 fcc")
    s.rect(BX(-fin), BZ(-2.52), (1.05 + fin) * K2, (-2.52 - ZF) * K2, "k w1 fw")
    s.rect(BX(x0), BZ(ZF), (x1 - x0) * K2, PIT["depth"] * K2, "k w1 fw")
    s.pl([(BX(-fin), BZ(-2.50)), (BX(-fin), BZ(zpf)), (BX(x1), BZ(zpf)), (BX(x1), BZ(ZF)), (BX(1.05), BZ(ZF))], "memb")
    s.rect(BX(x0 - 0.03), BZ(ZF + 0.003), (x1 - x0 + 0.06) * K2, 0.8, "k w2 fk")
    rx = RISER_X if RISER_X > -0.62 else -0.58
    s.add(f'<polyline points="{BX(ix0):.2f},{BZ(STUB_Z):.2f} {BX(rx):.2f},{BZ(STUB_Z):.2f} {BX(rx):.2f},{BZ(-2.48):.2f}" style="fill:none;stroke:{TUBE["t0"][0]};stroke-width:6.3;stroke-linejoin:round;opacity:.9"/>')
    bands2(s, BX(ix0), BX(ix1), BZ(STUB_Z), ir * K2, STEEL2, 0.35)
    for i in range(6):
        for j in range(4):
            s.circ(BX(ix0) + (i + 0.5) * (ix1 - ix0) * K2 / 6, BZ(STUB_Z) - ir * K2 + (j + 0.6) * 2 * ir * K2 / 4.2, 0.45, "k w1 fk")
    s.rect(BX(ix1) - 0.4, BZ(STUB_Z) - ir * K2, 0.8, 2 * ir * K2, "k w2 fs")
    s.rect(BX(wall0) - 0.6, BZ(STUB_Z) - 4.4, WALL * K2 + 1.2, 8.8, "k w1 dash")
    s.add("</g>")
    for t_, (xx, yy), a in (("A0 Ø63 → pompe (CT)", (BX(rx) + 4.5, BZ(-2.62)), "start"),
                            ("cage au ras du fond", (BX(0.55), BZ(ZF) - 1.5), "start"), (f"crépine inox Ø{INTAKE['D'] * 1000:.0f}", (BX((ix0 + ix1) / 2), BZ(STUB_Z) - 8.5), "middle"),
                            ("fourreau à collerette", (BX(wall0 + WALL / 2), BZ(STUB_Z) + 9), "middle")):
        s.t(xx, yy, t_, "t tiny2 b", a)
    s.dim((BX(x0), BZ(zpf) + 5), (BX(x1), BZ(zpf) + 5), 0, f"{x1 - x0:.2f}", size=2.4)
    s.t(94, 120, "COUPE TRANSVERSALE SUIVANT A0  1/10", "t ct")
    # ---- cage detail 1/5
    D = 200
    cx0, cy0 = 182, 120
    s.rect(cx0, cy0, 0.20 * D, 0.13 * D, "k w2 fs")
    for i in range(16):
        for j in range(11):
            xx = cx0 + 2.4 + i * CAGE["pitch"] * D + (CAGE["pitch"] * D / 2 if j % 2 else 0)
            yy = cy0 + 2.4 + j * CAGE["pitch"] * D * 0.866
            if xx < cx0 + 0.20 * D - 1.5 and yy < cy0 + 0.13 * D - 1.5:
                s.circ(xx, yy, CAGE["hole"] / 2 * D, "k w1")
    s.rect(cx0 - 0.03 * D, cy0 - 0.03 * D, 0.03 * D, 0.16 * D, "k w2 fhx")
    s.circ(cx0 + 0.02 * D, cy0 + 0.02 * D, 1.2, "k w2 fs")
    s.dim((cx0 + 2.4, cy0 + 0.13 * D + 4), (cx0 + 2.4 + CAGE["pitch"] * D, cy0 + 0.13 * D + 4), 0, f"{CAGE['pitch'] * 1000:.0f}", size=2.3)
    s.t(cx0 + 0.10 * D, cy0 - 3.0, "DÉTAIL DE LA CAGE  1/5", "t cl", "middle")
    for i, t_ in enumerate(["Tôle inox 316L ép. 3 mm, trous Ø8", "en quinconce au pas de 12 mm", f"vide {CAGE['open_ratio'] * 100:.0f} %, 2 panneaux", "cadre cornière 30 × 30 scellé,",
                            "vis inox inviolables (clé spéciale)"]):
        s.t(cx0 + 0.20 * D + 4, cy0 + 2 + i * 4.3, t_, "t tiny2", "start", size=2.3)
    # ---- calculation table
    rows = [("Débit de la pompe vers la cascade", f"{C.Q_C:.0f} m³/h - recyclage en {RC['turnover']:.1f} h"),
            ("Passage libre de la cage", f"{CAGE['L']:.2f} × {CAGE['W']:.2f} × {CAGE['open_ratio']:.2f} = {RC['cage_open']:.3f} m²"),
            ("Vitesse au travers de la cage", f"{RC['v_cage']:.4f} m/s (limite usuelle 0.5 m/s)"),
            ("Cage plus grande qu'un corps", f"≥ 457 × 584 mm : {'oui' if RC['unblockable'] else 'non'}"),
            ("Vitesse dans l'aspiration A0 Ø63", f"{RC['v_a0']:.2f} m/s (usuel ≤ 1.5 m/s)"),
            ("Pompe (dans le compartiment CT)", f"axe d'aspiration {RV['z_in']:+.2f}, au-dessus du plan d'eau {LV['water']:+.2f}"),
            ("Hauteur d'aspiration, bassin plein", f"{RC['lift_full']:.2f} m (pertes comprises)"),
            ("Hauteur d'aspiration, fin de vidange", f"{RC['lift_end']:.2f} m < {PUMP['self_prime']:.0f} m (auto-amorçage de la pompe)"),
            ("NPSH disponible en fin de vidange", f"{RC['npsh_a']:.1f} m (pompe usuelle : 2 à 3 m requis)"),
            ("HMT tube 1 (cascade)", f"{RC['tdh_1'][1]:.2f} mCE à {C.Q_C:.0f} m³/h"),
            ("HMT tube 2 (jardin, début / fin de vidange)", f"{RC['tdh_2'][1]:.2f} / {RC['tdh_2_end'][1]:.2f} mCE à {C.Q_GARDEN:.0f} m³/h")]
    s.t(176, 160, "CALCUL DU PUISARD ET DE L'ASPIRATION", "t cl", "start")
    table(s, 176, 162, ("Grandeur", "Valeur"), rows, (58, 78), rh=4.4, size=2.2, align="ll")
    notes = ["Cage vissée au ras du fond : rien ne dépasse, pas de prise pour les pieds. Aucun appareil électrique dans le puisard.",
             "Entretien de la crépine : fermer VA dans le compartiment CT (porte ouverte = pompe coupée), déposer la cage à la clé,",
             "dévisser la crépine et la rincer. La pompe se règle et s'entretient au sec, dans CT, sans vider le bassin.",
             "Membrane du bassin continue dans le puisard, angles en gorge 5 × 5 ; fourreau à collerette posé avant coulage."]
    s.t(24, 222, "NOTES", "t cl", "start")
    for i, t_ in enumerate(notes):
        s.t(24, 228 + i * 4.3, t_, "t tiny2", "start", size=2.3)
    return _frame(s, "VC-04", "VC-04 Puisard et cage")


# ==========================================================================
# VC-05  Pompe A et compartiment CT : coupe D-D 1/25, coupe E-E 1/20, pompe 1/10, boîtier AL, exigences
# ==========================================================================

def draw_al_box(s, x, y, k=100):
    """Box AL on its post (0.30 x 0.40 x 0.16 m)."""
    w, h = 0.30 * k, 0.40 * k
    s.rect(x + w * 0.35, y + h, w * 0.30, 0.06 * k, "k w1 fhx")                 # post
    s.add(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="1.6" style="fill:#f4f6f7;stroke:var(--ink);stroke-width:.4"/>')
    s.add(f'<rect x="{x + 1.4:.2f}" y="{y + 1.4:.2f}" width="{w - 2.8:.2f}" height="{h - 2.8:.2f}" rx="1.0" style="fill:#fbfcfc;stroke:#9aa6ae;stroke-width:.25"/>')
    for (xx, yy) in ((x + 2.6, y + 2.6), (x + w - 2.6, y + 2.6), (x + 2.6, y + h - 2.6), (x + w - 2.6, y + h - 2.6)):
        s.add(f'<circle cx="{xx:.2f}" cy="{yy:.2f}" r=".6" style="fill:#cfd7dc;stroke:var(--ink);stroke-width:.15"/>')
    # din rail with the modules: I0, RCD, breakers, contactor KM1, timer
    s.rect(x + 3, y + 5, w - 6, 9, "k w1 fs")
    for i, c_ in enumerate(("#d9dfe3", "#ffffff", "#d9dfe3", "#d9dfe3", "#f3e3b5", "#d9dfe3")):
        s.add(f'<rect x="{x + 4 + i * 3.6:.2f}" y="{y + 6:.2f}" width="3.2" height="7" style="fill:{c_};stroke:var(--ink);stroke-width:.15"/>')
    s.add(f'<rect x="{x + 4:.2f}" y="{y + 16:.2f}" width="{w * 0.52:.2f}" height="{h * 0.30:.2f}" style="fill:#fff7d6;stroke:#9aa6ae;stroke-width:.2"/>')
    s.add(f'<path d="M{x + 7.4:.2f} {y + 18:.2f} l 2.4 4.2 l -4.8 0 z" style="fill:#ffd94d;stroke:#1f272d;stroke-width:.2"/>')
    for i in range(4):
        s.line((x + 11, y + 19 + i * 1.9), (x + 4 + w * 0.52 - 1.2, y + 19 + i * 1.9), "k w1")
    s.add(f'<rect x="{x + w - 9.5:.2f}" y="{y + 17:.2f}" width="5.6" height="8" rx=".6" style="fill:#1f272d;stroke:var(--ink);stroke-width:.2"/>')
    s.add(f'<rect x="{x + w - 8.7:.2f}" y="{y + 17.8:.2f}" width="4" height="6.4" rx=".4" style="fill:#d63031"/>')
    s.add(f'<circle cx="{x + w - 6.7:.2f}" cy="{y + 30:.2f}" r="1.5" style="fill:#2ecc71;stroke:var(--ink);stroke-width:.2"/>')
    for xx in (x + w * 0.25, x + w * 0.50, x + w * 0.75):
        s.add(f'<rect x="{xx - 2.0:.2f}" y="{y + h:.2f}" width="4" height="2.4" style="fill:#9aa6ae;stroke:var(--ink);stroke-width:.2"/>')
    s.add(f'<path d="M{x + w * 0.25:.2f} {y + h + 2.4:.2f} q 0 6 -6 9" style="fill:none;stroke:#5b6b76;stroke-width:1.2;stroke-linecap:round"/>')
    s.add(f'<path d="M{x + w * 0.50:.2f} {y + h + 2.4:.2f} q 0 6 6 9" style="fill:none;stroke:#3c4a55;stroke-width:1.2;stroke-linecap:round"/>')
    s.add(f'<path d="M{x + w * 0.75:.2f} {y + h + 2.4:.2f} q 0 5 8 6" style="fill:none;stroke:#7b3fb0;stroke-width:.9;stroke-linecap:round"/>')
    return [("I0, DDR 30 mA, disjoncteurs, KM1, horloge", (x + 14, y + 9.5)), ("interrupteur marche / arrêt", (x + w - 4.5, y + 19)),
            ("voyant de marche de la pompe", (x + w - 5.2, y + 30)), ("transfo 12 V (projecteurs, commande)", (x + w * 0.35, y + h * 0.62)),
            ("entrée 230 V depuis le TGBT (3G2.5)", (x + w * 0.25, y + h + 1.2)), ("230 V → pompe A (3G2.5) + 12 V → CT", (x + w * 0.50 + 5, y + h + 10))]


def draw_ct_long(s, x0, y0, K=50, marks=True):
    """Compartment CT, section E-E along the pump axis, looking NW (v to the right). Returns the marker points."""
    vmin = RV["v0"] - 0.22
    V = lambda v: x0 + (v - vmin) * K
    Z = lambda z: y0 + (0.0 - z) * K
    vmax = RV["v1"] + 0.30
    zlow = -1.40
    pm = PUMP
    lw = 0.3
    # ground, gravel bed, walls, floor, cap
    s.rect(V(vmin), Z(LV["tn"]), (vmax - vmin) * K, (LV["tn"] - zlow) * K, "k w1 fea")
    s.rect(V(RV["v0"] - 0.10), Z(RV["bottom"]), (RV["v1"] - RV["v0"] + 0.20) * K, 0.12 * K, "k w1 fgr")
    s.line((V(vmin), Z(LV["tn"])), (V(RV["v0"]), Z(LV["tn"])), "k w2")
    s.line((V(RV["v1"]), Z(LV["tn"])), (V(vmax), Z(LV["tn"])), "k w2")
    s.rect(V(RV["iv0"]), Z(RV["top"] - 0.08), (RV["iv1"] - RV["iv0"]) * K, (RV["top"] - 0.08 - RV["floor"]) * K, "k w1 fs")
    for (a_, b_) in ((RV["v0"], RV["iv0"]), (RV["iv1"], RV["v1"])):
        s.rect(V(a_), Z(RV["top"] - 0.08), (b_ - a_) * K, (RV["top"] - 0.08 - RV["bottom"]) * K, "k w3 fcc")
    s.rect(V(RV["v0"]), Z(RV["floor"]), (RV["v1"] - RV["v0"]) * K, (RV["floor"] - RV["bottom"]) * K, "k w3 fcc")
    s.rect(V(RV["v0"] - 0.03), Z(RV["top"]), (RV["v1"] - RV["v0"] + 0.06) * K, 0.08 * K, "k w2 fs")
    # door on the far (NW) face, with its ventilation grilles
    d0, d1, dw = RV["door"]
    dv0, dv1 = RV["v"] - dw / 2, RV["v"] + dw / 2
    s.rect(V(dv0), Z(d1), dw * K, (d1 - d0) * K, "k w1 dash")
    for zz in (d0 + 0.04, d1 - 0.12):
        for i in range(4):
            s.line((V(dv0 + 0.10), Z(zz + i * 0.022)), (V(dv1 - 0.10), Z(zz + i * 0.022)), "k w1")
    # water line of the pool, carried through the compartment
    zw = Z(LV["water"])
    s.add(f'<line x1="{V(vmin):.2f}" y1="{zw:.2f}" x2="{V(vmax):.2f}" y2="{zw:.2f}" style="stroke:{WATER_C};stroke-width:.4;stroke-dasharray:2.2 1"/>')
    # plinth and anti-vibration pads
    s.rect(V(RV["pv0"] + 0.03), Z(RV["base"]), 0.56 * K, RV["plinth"] * K, "k w2 fcc")
    for vv in (RV["pv0"] + 0.10, RV["pv0"] + 0.50):
        s.rect(V(vv) - 1.2, Z(RV["base"]) - 0.5, 2.4, 0.5, "k w1 fk")
    # pump
    pts = pool_pump_side(s, lambda p: V(RV["pv0"] + p), Z(RV["base"]), K)
    ix, iy = pts["inlet"]
    # suction: VA between the nozzle and the riser elbow, riser down through the floor (puddle flange), break
    rv_ = V(RV["riser_v"])
    tube(s, [(ix, iy), (rv_, iy), (rv_, Z(zlow + 0.02))], "t0", 0.063 * K)
    valve(s, (ix + rv_) / 2 - 1.0, iy, r=2.0)
    s.line(((ix + rv_) / 2 - 1.0, iy - 2.0), ((ix + rv_) / 2 - 1.0, iy - 4.6), "k w2")
    s.line(((ix + rv_) / 2 - 1.0, iy - 4.6), ((ix + rv_) / 2 + 2.0, iy - 4.6), "red w4")
    s.rect(rv_ - 2.6, Z(RV["floor"] - 0.06) - 0.5, 5.2, 1.0, "k w2 fk")
    s.add(f'<path d="M{rv_ - 3.5:.2f} {Z(zlow) - 0.6:.2f} l 1.5 -1.2 l 1.6 2.0 l 1.6 -2.0 l 1.6 2.0 l 1.5 -1.2" style="fill:none;stroke:var(--ink);stroke-width:.3"/>')
    # discharge: outlet up to the tee level, then towards the door (away from the viewer)
    ox, oy = pts["outlet"]
    zt = Z(RV["z_tee"])
    tube(s, [(ox, oy), (ox, zt)], "t0", 0.063 * K)
    s.rect(ox - 2.2, zt - 2.2, 4.4, 4.4, "k w2 fs")
    s.circ(ox, zt, 0.6, "k w1 fk")
    # tee branches (beyond, near the door): V1 -> tube 1 through the NE wall, V2 -> tube 2 down through the floor
    vt2 = RV["iv0"] + 0.12
    tube(s, [(ox + 2.2, zt), (V(vmax), zt)], "t1", 0.063 * K)
    tube(s, [(ox - 2.2, zt), (V(vt2), zt), (V(vt2), Z(RV["z_t2"]))], "t2", 0.05 * K)
    x_v1, x_v2 = V(RV["pv_out"] + 0.30), V(RV["pv_out"] - 0.20)
    for xv, r_ in ((x_v1, 2.0), (x_v2, 1.8)):
        valve(s, xv, zt, r=r_)
        s.line((xv, zt - r_), (xv, zt - r_ - 2.8), "k w2")
        s.line((xv, zt - r_ - 2.8), (xv + 3.0, zt - r_ - 2.8), "red w4")
    s.circ(V(vt2), Z(RV["z_t2"]), 1.4, "k w2 fs")
    s.line((V(vt2) - 1.0, Z(RV["z_t2"]) - 1.0), (V(vt2) + 1.0, Z(RV["z_t2"]) + 1.0), "k w1")
    s.line((V(vt2) - 1.0, Z(RV["z_t2"]) + 1.0), (V(vt2) + 1.0, Z(RV["z_t2"]) - 1.0), "k w1")
    # floor drain with check valve, into tube 2 under the floor
    dv = DRAIN["v"]
    s.rect(V(dv) - 2.4, Z(RV["floor"]) - 0.4, 4.8, 0.8, "k w2 fk")
    s.pl([(V(dv), Z(RV["floor"])), (V(dv), Z(RV["z_t2"] + 0.05)), (V(vt2) + 1.4, Z(RV["z_t2"] + 0.05))], "k w2")
    check(s, V(dv), Z(RV["floor"] - 0.09), d=1, horiz=False, r=1.2)
    # float switch on the floor, door contact at the door head (control circuit 12 V)
    fv = RV["riser_v"] - 0.20
    s.add(f'<rect x="{V(fv) - 1.6:.2f}" y="{Z(RV["floor"]) - 2.6:.2f}" width="3.2" height="2.6" rx="1.0" style="fill:#f2c230;stroke:var(--ink);stroke-width:.3"/>')
    s.add(f'<rect x="{V(dv1) - 2.6:.2f}" y="{Z(d1) - 1.6:.2f}" width="2.6" height="3.2" style="fill:#f2c230;stroke:var(--ink);stroke-width:.3"/>')
    # 230 V cable from AL, through the far wall to the terminal box of the motor
    cv = RV["v0"] + 0.18
    tx_, ty_ = pts["terminal"]
    s.pl([(V(cv), Z(-0.25)), (tx_, Z(-0.25)), (tx_, ty_)], "elec w3")
    s.circ(V(cv), Z(-0.25), 1.0, "k w2 fs")
    # levels and dims
    for z, t_, vv, sd in [(RV["top"], f"{RV['top']:+.2f}", RV["v1"] + 0.16, "r"), (RV["z_tee"], f"{RV['z_tee']:+.2f} té", RV["v1"] + 0.16, "r"),
                          (RV["z_in"], f"{RV['z_in']:+.2f}", RV["v1"] + 0.16, "r"), (LV["water"], f"{LV['water']:+.2f} eau", RV["v1"] + 0.16, "r"),
                          (RV["floor"], f"{RV['floor']:+.2f} fond", RV["v1"] + 0.16, "r")]:
        s.level(V(vv), Z(z), t_, side=sd, section=True)
    s.dim((V(RV["iv0"]), Z(zlow) + 4), (V(RV["iv1"]), Z(zlow) + 4), 0, f"{RV['av']:.2f}", size=2.4)
    s.dim((V(RV["v0"]), Z(zlow) + 9), (V(RV["v1"]), Z(zlow) + 9), 0, f"{RV['v1'] - RV['v0']:.2f}", size=2.4)
    s.t(V(RV["v1"] + 0.04), Z(RV["z_tee"]) + 3.9, "tube 1 → cascade", "t tiny2 b", "start", size=2.1)
    s.t(V(RV["riser_v"]) + 4.2, Z(zlow) - 0.6, "A0 ← puisard", "t tiny2 b", "start", size=2.1)
    return [("Pompe A 0,5 CV 230 V, auto-amorçante, classe I", pts["motor"]),
            ("Préfiltre : panier sous couvercle transparent", pts["lid"]),
            ("Vanne d'isolement VA (aspiration)", ((ix + rv_) / 2 - 1.0, iy + 1.5)),
            (f"Aspiration A0 Ø63 depuis le puisard ({STUB_Z:+.2f})", (rv_ + 1.6, Z(-1.20))),
            ("Refoulement de la pompe → té", (ox + 1.6, (oy + zt) / 2)),
            ("V1 → tube 1 → cascade", (x_v1, zt + 2.0)),
            ("V2 → tube 2 → jardin (sous le fond)", (x_v2, zt + 1.8)),
            ("Socle BA + plots antivibratiles", (V(RV["pv0"] + 0.25), Z(RV["floor"] + 0.05))),
            ("Siphon de sol + clapet → tube 2", (V(dv) + 2.4, Z(RV["floor"]) + 0.2)),
            ("Flotteur : de l'eau au sol coupe la pompe", (V(fv) + 1.6, Z(RV["floor"]) - 1.3)),
            ("Contact de porte : porte ouverte = pompe coupée", (V(dv1) - 1.3, Z(d1) + 1.6)),
            ("Câble 230 V 3G2,5 depuis AL, PE relié", (V(cv) + 1.0, Z(-0.25))),
            ("Porte basse à clé, grilles d'aération haute et basse", (V(dv0 + 0.06), Z(d1 - 0.06)))]


def _num_marks(s, pts, places, r=1.9, size=2.2):
    """Numbered circles at the given places, with a leader to each point."""
    for i, ((xx, yy), (qx, qy)) in enumerate(zip([p for _, p in pts], places)):
        s.line((xx, yy), (qx, qy), "k w1")
        s.circ(xx, yy, 0.45, "k w1 fk")
        s.circ(qx, qy, r, "k w2 fw")
        s.t(qx, qy + 0.8, str(i + 1), "t tiny2 b", "middle", size=size)


def _num_list(s, x, y, pts, dy=4.1, size=2.15):
    for i, (txt, _) in enumerate(pts):
        ly = y + i * dy
        s.circ(x, ly - 0.8, 1.7, "k w1 fw")
        s.t(x, ly, str(i + 1), "t tiny b", "middle", size=1.9)
        s.t(x + 3, ly, txt, "t tiny2", "start", size=size)


def draw_dd(s, x0, y0, K=40):
    """Section D-D through the suction A0, looking SW (pool on the left): pit, intake, A0, riser, compartment CT, pump."""
    ZB1, ZB2 = -1.25, -2.40
    zmap = lambda z: z if z >= ZB1 else (z + (ZB1 - ZB2) - 0.05 if z <= ZB2 else ZB1 - 0.025)
    U0_ = POOL["u0"]
    umax, umin = U0_ + 0.75, RV["u0"] - 0.22
    FX = lambda u: x0 + (umax - u) * K
    FZ = lambda z: y0 + (0.05 - zmap(z)) * K
    pf, ps = PIT["floor"], PIT["floor"] - FINISH - 0.20
    zb_deep = FLOOR_DEEP - FINISH - SLAB
    zlow = -3.40
    w = (umax - umin) * K
    s.add(f'<defs><clipPath id="c5d"><rect x="{x0:.2f}" y="{y0 - 6:.2f}" width="{w:.2f}" height="{FZ(zlow) - y0 + 6:.2f}"/></clipPath></defs><g clip-path="url(#c5d)">')
    s.pl([(FX(WALL_OUT), FZ(LV["tn"])), (FX(umin), FZ(LV["tn"])), (FX(umin), FZ(zlow)), (FX(WALL_OUT), FZ(zlow))], "k w1 fea", True)
    s.pl([(FX(WALL_OUT), FZ(RV["bottom"] - 0.10)), (FX(WALL_OUT - 0.45), FZ(RV["bottom"] - 0.10)), (FX(WALL_OUT - 0.45), FZ(zlow)), (FX(WALL_OUT), FZ(zlow))], "k w1 fgr", True)
    s.pl([(FX(umax), FZ(zb_deep)), (FX(U0_ - 0.23), FZ(zb_deep)), (FX(U0_ - 0.23), FZ(ps - 0.28)), (FX(umax), FZ(ps - 0.28))], "k w1 fst", True)
    s.pl([(FX(umax), FZ(FLOOR_DEEP - FINISH)), (FX(U0_ + PIT["x1"] + 0.23), FZ(FLOOR_DEEP - FINISH)), (FX(U0_ + PIT["x1"] + 0.23), FZ(ps)), (FX(U0_ - 0.23), FZ(ps)),
          (FX(U0_ - 0.23), FZ(zb_deep)), (FX(umax), FZ(zb_deep))], "k w3 fcc", True)
    s.pl([(FX(U0_ - FINISH), FZ(LV["beam_top"])), (FX(WALL_OUT), FZ(LV["beam_top"])), (FX(WALL_OUT), FZ(zb_deep)), (FX(U0_ - FINISH), FZ(zb_deep))], "k w3 fcc", True)
    s.pl([(FX(U0_ + 0.03), FZ(LV["coping"])), (FX(WALL_OUT), FZ(LV["coping"])), (FX(WALL_OUT), FZ(LV["beam_top"])), (FX(U0_ + 0.03), FZ(LV["beam_top"]))], "k w2 fs", True)
    s.pl([(FX(umax), FZ(LV["water"])), (FX(U0_), FZ(LV["water"])), (FX(U0_), FZ(FLOOR_DEEP)), (FX(umax), FZ(FLOOR_DEEP))], "k w1 fw", True)
    s.pl([(FX(U0_ + PIT["x0"]), FZ(FLOOR_DEEP)), (FX(U0_ + PIT["x1"]), FZ(FLOOR_DEEP)), (FX(U0_ + PIT["x1"]), FZ(pf)), (FX(U0_ + PIT["x0"]), FZ(pf))], "k w1 fw", True)
    s.pl([(FX(U0_), FZ(LV["beam_top"])), (FX(U0_), FZ(pf)), (FX(U0_ + PIT["x1"]), FZ(pf)), (FX(U0_ + PIT["x1"]), FZ(FLOOR_DEEP)), (FX(umax), FZ(FLOOR_DEEP))], "memb")
    s.line((FX(U0_ + PIT["x0"]), FZ(FLOOR_DEEP)), (FX(U0_ + PIT["x1"] + 0.03), FZ(FLOOR_DEEP)), "k w4")
    # compartment CT cut across: SE and NW walls, floor slab, cap; gravel bed
    s.rect(FX(RV["u1"] + 0.02), FZ(RV["bottom"]), (RV["u1"] - RV["u0"] + 0.04) * K, 0.12 * K, "k w1 fgr")
    s.rect(FX(RV["iu1"]), FZ(RV["top"] - 0.08), (RV["iu1"] - RV["iu0"]) * K, (RV["top"] - 0.08 - RV["floor"]) * K, "k w1 fs")
    for (a_, b_) in ((RV["iu1"], RV["u1"]), (RV["u0"], RV["iu0"])):
        s.rect(FX(b_), FZ(RV["top"] - 0.08), (b_ - a_) * K, (RV["top"] - 0.08 - RV["bottom"]) * K, "k w3 fcc")
    s.rect(FX(RV["u1"]), FZ(RV["floor"]), (RV["u1"] - RV["u0"]) * K, (RV["floor"] - RV["bottom"]) * K, "k w3 fcc")
    s.rect(FX(RV["u1"] + 0.02), FZ(RV["top"]), (RV["u1"] - RV["u0"] + 0.04) * K, 0.08 * K, "k w2 fs")
    s.line((FX(RV["u0"]), FZ(LV["tn"])), (FX(umin), FZ(LV["tn"])), "k w2")
    # pump A seen from its inlet end, on the plinth; tee and valves beyond, near the door
    s.rect(FX(RV["pu"] + 0.14), FZ(RV["base"]), 0.28 * K, RV["plinth"] * K, "k w2 fcc")
    pool_pump_end(s, lambda d: FX(RV["pu"] - d), FZ(RV["base"]), K)
    tube(s, [(FX(RV["pu"]), FZ(RV["z_out"])), (FX(RV["pu"]), FZ(RV["z_tee"])), (FX(RV["tee_u"]), FZ(RV["z_tee"]))], "t0", 0.063 * K)
    s.circ(FX(RV["tee_u"]), FZ(RV["z_tee"]), 0.063 * K / 2 + 0.5, "k w2 fs")
    # suction A0: strainer in the pit, through the wall, riser behind the wall, up through the floor into the pump inlet
    ix0, ix1, ir = U0_ + INTAKE["x0"], U0_ + INTAKE["x1"], INTAKE["D"] / 2
    tube(s, [(FX(ix0), FZ(STUB_Z)), (FX(RV["pu"]), FZ(STUB_Z)), (FX(RV["pu"]), FZ(RV["z_in"]))], "t0", 0.063 * K)
    bands2(s, FX(ix0), FX(ix1), FZ(STUB_Z), ir * K, STEEL2, 0.3)
    for i in range(4):
        s.circ(FX(ix0) - (i + 0.5) * (ix1 - ix0) * K / 4, FZ(STUB_Z), 0.4, "k w1 fk")
    s.rect(FX(WALL_OUT) - 0.4, FZ(STUB_Z) - 2.0, WALL * K + 0.8, 4.0, "k w1 dash")
    s.rect(FX(RV["pu"]) - 2.2, FZ(RV["floor"] - 0.06) - 0.5, 4.4, 1.0, "k w2 fk")
    # water line carried through the compartment: the pump inlet is above it
    zw = FZ(LV["water"])
    s.add(f'<line x1="{FX(U0_):.2f}" y1="{zw:.2f}" x2="{FX(umin):.2f}" y2="{zw:.2f}" style="stroke:{WATER_C};stroke-width:.4;stroke-dasharray:2.2 1"/>')
    s.add("</g>")
    for yb in (FZ(ZB1 - 0.01) - 0.4, FZ(ZB2 + 0.01) + 0.4):
        s.add(f'<path d="M{x0:.2f} {yb:.2f} l {w * 0.30:.2f} 0 l 2 -1.6 l 2 3.2 l 2 -1.6 l {w * 0.70 - 6:.2f} 0" style="fill:none;stroke:var(--ink);stroke-width:.3"/>')
    for z, t_, u_, sd in [(RV["top"], f"{RV['top']:+.2f}", RV["u0"] - 0.08, "r"), (RV["z_in"], f"{RV['z_in']:+.2f} aspiration", RV["u0"] - 0.08, "r"),
                          (LV["water"], f"{LV['water']:+.2f} eau", U0_ + 0.45, "l"),
                          (FLOOR_DEEP, f"{FLOOR_DEEP:+.2f} fond", U0_ + 0.70, "r"), (pf, f"{pf:+.2f}", U0_ + 0.53, "l")]:
        s.level(FX(u_), FZ(z), t_, side=sd, section=True)
    s.dim((FX(RV["pu"] - 0.30), FZ(pf)), (FX(RV["pu"] - 0.30), FZ(RV["z_in"])), 0, f"{RV['z_in'] - pf:.2f}", size=2.3)
    s.t(FX(RV["pu"] - 0.36), (FZ(pf) + FZ(RV["z_in"])) / 2 + 9, "levée en fin", "t tiny2", "start", size=1.9)
    s.t(FX(RV["pu"] - 0.36), (FZ(pf) + FZ(RV["z_in"])) / 2 + 11.5, "de vidange", "t tiny2", "start", size=1.9)
    s.t(FX(RV["u"]), FZ(RV["top"]) - 2.0, "CT", "t tiny2 b red-t", "middle")
    s.t(FX(U0_ + 0.37), FZ(LV["water"]) + 12, "BASSIN", "t tiny2 b", "middle")
    s.t(FX((ix0 + ix1) / 2), FZ(STUB_Z) - 4.2, "crépine", "t tiny2 b", "middle", size=2.0)
    s.t(FX(RV["pu"]) + 1.8, FZ(-1.10), "A0", "t tiny2 b", "start")
    s.t(FX(RV["pu"]), FZ(RV["top"] - 0.08) + 3.0, "pompe A (vue en bout)", "t tiny2", "middle", size=1.9)
    return FX, FZ


def vc05():
    s = S("c5")
    # ---- D-D 1/25 : the whole suction, pit to pump
    s.t(22, 18, "COUPE D-D : PUISARD → ASPIRATION A0 → POMPE  1/25", "t cl", "start")
    draw_dd(s, 22, 30, 40)
    s.t(22, 126, f"Pompe au-dessus du plan d'eau : une fuite côté aspiration fait entrer de l'air, elle ne vide pas le bassin.", "t tiny2", "start", size=2.15)
    # ---- E-E 1/20 : the compartment along the pump
    s.t(122, 18, "COUPE E-E : COMPARTIMENT CT, VUE VERS LA PORTE (NO)  1/20", "t cl", "start")
    pts = draw_ct_long(s, 122, 30, 50)
    places = [(150, 58), (172, 44), (199, 46), (216, 90), (182, 46), (196, 40), (148, 40), (151, 92), (138, 92), (192, 92), (168, 34), (128, 40), (160, 36)]
    _num_marks(s, pts, places)
    # ---- AL box 1/10
    s.t(222, 18, "BOÎTIER AL  1/10 (sur poteau, hors volumes)", "t cl", "start")
    alp = draw_al_box(s, 224, 24)
    for i, (txt, (xx, yy)) in enumerate(alp):
        ly = 26 + i * 6.6
        s.add(f'<polyline points="{xx:.2f},{yy:.2f} {262:.2f},{ly:.2f} {264:.2f},{ly:.2f}" style="fill:none;stroke:var(--ink);stroke-width:.18"/>')
        s.circ(xx, yy, 0.45, "k w1 fk")
        s.t(265, ly + 0.8, txt, "t tiny2", "start", size=2.0)
    s.t(265, 26 + 6 * 6.6 + 0.8, f"IP65, fermé à clé, à {POOL['u0'] - AL['u']:.2f} m du bassin", "t tiny2 b", "start", size=2.1)
    s.t(222, 82, "REPÈRES DE LA COUPE E-E", "t cl", "start")
    _num_list(s, 224, 88, pts, dy=3.75, size=2.05)
    # ---- pump A 1/10 with its parts
    K = 100
    s.t(22, 140, f"POMPE A : POMPE DE PISCINE AUTO-AMORÇANTE {PUMP['cv']:g} CV {C.U_PUMP:.0f} V AVEC PRÉFILTRE  1/10", "t cl", "start")
    X = lambda p: 30 + p * K
    zb = 188
    pp = pool_pump_side(s, X, zb, K)
    s.dim((X(0), zb + 5), (X(PUMP["L"]), zb + 5), 0, f"≈ {PUMP['L']:.2f}", size=2.4)
    s.dim((X(PUMP["L"]) + 6, zb), (X(PUMP["L"]) + 6, zb - (PUMP["pot_top"] + PUMP["lid"]) * K), 0, f"≈ {PUMP['pot_top'] + PUMP['lid']:.2f}", size=2.4)
    s.dim((X(PUMP["L"]) + 12, zb), (X(PUMP["L"]) + 12, pp["inlet"][1]), 0, f"{PUMP['z_in']:.2f}", size=2.2)
    parts = [("ventilateur et capot du moteur", pp["fan"]), ("moteur 230 V mono, condensateur, protection thermique", pp["motor"]),
             ("boîte à bornes : câble 3G2,5 depuis AL (PE)", pp["terminal"]), ("corps de pompe (volute) et turbine", pp["volute"]),
             ("refoulement Ø63 vers le té", pp["outlet"]), ("couvercle transparent à bague de serrage", pp["lid"]),
             ("panier du préfiltre : arrête feuilles et cheveux", pp["pot"]), ("aspiration Ø63 + raccord union (vers VA)", pp["nozzle"]),
             ("socle et pattes de fixation (plots antivibratiles)", pp["base"])]
    places = [(26, 152), (44, 150), (52, 146), (68, 148), (73, 146), (84, 148), (100, 160), (97, 182), (60, 196)]
    _num_marks(s, parts, places)
    _num_list(s, 112, 152, parts, dy=4.0, size=2.15)
    # ---- comparison with the v2.4 pump
    cmp_rows = [("Place", "couchée au fond, sous la cage", "au sec, dans CT fermé à clé"),
                ("Tension", "24 V CC (TBTS)", "230 V mono, classe I, DDR 30 mA"),
                ("Dans l'eau", "pompe et câble", "rien (projecteurs 12 V seulement)"),
                ("Entretien", "sortir la pompe à la perche", "ouvrir le couvercle, vider le panier"),
                ("Bruit", "aucun (sous l'eau)", "léger ronronnement, CT en pierre"),
                ("Coût pompe et alimentation", "9 400 MAD HT", f"{money(PUMP['cost'] + 900 + 1000)} MAD HT"),
                ("Électricité par an", "≈ 340 MAD", f"≈ {money(round(C.ops_costs()['cost']))} MAD")]
    s.t(206, 142, "POMPE 24 V AU PUISARD (v2.4) OU POMPE A (v2.5)", "t cl", "start")
    table(s, 206, 144, ("", "v2.4.1", "v2.5.0 (retenue)"), cmp_rows, (30, 37, 39), rh=4.4, size=2.1, align="lll")
    # ---- requirements
    rows = [("Type", f"pompe de piscine centrifuge auto-amorçante avec préfiltre intégré (panier, couvercle transparent), {PUMP['cv']:g} CV (P2 ≈ {PUMP['p2']:.2f} kW)"),
            ("Alimentation", f"{C.U_PUMP:.0f} V monophasé, classe I (PE relié), IPX5, protection thermique intégrée ; P1 ≤ {PUMP['p1_max']:.0f} W, {RC['i_pump']:.1f} A"),
            ("Points de fonctionnement", f"≥ {C.Q_C:.0f} m³/h à {PUMP['head']} mCE (cascade, V1 règle le débit) et ≥ {C.Q_GARDEN:.0f} m³/h à {PUMP['head_2']} mCE (fin de vidange)"),
            ("Auto-amorçage", f"≥ {PUMP['self_prime']:.0f} m : hauteur d'aspiration en fin de vidange {RC['lift_end']:.2f} m pertes comprises ; NPSH disponible {RC['npsh_a']:.1f} m"),
            ("Raccords", "aspiration et refoulement Ø63 à coller ou raccords union Ø63 ; manchons souples des deux côtés"),
            ("Encombrement", f"≈ {PUMP['L']:.2f} × {PUMP['W']:.2f} × {PUMP['H']:.2f} m : entre dans CT ({RV['av']:.2f} × {RV['au']:.2f} intérieur) avec VA et 10 cm devant le ventilateur"),
            ("Bruit", "≤ 60 dB(A) à 1 m ; posée sur plots antivibratiles, porte de CT fermée, marche de jour à l'horloge"),
            ("Consommation", f"≈ {RC['p1']:.0f} W en cascade (V1 réglée), {money(C.ops_costs()['hours'])} h/an : ≈ {money(round(C.ops_costs()['energy']))} kWh, {money(round(C.ops_costs()['cost']))} MAD/an")]
    s.t(22, 212, "CARACTÉRISTIQUES EXIGÉES DE LA POMPE A", "t cl", "start")
    table(s, 22, 214, ("Critère", "Exigence"), rows, (34, 254), rh=4.4, size=2.2, align="ll")
    notes = ["La pompe ne va jamais dans l'eau. Dans le compartiment CT (volume 1), elle est admise parce que CT n'est accessible qu'avec une clé",
             "et que l'ouverture de la porte coupe tous les conducteurs actifs (contact de porte → KM1 dans AL), avec DDR 30 mA et liaison équipotentielle.",
             "Conformité non vérifiée : un électricien qualifié valide ce concept (NF C 15-100 section 702 / CEI 60364-7-702) avant l'achat."]
    s.t(22, 260, "À SAVOIR", "t cl red-t", "start")
    for i, t_ in enumerate(notes):
        s.t(22, 266 + i * 4.5, t_, "t tiny2", "start", size=2.3)
    return _frame(s, "VC-05", "VC-05 Pompe et compartiment CT")


def pump_figure():
    s = S("pumpfig")
    K = 160
    X = lambda p: 14 + p * K
    zb = 60
    pool_pump_side(s, X, zb, K)
    s.dim((X(0), zb + 7), (X(PUMP["L"]), zb + 7), 0, f"≈ {PUMP['L']:.2f} m", size=4.4)
    s.t(X(0.25), 8, "moteur 230 V", "t tiny2 b", "middle", size=4.0)
    s.t(X(0.52), 0, "couvercle et panier du préfiltre", "t tiny2 b", "middle", size=4.0)
    s.t(X(0.80), zb - 22, "aspiration (A0)", "t tiny2 b", "start", size=4.0)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="4 -6 170 82" class="sheet conn" role="img" aria-label="Pompe de piscine auto-amorçante avec préfiltre, élévation">'
            + "\n".join(s.o) + "</svg>")


# ==========================================================================
# Shared plan pieces (site u-v) and helpers for the whole variant C package
# ==========================================================================

U0, V0 = POOL["u0"], POOL["v0"]
SEC_A_Y = 2.70                 # A-A cut, pool-local y (through the pit and the cascade)
SEC_B_X = (PIT["x0"] + PIT["x1"]) / 2   # B-B cut, pool-local x (axis of the pit)
SEC_D_V = V0 + A0_Y                     # D-D cut (VC-05), along the suction A0
NET_C = [("t0", "A0 Ø63 : puisard → pompe (CT)"), ("t1", "Tube 1 Ø63 : CT → cascade"), ("t2", "Tube 2 PEHD Ø50 : CT → jardin"),
         ("elec", "230 V : villa → AL → pompe (CT)"), ("selv", "TBTS 12 V : projecteurs"), ("drain", "Drain périphérique")]


def _frame(s, num, title):
    _sub = SH.FRAME_SUB
    SH.FRAME_SUB = C.SUBTITLE
    frame(s, num)
    SH.FRAME_SUB = _sub
    s.title = title
    return s


def tube(s, pts, kind, w=0.9, op=1.0):
    col = TUBE[kind][0]
    dash = ";stroke-dasharray:2.4 .9" if kind == "t2" else ""
    s.add(f'<polyline points="{_pts(pts)}" style="fill:none;stroke:{col};stroke-width:{w:.2f};stroke-linejoin:round;stroke-linecap:round;opacity:{op}{dash}"/>')


def legend_c(s, x, y, items=None, w=86, title="LÉGENDE DES RÉSEAUX"):
    items = items or NET_C
    s.rect(x - 2, y - 1, w, len(items) * 5.0 + 7, "k w1 fs")
    s.t(x, y + 3.4, title, "t cl", "start")
    for i, (k_, txt) in enumerate(items):
        yy = y + 8.0 + i * 5.0
        if k_ in TUBE:
            tube(s, [(x, yy), (x + 9, yy)], k_, 1.1)
        elif k_ == "drain":
            s.line((x, yy), (x + 9, yy), "pipe-d w2")
        elif k_.startswith("box:"):
            s.rect(x, yy - 2.0, 9, 3.6, "k w1 " + k_[4:])
        else:
            s.line((x, yy), (x + 9, yy), f"{k_} w3" if k_ in ("elec", "selv") else k_)
        s.t(x + 12, yy + 1.0, txt, "t cs", "start")


def draw_pit_plan(s, P, holes=True, pump=True):
    u0, v0, u1, v1 = U0 + PIT["x0"], V0 + PIT["y0"], U0 + PIT["x1"], V0 + PIT["y1"]
    s.pl([P(*p) for p in rect_uv(u0, v0 - 0.03, u1 + 0.03, v1 + 0.03)], "k w1", True)
    s.pl([P(*p) for p in rect_uv(u0, v0, u1, v1)], "k w3 fs", True)
    if holes:
        for i in range(5):
            for j in range(19):
                x_, y_ = P(u0 + 0.05 + i * 0.10, v0 + 0.05 + j * 0.10)
                s.circ(x_, y_, max(0.012 * s.k, 0.16), "k w1 fk")
    if pump:
        r = INTAKE["D"] / 2
        s.pl([P(*p) for p in rect_uv(U0 + INTAKE["x0"], V0 + A0_Y - r, U0 + INTAKE["x1"], V0 + A0_Y + r)], "k w1 dash", True)


CASCADE = C.CASC                                  # the cascade is now on the NW wall (deep end), above the pit
CASC_BACK = C.CASC_BACK_C
CASC_V = (V0 + CASCADE["y0"], V0 + CASCADE["y1"])
CASC_MID = C.CASC_MID_V


def draw_cascade_plan(s, P):
    s.pl([P(*p) for p in rect_uv(CASC_BACK, CASC_V[0], U0, CASC_V[1])], "red w3 fcc", True)
    s.line(P(U0 + 0.06, CASC_MID - SLOT["width"] / 2), P(U0 + 0.06, CASC_MID + SLOT["width"] / 2), "red w4")


def draw_rv_plan(s, P, c="red w3 fcc", pump=False):
    """Technical compartment CT at the SW end of the cascade wall (outer walls, inner space, door on the NW face)."""
    s.pl([P(*p) for p in rect_uv(RV["u0"], RV["v0"], RV["u1"], RV["v1"])], c, True)
    s.pl([P(*p) for p in rect_uv(RV["iu0"], RV["iv0"], RV["iu1"], RV["iv1"])], "k w1 fs", True)
    dw = RV["door"][2]
    s.line(P(RV["u0"] - 0.02, RV["v"] - dw / 2), P(RV["u0"] - 0.02, RV["v"] + dw / 2), "k w4")
    if pump:
        s.pl([P(*p) for p in rect_uv(RV["pu"] - PUMP["W"] / 2, RV["pv0"], RV["pu"] + PUMP["W"] / 2, RV["pv_in"])], "k w1 fk", True)


def draw_al_plan(s, P):
    x_, y_ = P(AL["u"], AL["v"])
    w_, h_ = max(AL["w"] * s.k, 2.4), max(0.16 * s.k, 1.4)
    s.rect(x_ - w_ / 2, y_ - h_ / 2, w_, h_, "k w2 fk")


# ==========================================================================
# VC-02  Plan général du bassin  1/50 (villa at the top, driveway on the left, as VB-02 / PL-03)
# ==========================================================================

def vc02():
    s = S("c2")
    UMIN, VMIN, VMAX = 3.95, 16.85, 25.20
    P, k = rot_view(300, 22, UMIN, VMIN, 50)
    s.k = k
    UMAX = UMIN + (300 - 22) / k
    Lp = lambda x, y: P(*pool_xy(x, y))
    y_b = 22 + (VMAX - VMIN) * k
    s.add(f'<defs><clipPath id="c2v"><rect x="22" y="22" width="278" height="{y_b - 22:.2f}"/></clipPath></defs><g clip-path="url(#c2v)">')
    s.pl([P(*p) for p in rect_uv(UMIN, VMIN, UMAX, VMAX)], "k w1 fgz", True)
    s.pl([P(*p) for p in rect_uv(HOUSE["u0"], VMIN, HOUSE["u1"], DECK[1])], "k w1 ftl", True)
    s.pl([Lp(-WALK, -WALK), Lp(POOL_L + WALK, -WALK), Lp(POOL_L + WALK, POOL_W + WALK), Lp(-WALK, POOL_W + WALK)], "k w2 fs", True)
    for i in range(int(POOL_L / 0.5) + 1):
        s.line(Lp(i * 0.5, -WALK), Lp(i * 0.5, 0), "k w1")
        s.line(Lp(i * 0.5, POOL_W), Lp(i * 0.5, POOL_W + WALK), "k w1")
    for i in range(int(POOL_W / 0.5) + 1):
        s.line(Lp(POOL_L, i * 0.5), Lp(POOL_L + WALK, i * 0.5), "k w1")
        if not (RV["v0"] - V0 - 1e-6 < i * 0.5 < CASCADE["y1"] + 1e-6):
            s.line(Lp(-WALK, i * 0.5), Lp(0, i * 0.5), "k w1")
    s.pl([Lp(-WALK - 0.30, CASCADE["y0"]), Lp(0, CASCADE["y0"]), Lp(0, CASCADE["y1"]), Lp(-WALK - 0.30, CASCADE["y1"])], "k w1 fgz", True)
    s.pl([Lp(-0.23, -0.23), Lp(POOL_L + 0.23, -0.23), Lp(POOL_L + 0.23, POOL_W + 0.23), Lp(-0.23, POOL_W + 0.23)], "k w1 dash", True)
    draw_cascade_plan(s, P)
    s.pl([Lp(0, 0), Lp(POOL_L, 0), Lp(POOL_L, POOL_W), Lp(0, POOL_W)], "red w4 fw", True)
    for x in (DEEP_FLAT, SLOPE_END):
        s.line(Lp(x, 0), Lp(x, POOL_W), "k w1 dash")
    s.line(Lp(BREAK_X, 0), Lp(BREAK_X, POOL_W), "k w3 dash")
    for i in range(STEP["n_tread"] + 1):
        xx = POOL_L - i * STEP["tread"]
        s.line(Lp(xx, 0), Lp(xx, STEP["width"]), "k w2")
    s.line(Lp(STEP["x0"], STEP["width"]), Lp(POOL_L, STEP["width"]), "k w2")
    draw_pit_plan(s, P)
    # networks
    s.pl([P(*p) for p in rect_uv(POOL["u0"] - 0.53, POOL["v0"] - 0.53, POOL["u1"] + 0.53, POOL["v1"] + 0.53)], "pipe-d w1", True)
    tube(s, [Lp(INTAKE["x1"], A0_Y), Lp(0.0, A0_Y)] + [P(*p) for p in ROUTES["A0"]], "t0", 1.3)
    tube(s, [P(*p) for p in ROUTES["T1"]], "t1", 1.3)
    tube(s, [P(*p) for p in ROUTES["T2"]], "t2", 1.3)
    s.pl([P(*p) for p in ROUTES["PWR"]], "elec w3")
    s.pl([P(*p) for p in ROUTES["LIGHT"]], "selv w3")
    for (x, y) in FITTINGS["lights"]:
        s.line(P(U0 + x, V0 - 0.40), P(U0 + x, V0), "selv w3")
    draw_rv_plan(s, P, pump=True)
    tube(s, [P(RV["pu"], RV["pv_out"]), P(RV["tee_u"], RV["pv_out"])], "t0", 1.0)
    tube(s, [P(RV["tee_u"], RV["pv_out"]), P(RV["tee_u"], RV["iv1"])], "t1", 1.0)
    tube(s, [P(RV["tee_u"], RV["pv_out"]), P(RV["tee_u"], RV["iv0"] + 0.12)], "t2", 1.0)
    tube(s, [P(RV["pu"], RV["pv_in"]), P(RV["pu"], RV["riser_v"])], "t0", 1.0)
    s.add("</g>")
    for (x, y) in FITTINGS["lights"]:
        a_, b_ = Lp(x - 0.12, 0), Lp(x + 0.12, 0)
        s.arc(a_, 0.12 * k, 0.12 * k, 0, 1, b_, "k w2 flt")
    for (x, y) in FITTINGS["ladder"]:
        s.pl([Lp(x - 0.25, 0), Lp(x + 0.25, 0), Lp(x + 0.25, 0.45), Lp(x - 0.25, 0.45)], "k w1 fs", True)
        for j in range(3):
            s.line(Lp(x - 0.25, (j + 0.5) * 0.15), Lp(x + 0.25, (j + 0.5) * 0.15), "k w1")
    # tags
    def tag(x, y, t_, a="middle", c="t lab b"):
        s.t(x, y, t_, c, a)
    for i, (x, y) in enumerate(FITTINGS["lights"]):
        x_, y_ = Lp(x, 0.45)
        tag(x_, y_ + 1.0, f"P{i + 1}")
    x_, y_ = Lp(FITTINGS["ladder"][0][0], 0.70)
    tag(x_, y_ + 1.0, "ECH")
    x_, y_ = Lp(PIT["x1"] + 0.08, (PIT["y0"] + PIT["y1"]) / 2)
    tag(x_ - 0.6, y_ + 1.0, "PU", "end")
    x_, y_ = P(RV["u"], RV["v0"])
    tag(x_, y_ - 1.6, "CT", "middle", "t lab b red-t")
    x_, y_ = P(CASC_BACK - 0.30, CASC_V[1] - 0.25)
    tag(x_, y_ + 1.0, "CAS", "start", "t lab b red-t")
    x_, y_ = P(4.95, RV["iv0"] + 0.12)
    s.t(x_, y_ - 1.6, "tube 2 → verger", "t tiny2 b", "start")
    x_, y_ = P(4.95, RV["v0"] + 0.18)
    s.t(x_, y_ + 3.4, "230 V pompe ← AL", "t tiny2", "start")
    x_, y_ = P(9.0, V0 - 0.40)
    s.t(x_, y_ - 4.2, "câbles 12 V des projecteurs (depuis AL)", "t tiny2", "middle")
    # depth info
    x_, y_ = Lp(BREAK_X - 0.12, 2.5)
    s.t(x_, y_, f"rupture de pente - prof. {WATER_BREAK:.2f}", "t tiny2 b", "middle", -90)
    x_, y_ = Lp(7.90, 3.55)
    s.t(x_, y_, f"ZONE ENFANTS - prof. {WATER_SHALLOW:.2f}", "t lab b")
    for x, txt in [(1.05, f"fond {FLOOR_DEEP:+.2f}"), (BREAK_X + 0.35, f"fond {FLOOR_BREAK:+.2f}"), (SLOPE_END + 0.35, f"fond {FLOOR_SHALLOW:+.2f}")]:
        x_, y_ = Lp(x, 4.45)
        s.level(x_, y_, txt, "l")
    x_, y_ = Lp(5.4, 1.30)
    s.t(x_, y_, "BASSIN 10.00 × 5.00 - plan d'eau 50 m² (inchangé)", "t lab b red-t")
    s.t(x_, y_ + 6.0, f"Volume {hu(Q['water_vol'])} m³ - profil et structure de l'indice E", "t lab red-t")
    x_, y_ = P(11.5, 17.35)
    s.t(x_, y_, "Plage solarium (phase 2)", "t lab mute")
    # dimensions
    vb = POOL["v1"] + WALK
    chain = [POOL["u1"] + WALK, POOL["u1"], U0, CASC_BACK, RV["u0"]]
    for a_, b_ in zip(chain, chain[1:]):
        s.dim(P(a_, vb), P(b_, vb), -7, f"{a_ - b_:.2f}")
    x_, y_ = P((POOL["u0"] + POOL["u1"]) / 2, vb)
    s.t(x_, y_ + 15.5, "Tube 1 dans le mur de cascade ; tube 2 PEHD Ø50 en tranchée vers le verger - essai de pression 24 h avant remblai", "t lab")
    ys = [0, RV["v0"] - V0, CASCADE["y0"], CASCADE["y1"], POOL_W]
    for a_, b_ in zip(ys, ys[1:]):
        s.dim(P(RV["u0"] - 0.22, V0 + a_), P(RV["u0"] - 0.22, V0 + b_), 0, f"{b_ - a_:.2f}", size=2.6)
    xn = 2.25
    yn = [0, PIT["y0"], PIT["y1"], POOL_W]
    for a_, b_ in zip(yn, yn[1:]):
        s.dim(Lp(xn, a_), Lp(xn, b_), 0, f"{b_ - a_:.2f}", size=2.6)
    s.dim(Lp(PIT["x0"], PIT["y0"]), Lp(PIT["x1"], PIT["y0"]), -3, f"{PIT['x1'] - PIT['x0']:.2f}", size=2.6)
    # section marks + callouts
    sec_mark(s, P(UMAX - 0.12, V0 + SEC_A_Y), P(UMIN + 0.20, V0 + SEC_A_Y), "A")
    sec_mark(s, P(U0 + SEC_B_X, VMIN + 0.60), P(U0 + SEC_B_X, VMAX - 0.35), "B")
    sec_mark(s, P(U0 + 0.95, CASC_MID), P(CASC_BACK - 0.30, CASC_MID), "C")
    sec_mark(s, P(U0 + 0.95, SEC_D_V), P(RV["u0"] - 0.30, SEC_D_V), "D")
    x_, y_ = Lp(0.95, PIT["y1"] + 0.45)
    callout(s, x_, y_, "D1", "VC-04")
    x_, y_ = P(CASC_BACK - 0.10, CASC_V[1] + 0.45)
    callout(s, x_, y_, "D2", "VC-06")
    x_, y_ = P(RV["u"], RV["v0"] - 0.60)
    callout(s, x_, y_, "D3", "VC-05")
    band_north(s, 180 - U_ANG)
    # legend, network legend, levels, notes
    lg = [("PU", f"Puisard {CAGE['L']:.2f} × {CAGE['W']:.2f} × {PIT['depth']:.2f} (fond {PIT['floor']:+.2f}) sous cage inox perforée au ras du fond : prise d'eau, crépine (VC-04)"),
          ("A0", "Aspiration Ø63 : de la crépine du puisard, à travers le voile NO, jusqu'à la pompe dans CT"),
          ("CT", f"Compartiment {RV['u1'] - RV['u0']:.2f} × {RV['v1'] - RV['v0']:.2f} au bout de la cascade, porte à clé : pompe A 230 V, VA, té, V1 (tube 1), V2 (tube 2) - VC-05"),
          ("CAS", f"Mur de cascade {CASCADE['y1'] - CASCADE['y0']:.2f} × {CASCADE['thick']:.2f} sur le voile NO, au-dessus du puisard, arase {CASCADE['top']:+.2f}, lame 600 × 6 mm à {SLOT['level']:+.2f}"),
          ("AL", f"Boîtier électrique sur poteau, à {U0 - AL['u']:.2f} m du bassin, hors de ce plan (VC-07)"),
          ("P1-P3, ECH", "Projecteurs LED 12 V et échelle inox 316L (inchangés)")]
    s.t(24, 196, "REPÈRES", "t cl", "start")
    table(s, 24, 198, ("Repère", "Désignation"), lg, (20, 136), rh=4.6, size=2.5)
    legend_c(s, 186, 195, w=76)
    lv = [("Margelle / plan d'eau", f"{LV['coping']:+.2f} / {LV['water']:+.2f}"), ("Arase cascade / lame d'eau", f"{CASCADE['top']:+.2f} / {SLOT['level']:+.2f}"),
          ("Té dans CT (tubes 1 et 2)", f"{RV['z_tee']:+.2f}"), ("Aspiration de la pompe, dans CT", f"{RV['z_in']:+.2f}"),
          ("Fond du compartiment CT", f"{RV['floor']:+.2f}"), ("Fond du bassin (grand fond)", f"{FLOOR_DEEP:+.2f}"),
          ("Crépine et A0, au puisard", f"{STUB_Z:+.2f}"), ("Fond du puisard", f"{PIT['floor']:+.2f}")]
    s.t(186, 236, "NIVEAUX (±0.00 = sol fini RDC)", "t cl", "start")
    table(s, 186, 238, ("Élément", "Niveau"), lv, (88, 34), rh=4.3, size=2.5, align="lr")
    notes = ["Même bassin que l'indice E : dimensions, implantation, niveaux, profil du fond, structure ; finition époxy + frise de zellige.",
             "Supprimés : local technique, filtre, bondes BF1-BF2, prise balai, skimmers SK1-SK2, buses R1-R4.",
             "Ajoutés : puisard + cage (prise d'eau), mur de cascade, compartiment CT avec la pompe A 230 V, boîtier AL.",
             "Pièces à sceller posées avant coulage ; tranchées remblayées après l'essai de pression 24 h."]
    s.t(24, 236, "NOTES", "t cl", "start")
    for i, n in enumerate(notes):
        s.t(24, 242 + i * 4.6, n, "t tiny2", "start")
    return _frame(s, "VC-02", "VC-02 Plan général")


# ==========================================================================
# VC-03  Coupes A-A (longitudinale) et B-B (dans l'axe de la pompe)  1/50, aciers
# ==========================================================================

def vc03():
    s = S("c3")
    k = 20
    fin = FINISH
    zb_deep = FLOOR_DEEP - fin - SLAB - BLIND - HERISSON
    pit_floor = PIT["floor"]
    pit_struct = pit_floor - fin - 0.20
    zb_pit = pit_struct - BLIND - HERISSON
    sx0, sx1 = PIT["x0"], PIT["x1"]
    ir = INTAKE["D"] / 2
    # ---------------- A-A : pool-local x, looking SW (towards the villa), NW on the right
    XMIN, XMAX = -2.20, 11.15
    XR = 292
    X = lambda x: XR - (x - XMIN) * k
    Z = lambda z: 34 + (0.15 - z) * k
    wall_o = -(fin + WALL)
    _earth(s, X, Z, XMIN, XMAX, LV["tn"], zb_pit - 0.30)
    for (xa, xb_) in ((POOL_L + fin + WALL, POOL_L + fin + WALL + 0.45), (wall_o - 0.45, wall_o)):
        s.pl([(X(xa), Z(LV["tn"])), (X(xb_), Z(LV["tn"])), (X(xb_), Z(FLOOR_DEEP - 0.5 if xa < 0 else FLOOR_SHALLOW - 0.5)), (X(xa), Z(FLOOR_DEEP - 0.5 if xa < 0 else FLOOR_SHALLOW - 0.5))], "k w1 fgr", True)
    prof = list(PROFILE)
    xl, xr_ = wall_o, POOL_L + fin + WALL

    def band(off_top, off_bot, cls):
        top = [(xl, prof[0][1] - off_top)] + [(x, z - off_top) for x, z in prof] + [(xr_, prof[-1][1] - off_top)]
        bot = [(xr_, prof[-1][1] - off_bot)] + [(x, z - off_bot) for x, z in reversed(prof)] + [(xl, prof[0][1] - off_bot)]
        s.pl([(X(a), Z(b)) for a, b in top + bot], cls, True)
    band(fin + SLAB + BLIND, fin + SLAB + BLIND + HERISSON, "k w1 fst")
    band(fin + SLAB, fin + SLAB + BLIND, "k w1 fs")
    band(fin, fin + SLAB, "k w3 fcc")
    s.pl([(X(wall_o), Z(FLOOR_DEEP - fin - SLAB)), (X(sx1 + 0.20 + fin), Z(FLOOR_DEEP - fin - SLAB)), (X(sx1 + 0.20 + fin), Z(zb_pit)), (X(wall_o), Z(zb_pit))], "k w1 fst", True)
    s.pl([(X(wall_o), Z(FLOOR_DEEP - fin)), (X(sx1 + 0.20 + fin), Z(FLOOR_DEEP - fin)), (X(sx1 + 0.20 + fin), Z(pit_struct)), (X(wall_o), Z(pit_struct))], "k w3 fcc", True)
    for xa in (wall_o, POOL_L + fin):
        zbot = (prof[0][1] if xa < 0 else prof[-1][1]) - fin
        s.rect(min(X(xa), X(xa + WALL)), Z(LV["beam_top"]), WALL * k, (LV["beam_top"] - zbot) * k, "k w3 fcc")
    s.rect(min(X(POOL_L - 0.03), X(POOL_L + 0.50)), Z(LV["coping"]), 0.53 * k, 0.07 * k, "k w2 fs")
    # cascade on the NW wall (cut at y = 2.70), right above the pit
    s.pl([(X(-CASCADE["thick"]), Z(CASCADE["top"])), (X(0), Z(CASCADE["top"])), (X(0), Z(LV["beam_top"])), (X(-CASCADE["thick"]), Z(LV["beam_top"]))], "red w3 fcc", True)
    s.pl([(X(0.08), Z(SLOT["level"])), (X(-0.05), Z(SLOT["level"]))], "red w4")
    s.add(f'<path d="M{X(0.08):.2f} {Z(SLOT["level"]):.2f} q {-0.10 * k:.2f} {0.05 * k:.2f} {-0.13 * k:.2f} {(SLOT["level"] - LV["water"]) * k:.2f}" class="red w2"/>')
    # water, pit, steps, lights, ladder
    wpts = [(0, LV["water"])] + [(x, z) for x, z in prof] + [(POOL_L, LV["water"])]
    s.pl([(X(a), Z(b)) for a, b in wpts], "k w1 fw", True)
    s.pl([(X(sx0), Z(FLOOR_DEEP)), (X(sx1), Z(FLOOR_DEEP)), (X(sx1), Z(pit_floor)), (X(sx0), Z(pit_floor))], "k w1 fw", True)
    s.line((X(sx0), Z(FLOOR_DEEP)), (X(sx1), Z(FLOOR_DEEP)), "k w4")
    sp = [(POOL_L, LV["coping"] - STEP["rise"])]
    for i in range(STEP["n_tread"]):
        xa = POOL_L - STEP["tread"] * (i + 1)
        z1 = LV["coping"] - STEP["rise"] * (i + 1)
        sp += [(xa, z1), (xa, z1 - STEP["rise"])]
    s.pl([(X(a), Z(b)) for a, b in sp + [(POOL_L, FLOOR_SHALLOW)]], "k w1")
    for (x, y) in FITTINGS["lights"]:
        s.circ(X(x), Z(LV["water"] - LIGHT_DEPTH), 1.4, "k w1 flt")
    s.rect(X(FITTINGS["ladder"][0][0] + 0.25), Z(LV["coping"]), 0.5 * k, 1.2 * k, "k w1 dash")
    # intake strainer and suction A0 beyond (y = 1.62), up to the pump in the compartment CT beyond (y = 0.40 to 1.80)
    s.rect(X(INTAKE["x1"]), Z(STUB_Z + ir), (INTAKE["x1"] - INTAKE["x0"]) * k, 2 * ir * k, "k w1 dash")
    tube(s, [(X(INTAKE["x0"]), Z(STUB_Z)), (X(RISER_X), Z(STUB_Z)), (X(RISER_X), Z(RV["z_in"])), (X(RV["pu"] - U0 + PUMP["W"] / 2), Z(RV["z_in"]))], "t0", 1.26, 0.55)
    s.pl([(X(RV["u0"] - U0), Z(RV["top"])), (X(RV["u1"] - U0), Z(RV["top"])), (X(RV["u1"] - U0), Z(RV["bottom"])), (X(RV["u0"] - U0), Z(RV["bottom"]))], "k w1 dash", True)
    s.rect(X(RV["pu"] - U0 + PUMP["W"] / 2), Z(RV["base"] + PUMP["pot_top"] + PUMP["lid"]), PUMP["W"] * k, (PUMP["pot_top"] + PUMP["lid"]) * k, "k w1 dash")
    # tube 1 from the compartment, along the cascade wall to the distribution chamber
    tube(s, [(X(-0.30), Z(RV["z_tee"])), (X(-0.30), Z(SLOT["level"] - 0.01)), (X(-0.06), Z(SLOT["level"] - 0.01))], "t1", 1.26, 0.8)
    s.circ(X(-0.30), Z(RV["z_tee"]), 0.8, "k w1 fs")
    s.line((X(XMIN), Z(LV["tn"])), (X(-WALK - 0.03), Z(LV["tn"])), "k w2")
    s.line((X(POOL_L + 0.5), Z(LV["tn"])), (X(XMAX), Z(LV["tn"])), "k w2")
    for z, txt, xx, sd in [(LV["water"], f"{LV['water']:+.2f} eau", 4.0, "r"), (LV["coping"], f"{LV['coping']:+.2f}", 9.0, "r"),
                           (FLOOR_DEEP, f"{FLOOR_DEEP:+.2f}", 1.45, "r"), (pit_floor, f"{pit_floor:+.2f} puisard", -0.80, "r"),
                           (FLOOR_SHALLOW, f"{FLOOR_SHALLOW:+.2f}", 8.2, "r"), (CASCADE["top"], f"{CASCADE['top']:+.2f} arase", 0.30, "l"),
                           (SLOT["level"], f"{SLOT['level']:+.2f} lame", 0.45, "l")]:
        s.level(X(xx), Z(z), txt, side=sd, section=True)
    s.dim((X(1.35), Z(LV["water"])), (X(1.35), Z(FLOOR_DEEP)), 0, f"{WATER_DEEP:.2f}")
    s.dim((X(sx1 + 0.08), Z(FLOOR_DEEP)), (X(sx1 + 0.08), Z(pit_floor)), 0, f"{PIT['depth']:.2f}", size=2.4)
    chain = [-CASCADE["thick"], 0, sx1, POOL_L]
    zz = Z(zb_pit - 0.30) + 5
    for a_, b_ in zip(chain, chain[1:]):
        s.dim((X(a_), zz), (X(b_), zz), 0, f"{abs(b_ - a_):.2f}")
    s.t(X(SEC_B_X), Z(pit_floor - 0.62), "PU", "t tiny2 b")
    s.t(X(RV["u0"] - U0) + 1.5, Z(-0.45), "CT et pompe A (au-delà)", "t tiny2 b red-t", "start")
    s.t(X(RISER_X) + 1.5, Z(-1.75), "A0 (au-delà)", "t tiny2", "start")
    s.t(X(-0.20), Z(CASCADE["top"] + 0.32), "CAS", "t tiny2 b red-t")
    s.t(X(-0.30) + 2.0, Z(-0.70), "tube 1", "t tiny2", "start")
    s.t(X(POOL_L / 2), 22, f"COUPE A-A  (longitudinale à {SEC_A_Y:.2f} du bord SO, vue vers la villa)  1/50", "t ct", "middle")
    s.t(X(0.25), zz + 7, "GRAND FOND - PUISARD ET CASCADE (côté NO)", "t tiny2 b", "middle")
    s.t(X(POOL_L - 1.25), zz + 7, "PETIT BAIN - ESCALIER (côté allée)", "t tiny2 b", "middle")
    # ---------------- B-B : across the pool at the pump axis, looking NW, v to the right
    VMIN = POOL["v0"] - 2.40
    Xb = lambda v: 24 + (v - VMIN) * k
    Zb = lambda z: 150 + (0.15 - z) * k
    vmax = POOL["v1"] + 1.60
    pv0, pv1 = POOL["v0"], POOL["v1"]
    s.pl([(Xb(VMIN), Zb(LV["tn"])), (Xb(vmax), Zb(LV["tn"])), (Xb(vmax), Zb(zb_pit - 0.30)), (Xb(VMIN), Zb(zb_pit - 0.30))], "k w1 fea", True)
    s.rect(Xb(pv0 - WALL - fin - 0.45), Zb(LV["tn"]), (POOL_W + 2 * (WALL + fin + 0.45)) * k, (LV["tn"] - (FLOOR_DEEP - fin - SLAB)) * k, "k w1 fgr")
    s.rect(Xb(pv0 - WALL - fin - 0.45), Zb(FLOOR_DEEP - fin - SLAB), (POOL_W + 2 * (WALL + fin + 0.45)) * k, (BLIND + HERISSON) * k, "k w1 fst")
    s.rect(Xb(pv0 - WALL - fin), Zb(FLOOR_DEEP - fin), (POOL_W + 2 * (WALL + fin)) * k, SLAB * k, "k w3 fcc")
    sy0, sy1 = pv0 + PIT["y0"], pv0 + PIT["y1"]
    s.rect(Xb(sy0 - 0.20 - fin), Zb(FLOOR_DEEP - fin - SLAB), (sy1 - sy0 + 0.40 + 2 * fin) * k, (FLOOR_DEEP - fin - SLAB - zb_pit) * k, "k w1 fst")
    s.rect(Xb(sy0 - 0.20 - fin), Zb(FLOOR_DEEP - fin), (sy1 - sy0 + 0.40 + 2 * fin) * k, (FLOOR_DEEP - fin - pit_struct) * k, "k w3 fcc")
    for vv in (pv0 - WALL - fin, pv1 + fin):
        s.rect(Xb(vv), Zb(LV["beam_top"]), WALL * k, (LV["beam_top"] - (FLOOR_DEEP - fin)) * k, "k w3 fcc")
    s.rect(Xb(pv0), Zb(LV["water"]), POOL_W * k, (LV["water"] - FLOOR_DEEP) * k, "k w1 fw")
    s.rect(Xb(sy0), Zb(FLOOR_DEEP), (sy1 - sy0) * k, PIT["depth"] * k, "k w1 fw")
    s.line((Xb(sy0), Zb(FLOOR_DEEP)), (Xb(sy1), Zb(FLOOR_DEEP)), "k w4")
    for vv in (pv0 - WALK, pv1 - 0.03):
        s.rect(Xb(vv), Zb(LV["coping"]), 0.53 * k, 0.07 * k, "k w2 fs")
    s.pl([(Xb(VMIN), Zb(LV["deck_low"])), (Xb(pv0 - WALK), Zb(LV["deck_edge"])), (Xb(pv0 - WALK), Zb(LV["deck_edge"] - 0.12)), (Xb(VMIN), Zb(LV["deck_low"] - 0.12))], "k w1 fs", True)
    # the intake strainer, cut by B-B, on the end of the suction A0 (towards the NW wall, behind)
    Yb = lambda y: Xb(pv0 + y)
    s.add(f'<circle cx="{Yb(A0_Y):.2f}" cy="{Zb(STUB_Z):.2f}" r="{ir * k:.2f}" style="fill:#c3ccd3;stroke:var(--ink);stroke-width:.3"/>')
    s.circ(Yb(A0_Y), Zb(STUB_Z), 0.0315 * k, "k w1 fs")
    for vv in (pv0 - WALL - fin - 0.30, pv1 + WALL + fin + 0.30):
        s.circ(Xb(vv), Zb(FLOOR_DEEP - fin - SLAB + 0.05), 0.9, "pipe-d w2")
    s.rect(Xb(CASC_V[0]), Zb(CASCADE["top"]), (CASC_V[1] - CASC_V[0]) * k, (CASCADE["top"] - LV["coping"]) * k, "red w2 fs")
    s.rect(Xb(CASC_MID - SLOT["width"] / 2), Zb(SLOT["level"]), SLOT["width"] * k, (SLOT["level"] - LV["water"]) * k, "pipe-s w1 fw")
    s.line((Xb(CASC_MID - SLOT["width"] / 2), Zb(SLOT["level"])), (Xb(CASC_MID + SLOT["width"] / 2), Zb(SLOT["level"])), "k w4")
    s.rect(Xb(RV["v0"]), Zb(RV["top"]), (RV["v1"] - RV["v0"]) * k, (RV["top"] - RV["bottom"]) * k, "k w1 dash")
    s.t(Xb(CASC_MID), Zb(CASCADE["top"] + 0.12), "cascade (au-delà)", "t tiny2 b red-t", "middle")
    s.t(Xb(RV["v"]), Zb(CASCADE["top"] + 0.12), "CT", "t tiny2 b red-t", "middle")
    s.line((Xb(pv1 + 0.5), Zb(LV["tn"])), (Xb(vmax), Zb(LV["tn"])), "k w2")
    for z, txt, vv, sd in [(LV["water"], f"{LV['water']:+.2f}", pv0 + 0.6, "r"), (FLOOR_DEEP, f"{FLOOR_DEEP:+.2f}", pv0 + 0.55, "r"),
                           (pit_floor, f"{pit_floor:+.2f}", sy1 + 0.1, "r"), (LV["deck_low"], f"{LV['deck_low']:+.2f} plage", VMIN + 0.4, "r"),
                           (LV["tn"], f"{LV['tn']:+.2f} TN", pv1 + 0.9, "r")]:
        s.level(Xb(vv), Zb(z), txt, side=sd, section=True)
    zz = Zb(zb_pit - 0.30) + 5
    ch = [pv0, sy0, sy1, pv1]
    for a_, b_ in zip(ch, ch[1:]):
        s.dim((Xb(a_), zz), (Xb(b_), zz), 0, f"{b_ - a_:.2f}")
    s.t(Xb(pv0 + 2.5), Zb(-1.55), "prise d'eau : crépine A0 sous la cage ; la pompe est au sec dans CT", "t tiny2", "middle")
    s.t(Xb((VMIN + vmax) / 2), 138, "COUPE B-B  (dans l'axe du puisard, vue vers le voile NO)  1/50", "t ct", "middle")
    # ---- hatch legend + key plan (right of B-B)
    lg = [("k w2 fcc", "Béton armé B25 + hydrofuge"), ("k w1 fst", "Hérisson 40/80"), ("k w1 fgr", "Gravier drainant 15/25"),
          ("k w1 fea", "Terrain en place"), ("k w1 fw", "Eau")]
    s.t(222, 146, "HACHURES", "t cl", "start")
    for i, (c_, t_) in enumerate(lg):
        s.rect(222, 149 + i * 6, 9, 4.2, c_)
        s.t(234, 152.4 + i * 6, t_, "t cs", "start")
    kp, kk = (300, 192), 4.0
    KP = lambda u, v: (kp[0] - (u - 2.4) * kk, kp[1] + (v - POOL["v0"] + 0.8) * kk)
    s.t(222, 186, "PLAN DE REPÉRAGE  1/250", "t cl", "start")
    s.pl([KP(*p) for p in rect_uv(POOL["u0"], POOL["v0"], POOL["u1"], POOL["v1"])], "red w2 fw", True)
    s.pl([KP(*p) for p in rect_uv(U0 + PIT["x0"], V0 + PIT["y0"], U0 + PIT["x1"], V0 + PIT["y1"])], "k w2 fs", True)
    s.pl([KP(*p) for p in rect_uv(CASC_BACK, CASC_V[0], U0, CASC_V[1])], "red w2 fcc", True)
    x_, y_ = KP(RV["u"], RV["v"])
    s.rect(x_ - 0.8, y_ - 0.8, 1.6, 1.6, "red w1 fs")
    x_, y_ = KP(AL["u"], AL["v"])
    s.rect(x_ - 0.8, y_ - 0.8, 1.6, 1.6, "k w1 fk")
    s.t(x_, y_ + 4.2, "AL", "t tiny")
    for (a_, b_, nm) in (((RV["u0"] - 0.6, V0 + SEC_A_Y), (POOL["u1"] + 0.6, V0 + SEC_A_Y), "A"), ((U0 + SEC_B_X, V0 - 0.6), (U0 + SEC_B_X, POOL["v1"] + 0.6), "B")):
        pa, pb = KP(*a_), KP(*b_)
        s.line(pa, pb, "k w1 axis")
        for pp in (pa, pb):
            s.circ(pp[0], pp[1], 1.8, "k w1 fs")
            s.t(pp[0], pp[1] + 0.9, nm, "t tiny2 b")
    x_, y_ = KP((POOL["u0"] + POOL["u1"]) / 2, POOL["v0"] - 0.9)
    s.t(x_, y_, "villa", "t tiny mute")
    # ---- rebar of the variant + notes
    rb = [(str(b["pos"]), b["desc"], f"HA{b['d']}", str(b["n"]), f"{b['L']:.2f}", f"{b['kg']:.1f}") for b in RC["rebar"]]
    rb.append(("", "Total variante (en plus de la nomenclature PL-05)", "", "", "", f"{RC['steel']:.1f}"))
    s.t(170, 242, "ACIERS DE LA VARIANTE C (FeE500)", "t cl", "start")
    table(s, 170, 244, ("Rep.", "Désignation", "Ø", "Nb", "L (m)", "kg"), rb, (9, 88, 10, 9, 11, 14), rh=4.4, size=2.3)
    pl_, pw_, pd_ = RC["caisson"]
    notes = ["Le bassin de l'indice E est conservé : radier, voiles, chaînage, profil du fond.",
             f"Seul ajout sous le radier : le caisson du puisard {pl_:.2f} × {pw_:.2f} × {pd_:.2f}, coulé avec le radier.",
             "Ouverture du radier bordée de chevêtres HA12 (repère 16) ; cage posée au ras du fond.",
             "Membrane du bassin continue dans le puisard ; l'aspiration A0 traverse le voile NO au droit",
             "du puisard par un fourreau à collerette posé avant coulage. Aucun câble dans le bassin, hors projecteurs.",
             f"Béton du caisson : {RC['c_pit']:.2f} m³ ; surface étanchée du puisard : {RC['pit_surf']:.2f} m².",
             "Prédimensionnement BAEL 91 mod. 99 à faire vérifier et viser par un BET agréé (RPS 2000)."]
    s.t(24, 242, "NOTES", "t cl", "start")
    for i, n in enumerate(notes):
        s.t(24, 248 + i * 4.6, n, "t tiny2", "start")
    return _frame(s, "VC-03", "VC-03 Coupes")


# ==========================================================================
# VC-06  Tracés 1/200, coupe cascade - puisard 1/25, compartiment CT 1/20, positions des vannes, pertes de charge
# ==========================================================================

def vc06():
    s = S("c6")
    # ---- routes 1/200 (rotated like PL-02: villa at the top, NW on the right)
    UMIN, VMIN = 1.2, 12.6
    P, k = rot_view(118, 24, UMIN, VMIN, 200)
    s.k = k
    s.add('<defs><clipPath id="c6p"><rect x="22" y="22" width="96" height="98"/></clipPath></defs><g clip-path="url(#c6p)">')
    s.pl([P(*p) for p in rect_uv(UMIN, VMIN, 21.0, 32.6)], "k w1 fgz", True)
    s.pl([P(*p) for p in rect_uv(HOUSE["u0"], VMIN, HOUSE["u1"], HOUSE["v1"])], "k w2 fhx", True)
    s.pl([P(*p) for p in rect_uv(POOL["u0"] - WALK, POOL["v0"] - WALK, POOL["u1"] + WALK, POOL["v1"] + WALK)], "k w1 fs", True)
    s.pl([P(*p) for p in rect_uv(POOL["u0"], POOL["v0"], POOL["u1"], POOL["v1"])], "red w2 fw", True)
    s.pl([P(*p) for p in rect_uv(U0 + PIT["x0"], V0 + PIT["y0"], U0 + PIT["x1"], V0 + PIT["y1"])], "k w2 fs", True)
    draw_cascade_plan(s, P)
    x_, y_ = P(SOAKAWAY["u"], SOAKAWAY["v"])
    s.circ(x_, y_, SOAKAWAY["r"] * k, "k w1 fst")
    tube(s, [P(*p) for p in ROUTES["A0"]], "t0", 0.9)
    tube(s, [P(*p) for p in ROUTES["T1"]], "t1", 0.9)
    tube(s, [P(*p) for p in ROUTES["T2"]], "t2", 0.9)
    s.pl([P(*p) for p in ROUTES["PWR"]], "elec w2")
    s.pl([P(*p) for p in ROUTES["LIGHT"]], "selv w1")
    s.pl([P(*p) for p in ROUTES["CABLE"]], "elec w2")
    draw_rv_plan(s, P, "red w2 fs")
    draw_al_plan(s, P)
    s.add("</g>")
    for t_, (u, v), a in (("puisard", (POOL["u0"] + 0.75, POOL["v0"] + 3.9), "end"), ("CT", (RV["u0"] - 0.3, RV["v0"] - 0.4), "start"), ("AL", (AL["u"] - 0.5, AL["v"] + 0.4), "start"),
                          ("cascade", (CASC_BACK - 0.3, CASC_MID + 0.3), "start"), ("TGBT villa", (COFFRET["u"], COFFRET["v"] + 1.3), "middle"),
                          ("tube 2", (ROUTES["T2"][2][0] + 0.4, 27.5), "end"),
                          ("puits perdu", (SOAKAWAY["u"] + 1.6, SOAKAWAY["v"] + 0.3), "end")):
        x_, y_ = P(u, v)
        s.t(x_, y_, t_, "t tiny2 b", a)
    s.t(70, 20, "TRACÉS  1/200", "t cl", "middle")
    # ---- section C-C 1/25 through the cascade, the pit and the pump (broken between the cascade and the pit)
    K = 40
    ZB1, ZB2 = -1.12, -2.42                       # the water depth between these two levels is not drawn
    zmap = lambda z: z if z >= ZB1 else (z + (ZB1 - ZB2) - 0.05 if z <= ZB2 else ZB1 - 0.025)
    FX = lambda u: 134 + (U0 + 0.85 - u) * K      # pool on the left, the cascade wall and the garden on the right
    FZ = lambda z: 30 + (0.04 - zmap(z)) * K
    core0, core1 = U0 - FINISH, WALL_OUT          # pool wall raised as the core of the cascade
    pf, ps = PIT["floor"], PIT["floor"] - FINISH - 0.20
    zb_deep = FLOOR_DEEP - FINISH - SLAB
    s.add('<defs><clipPath id="c6c"><rect x="126" y="26" width="88" height="96"/></clipPath></defs><g clip-path="url(#c6c)">')
    s.pl([(FX(U0 + 0.85), FZ(LV["tn"])), (FX(U0 - 1.30), FZ(LV["tn"])), (FX(U0 - 1.30), FZ(-3.80)), (FX(U0 + 0.85), FZ(-3.80))], "k w1 fea", True)
    s.pl([(FX(core1), FZ(LV["tn"])), (FX(core1 - 0.45), FZ(LV["tn"])), (FX(core1 - 0.45), FZ(-3.80)), (FX(core1), FZ(-3.80))], "k w1 fgr", True)
    s.pl([(FX(U0 + 0.85), FZ(zb_deep)), (FX(U0 - 0.23), FZ(zb_deep)), (FX(U0 - 0.23), FZ(ps - 0.28)), (FX(U0 + 0.85), FZ(ps - 0.28))], "k w1 fst", True)
    s.pl([(FX(U0 + 0.85), FZ(FLOOR_DEEP - FINISH)), (FX(U0 + PIT["x1"] + 0.23), FZ(FLOOR_DEEP - FINISH)), (FX(U0 + PIT["x1"] + 0.23), FZ(ps)), (FX(U0 - 0.23), FZ(ps)),
          (FX(U0 - 0.23), FZ(zb_deep)), (FX(U0 + 0.85), FZ(zb_deep))], "k w3 fcc", True)
    s.pl([(FX(core0), FZ(CASCADE["top"] - 0.05)), (FX(core1), FZ(CASCADE["top"] - 0.05)), (FX(core1), FZ(zb_deep)), (FX(core0), FZ(zb_deep))], "k w3 fcc", True)
    s.pl([(FX(core1), FZ(CASCADE["top"] - 0.05)), (FX(CASC_BACK), FZ(CASCADE["top"] - 0.05)), (FX(CASC_BACK), FZ(LV["beam_top"])), (FX(core1), FZ(LV["beam_top"]))], "k w2 fea2", True)
    s.pl([(FX(U0 + 0.03), FZ(CASCADE["top"])), (FX(CASC_BACK - 0.03), FZ(CASCADE["top"])), (FX(CASC_BACK - 0.03), FZ(CASCADE["top"] - 0.05)), (FX(U0 + 0.03), FZ(CASCADE["top"] - 0.05))], "k w2 fs", True)
    s.pl([(FX(U0 + 0.85), FZ(LV["water"])), (FX(U0), FZ(LV["water"])), (FX(U0), FZ(FLOOR_DEEP)), (FX(U0 + 0.85), FZ(FLOOR_DEEP))], "k w1 fw", True)
    s.pl([(FX(U0 + PIT["x0"]), FZ(FLOOR_DEEP)), (FX(U0 + PIT["x1"]), FZ(FLOOR_DEEP)), (FX(U0 + PIT["x1"]), FZ(pf)), (FX(U0 + PIT["x0"]), FZ(pf))], "k w1 fw", True)
    s.pl([(FX(U0), FZ(CASCADE["top"] - 0.05)), (FX(U0), FZ(pf)), (FX(U0 + PIT["x1"]), FZ(pf)), (FX(U0 + PIT["x1"]), FZ(FLOOR_DEEP)), (FX(U0 + 0.85), FZ(FLOOR_DEEP))], "memb")
    s.line((FX(U0 + PIT["x0"]), FZ(FLOOR_DEEP)), (FX(U0 + PIT["x1"] + 0.03), FZ(FLOOR_DEEP)), "k w4")
    for i in range(8):
        s.circ(FX(U0 + 0.03 + i * 0.06), FZ(FLOOR_DEEP) - 0.6, 0.35, "k w1 fs")
    ir = INTAKE["D"] / 2
    s.rect(FX(U0 + INTAKE["x1"]), FZ(STUB_Z + ir), (INTAKE["x1"] - INTAKE["x0"]) * K, 2 * ir * K, "k w1 dash")
    s.add(f'<polyline points="{_pts([(FX(U0 + INTAKE["x0"]), FZ(STUB_Z)), (FX(RV["pu"]), FZ(STUB_Z)), (FX(RV["pu"]), FZ(ZB2 + 0.01))])}" style="fill:none;stroke:{TUBE["t0"][0]};stroke-width:{0.063 * K:.2f};stroke-linejoin:round;opacity:.35"/>')
    s.add(f'<polyline points="{_pts([(FX(RV["pu"]), FZ(ZB1 - 0.01)), (FX(RV["pu"]), FZ(RV["floor"]))])}" style="fill:none;stroke:{TUBE["t0"][0]};stroke-width:{0.063 * K:.2f};opacity:.35"/>')
    bz0, bz1 = SLOT["level"] - 0.08, SLOT["level"] + 0.07
    s.pl([(FX(core0), FZ(bz1)), (FX(core0 - 0.11), FZ(bz1)), (FX(core0 - 0.11), FZ(bz0)), (FX(core0), FZ(bz0))], "k w3 fs", True)
    s.pl([(FX(core0), FZ(bz1)), (FX(U0 + 0.08), FZ(SLOT["level"] + 0.003)), (FX(U0 + 0.08), FZ(SLOT["level"] - 0.003)), (FX(core0), FZ(bz0))], "k w2 fs", True)
    s.add(f'<path d="M{FX(U0 + 0.08):.2f} {FZ(SLOT["level"]):.2f} q {0.10 * K:.2f} {0.03 * K:.2f} {0.13 * K:.2f} {(SLOT["level"] - LV["water"]) * K:.2f}" class="pipe-s w4"/>')
    ru = U0 - 0.30
    tube(s, [(FX(ru), FZ(RV["z_tee"])), (FX(ru), FZ(SLOT["level"] - 0.01)), (FX(core0 - 0.11), FZ(SLOT["level"] - 0.01))], "t1", 0.063 * K)
    s.circ(FX(ru), FZ(RV["z_tee"]), 0.063 * K / 2 + 0.4, "k w2 fs")
    s.add("</g>")
    for yb in (FZ(ZB1 - 0.01) - 0.4, FZ(ZB2 + 0.01) + 0.4):
        s.add(f'<path d="M126 {yb:.2f} l 30 0 l 2 -1.6 l 2 3.2 l 2 -1.6 l 52 0" style="fill:none;stroke:var(--ink);stroke-width:.3"/>')
    for z, t_, u_, sd in [(CASCADE["top"], f"{CASCADE['top']:+.2f} arase", CASC_BACK - 0.05, "r"), (SLOT["level"], f"{SLOT['level']:+.2f} lame", U0 + 0.55, "l"),
                          (LV["water"], f"{LV['water']:+.2f} eau", U0 + 0.55, "l"), (FLOOR_DEEP, f"{FLOOR_DEEP:+.2f} fond", U0 + 0.80, "l"),
                          (pf, f"{pf:+.2f} puisard", U0 - 0.30, "r")]:
        s.level(FX(u_), FZ(z), t_, side=sd, section=True)
    for i, (txt, (u, z), (dx, dy)) in enumerate([("chambre de répartition inox + lame 600 × 6 mm", (core0 - 0.05, bz1 - 0.02), (-5, -5)),
                                                  ("tube 1 Ø63 : du compartiment CT, le long du mur", (ru, RV["z_tee"]), (7, 3)),
                                                  ("cage inox au ras du fond", (U0 + 0.40, FLOOR_DEEP), (0, -5)),
                                                  ("crépine et aspiration A0 vers la pompe (au-delà)", (U0 + INTAKE["x0"], STUB_Z), (-7, 4))]):
        xx, yy = FX(u) + dx, FZ(z) + dy
        s.line((FX(u), FZ(z)), (xx, yy), "k w1")
        s.circ(FX(u), FZ(z), 0.45, "k w1 fk")
        s.circ(xx, yy, 1.9, "k w2 fw")
        s.t(xx, yy + 0.8, str(i + 1), "t tiny2 b", "middle", size=2.2)
        s.circ(136, 126.5 + i * 4.2, 1.6, "k w1 fw")
        s.t(136, 127.3 + i * 4.2, str(i + 1), "t tiny b", "middle", size=1.9)
        s.t(139, 127.4 + i * 4.2, txt, "t tiny2", "start", size=2.2)
    s.t(170, 20, "COUPE C-C : CASCADE ET PUISARD  1/25", "t cl", "middle")
    # ---- technical compartment CT 1/20 : plan (same orientation as the site plans: villa at the top, NW on the right)
    UMIN_C = RV["u0"] - 0.36
    Pc, kc = rot_view(312, 30, UMIN_C, RV["v0"] - 0.22, 20)
    s.k = kc
    umax_c = UMIN_C + (312 - 216) / kc
    vmax_c = RV["v0"] - 0.22 + 1.92
    s.add(f'<defs><clipPath id="c6t"><rect x="216" y="30" width="96" height="{1.92 * kc:.2f}"/></clipPath></defs><g clip-path="url(#c6t)">')
    s.pl([Pc(*p) for p in rect_uv(UMIN_C, RV["v0"] - 0.22, umax_c, vmax_c)], "k w1 fgz", True)
    s.pl([Pc(*p) for p in rect_uv(WALL_OUT - 0.02, RV["v0"] - 0.22, U0 + 0.03, vmax_c)], "k w1 fs", True)
    s.pl([Pc(*p) for p in rect_uv(U0, RV["v0"] - 0.22, umax_c, vmax_c)], "k w1 fw", True)
    s.pl([Pc(*p) for p in rect_uv(WALL_OUT, RV["v0"] - 0.22, U0 - FINISH, vmax_c)], "k w3 fcc", True)
    s.pl([Pc(*p) for p in rect_uv(CASC_BACK, CASC_V[0], U0, vmax_c)], "red w3 fcc", True)
    draw_rv_plan(s, Pc, "k w3 fcc")
    dw = RV["door"][2]
    s.pl([Pc(*p) for p in rect_uv(RV["u0"] - 0.01, RV["v"] - dw / 2, RV["iu0"] + 0.01, RV["v"] + dw / 2)], "k w1 fs", True)
    s.line(Pc(RV["u0"] - 0.03, RV["v"] - dw / 2), Pc(RV["u0"] - 0.03, RV["v"] + dw / 2), "k w4")
    # pump seen from above: fan, motor, volute, pot with its lid, nozzle
    pu, pv0 = RV["pu"], RV["pv0"]
    for (a_, b_, hw_, cls) in ((0.0, 0.06, 0.085, "k w1 fk"), (0.06, 0.30, 0.095, "k w1 fs"), (0.30, 0.34, 0.10, "k w1 fk"), (0.34, 0.44, 0.12, "k w1 fs")):
        s.pl([Pc(*p) for p in rect_uv(pu - hw_, pv0 + a_, pu + hw_, pv0 + b_)], cls, True)
    for f in (-0.06, -0.03, 0.0, 0.03, 0.06):
        s.line(Pc(pu + f, pv0 + 0.08), Pc(pu + f, pv0 + 0.28), "k w1")
    xc, yc = Pc(pu, pv0 + 0.52)
    s.add(f'<circle cx="{xc:.2f}" cy="{yc:.2f}" r="{0.088 * kc:.2f}" style="fill:#7cc3dc;fill-opacity:.4;stroke:{WATER_C};stroke-width:.35"/>')
    s.circ(xc, yc, 0.06 * kc, "k w1")
    tube(s, [Pc(pu, pv0 + 0.60), Pc(pu, RV["riser_v"])], "t0", 0.063 * kc)
    valve(s, *Pc(pu, (RV["pv_in"] + RV["riser_v"]) / 2), horiz=False, r=1.9)
    xr_, yr_ = Pc(pu, RV["riser_v"])
    s.circ(xr_, yr_, 0.04 * kc, "k w2 fs")
    s.circ(xr_, yr_, 0.6, "k w1 fk")
    # discharge, tee, V1 (to the cascade), V2 (down to tube 2)
    tube(s, [Pc(pu, RV["pv_out"]), Pc(RV["tee_u"], RV["pv_out"])], "t0", 0.063 * kc)
    tube(s, [Pc(RV["tee_u"], RV["pv_out"]), Pc(RV["tee_u"], RV["v1"]), Pc(U0 - 0.30, RV["v1"]), Pc(U0 - 0.30, vmax_c)], "t1", 0.063 * kc)
    tube(s, [Pc(RV["tee_u"], RV["pv_out"]), Pc(RV["tee_u"], RV["iv0"] + 0.12)], "t2", 0.05 * kc)
    xt_, yt_ = Pc(RV["tee_u"], RV["iv0"] + 0.12)
    s.circ(xt_, yt_, 0.035 * kc, "k w2 fs")
    s.add(f'<polyline points="{_pts([(xt_, yt_), Pc(UMIN_C, RV["iv0"] + 0.12)])}" style="fill:none;stroke:{TUBE["t2"][0]};stroke-width:{0.05 * kc:.2f};stroke-dasharray:2.4 .9;opacity:.6"/>')
    xt, yt = Pc(RV["tee_u"], RV["pv_out"])
    s.rect(xt - 2.0, yt - 2.0, 4.0, 4.0, "k w2 fs")
    valve(s, *Pc(RV["tee_u"], RV["pv_out"] + 0.30), horiz=False, r=1.9)
    valve(s, *Pc(RV["tee_u"], RV["pv_out"] - 0.20), horiz=False, r=1.7)
    # floor drain, float switch, door contact, cable from AL
    xd, yd_ = Pc(DRAIN["u"], DRAIN["v"])
    s.circ(xd, yd_, 2.0, "k w2 fs")
    for j in (-1, 0, 1):
        s.line((xd - 1.6, yd_ + j * 0.8), (xd + 1.6, yd_ + j * 0.8), "k w1")
    xf, yf = Pc(RV["iu0"] + 0.32, RV["riser_v"] - 0.20)
    s.add(f'<rect x="{xf - 1.6:.2f}" y="{yf - 1.3:.2f}" width="3.2" height="2.6" rx="1" style="fill:#f2c230;stroke:var(--ink);stroke-width:.3"/>')
    xc_, yc_ = Pc(RV["iu0"] + 0.02, RV["v"] + dw / 2 + 0.03)
    s.add(f'<rect x="{xc_ - 1.2:.2f}" y="{yc_ - 1.6:.2f}" width="2.4" height="3.2" style="fill:#f2c230;stroke:var(--ink);stroke-width:.3"/>')
    s.pl([Pc(UMIN_C, RV["v0"] + 0.18), Pc(pu, RV["v0"] + 0.18), Pc(pu, pv0 + 0.18)], "elec w3")
    # A0 under the pool wall to the pit (dashed, buried)
    s.add(f'<polyline points="{_pts([Pc(pu, RV["riser_v"]), Pc(umax_c, RV["riser_v"])])}" style="fill:none;stroke:{TUBE["t0"][0]};stroke-width:{0.063 * kc:.2f};stroke-dasharray:2.4 .9;opacity:.45"/>')
    s.add("</g>")
    sec_mark(s, Pc(pu, RV["v0"] - 0.16), Pc(pu, RV["v1"] + 0.10), "E")
    lab_ = [("pompe A", Pc(pu - 0.13, pv0 + 0.20), "start"), ("VA", Pc(pu - 0.06, (RV["pv_in"] + RV["riser_v"]) / 2), "start"),
            ("A0 ↑ puisard", Pc(pu - 0.06, RV["riser_v"] + 0.05), "start"), ("té", Pc(RV["tee_u"] + 0.06, RV["pv_out"] - 0.03), "end"),
            ("V1", Pc(RV["tee_u"] + 0.05, RV["pv_out"] + 0.32), "end"), ("V2", Pc(RV["tee_u"] + 0.05, RV["pv_out"] - 0.18), "end"),
            ("tube 2 →", Pc(RV["u0"] - 0.04, RV["iv0"] + 0.24), "start"), ("siphon", Pc(DRAIN["u"], DRAIN["v"] + 0.10), "middle"),
            ("flotteur", Pc(RV["iu0"] + 0.40, RV["riser_v"] - 0.10), "end"), ("← contact", Pc(RV["u0"] - 0.04, RV["v"] + dw / 2 + 0.05), "start"),
            ("porte", Pc(RV["u0"] - 0.04, RV["v"] - 0.03), "start"), ("à clé", Pc(RV["u0"] - 0.04, RV["v"] + 0.06), "start"),
            ("230 V ← AL", Pc(RV["u0"] - 0.04, RV["v0"] + 0.10), "start"),
            ("tube 1 → cascade", Pc(U0 - 0.41, RV["v1"] + 0.20), "start"), ("cascade", Pc(U0 - 0.15, vmax_c - 0.05), "middle"),
            ("bassin", Pc(U0 + 0.20, RV["v"]), "middle")]
    for t_, (xx, yy), a_ in lab_:
        s.t(xx, yy + 0.8, t_, "t tiny2 b", a_, size=2.1)
    s.dim(Pc(RV["u0"], RV["v0"] - 0.06), Pc(RV["u1"], RV["v0"] - 0.06), 0, f"{RV['u1'] - RV['u0']:.2f}", size=2.3)
    s.dim(Pc(RV["u0"] - 0.32, RV["v0"]), Pc(RV["u0"] - 0.32, RV["v1"]), 0, f"{RV['v1'] - RV['v0']:.2f}", size=2.3)
    s.t(264, 20, "COMPARTIMENT TECHNIQUE CT  1/20", "t cl", "middle")
    s.t(264, 30 + 1.92 * kc + 4.5, f"porte à clé côté verger ; pompe au-dessus de l'eau (VC-05)", "t tiny2", "middle", size=2.2)
    # ---- valve positions
    y0 = 150
    pos = [("Cascade (usage normal)", "ouverte", "fermée", "marche (horloge)", "tube 1 → cascade → bassin", f"{C.Q_C:.0f} m³/h", f"{RC['tdh_1'][1]:.2f} mCE"),
           ("Jardin / vidange", "fermée", "ouverte, réglée", "marche", "tube 2 → verger, puits perdu", f"{C.Q_GARDEN:.0f} m³/h", f"{RC['tdh_2'][1]:.2f} → {RC['tdh_2_end'][1]:.2f} mCE"),
           ("Arrêt, entretien", "fermée", "fermée", "arrêt (porte ouverte)", "-", "0", "-")]
    s.t(24, y0 - 4, "POSITIONS DES VANNES V1 ET V2", "t cl", "start")
    table(s, 24, y0, ("Usage", "V1 (tube 1)", "V2 (tube 2)", "Pompe", "L'eau va vers", "Débit", "HMT"), pos, (40, 22, 26, 28, 54, 18, 34), rh=4.6, size=2.3, align="llllllr")
    rows = [(n, f"{v:.2f}") for n, v in RC["tdh_1"][0]] + [("HMT tube 1 (cascade)", f"{RC['tdh_1'][1]:.2f}")]
    s.t(24, 172, f"PERTES DE CHARGE - TUBE 1 À {C.Q_C:.0f} m³/h (mCE)", "t cl", "start")
    table(s, 24, 174, ("Poste", "mCE"), rows, (118, 16), rh=4.2, size=2.2, align="lr")
    r1 = RC["tdh_2"][0][:-1]
    rows1 = [(n, f"{v:.2f}") for n, v in r1] + [(RC["tdh_2"][0][-1][0], f"{RC['tdh_2'][0][-1][1]:+.2f}"), ("HMT tube 2, bassin plein", f"{RC['tdh_2'][1]:.2f}"),
                                                (RC["tdh_2_end"][0][-1][0].replace("Hauteur statique en fin de vidange : ", "Fin de vidange : "), f"{RC['tdh_2_end'][0][-1][1]:+.2f}"),
                                                ("HMT tube 2, fin de vidange", f"{RC['tdh_2_end'][1]:.2f}")]
    s.t(170, 172, f"PERTES DE CHARGE - TUBE 2 À {C.Q_GARDEN:.0f} m³/h (mCE)", "t cl", "start")
    table(s, 170, 174, ("Poste", "mCE"), rows1, (126, 16), rh=4.2, size=2.2, align="lr")
    notes = ["Sans filtre : la pompe brasse l'eau et la renvoie par la cascade, elle ne la nettoie pas. Les débris restent dans le bassin",
             "et l'eau se trouble plus vite : chlore et pH à surveiller, épuisette chaque jour, brosse sur la cage. Options possibles plus tard",
             "sans toucher au bassin : filtre à cartouche sur le tube 1 près du compartiment CT, ou robot sans fil à filtre intégré (VC-08).",
             f"V2 reste fermée hors vidange : la sortie du puits perdu ({OUTLET['z']:+.2f}) est plus basse que l'eau ({LV['water']:+.2f}), le tube 2 se viderait",
             "seul par gravité. Vidange au verger seulement si chlore libre < 0.1 mg/L et pH 6.5 à 8.5 ; pas d'électrolyseur au sel.",
             f"Vidange complète par le tube 2 : {RC['drain_h']:.1f} h à {C.Q_GARDEN:.0f} m³/h, la crépine étant au point le plus bas ; de mai à octobre seulement (PL-05).",
             "La cascade aère l'eau : le pH monte et l'évaporation augmente. Lame inox reliée à la liaison équipotentielle (VC-07)."]
    s.t(24, 228, "NOTES", "t cl", "start")
    for i, n in enumerate(notes):
        s.t(24, 234 + i * 4.5, n, "t tiny2", "start", size=2.35)
    return _frame(s, "VC-06", "VC-06 Tubes, cascade, compartiment")


# ==========================================================================
# VC-07  Sécurité électrique : volumes 1/100, boîtier AL, unifilaire, mesures
# ==========================================================================

def vc07():
    s = S("c7")
    P, k = rot_view(232, 22, -0.5, 12.4, 100)
    s.k = k
    s.add('<defs><clipPath id="c7p"><rect x="22" y="22" width="210" height="146"/></clipPath></defs><g clip-path="url(#c7p)">')
    s.pl([P(*p) for p in rect_uv(-0.5, 12.4, 20.5, 27.0)], "k w1 fgz", True)
    s.pl([P(*p) for p in rect_uv(HOUSE["u0"], 12.4, HOUSE["u1"], HOUSE["v1"])], "k w3 fhx", True)
    s.pl([P(*p) for p in rect_uv(STAIR["u0"], 12.4, STAIR["u1"], STAIR["v1"])], "k w1 fs", True)
    s.pl([P(*p) for p in rect_uv(HOUSE["u0"], DECK[0], HOUSE["u1"], DECK[1])], "k w1 ftl", True)
    s.pl(_offset_poly(P, POOL["u0"], POOL["v0"], POOL["u1"], POOL["v1"], 3.5), "z2", True)
    s.pl(_offset_poly(P, POOL["u0"], POOL["v0"], POOL["u1"], POOL["v1"], 2.0), "z1", True)
    s.pl([P(*p) for p in rect_uv(POOL["u0"] - WALK, POOL["v0"] - WALK, POOL["u1"] + WALK, POOL["v1"] + WALK)], "k w1 fs", True)
    s.pl([P(*p) for p in rect_uv(POOL["u0"], POOL["v0"], POOL["u1"], POOL["v1"])], "red w3 fw", True)
    s.pl([P(*p) for p in rect_uv(U0 + PIT["x0"], V0 + PIT["y0"], U0 + PIT["x1"], V0 + PIT["y1"])], "k w2 fs", True)
    draw_cascade_plan(s, P)
    draw_rv_plan(s, P, "red w2 fs", pump=True)
    s.pl([P(*p) for p in ROUTES["CABLE"]], "elec w4")
    s.pl([P(*p) for p in ROUTES["PWR"]] + [P(RV["pu"], RV["v0"] + 0.18)], "elec w4")
    s.pl([P(*p) for p in ROUTES["LIGHT"]], "selv w3")
    for (x, y) in FITTINGS["lights"]:
        s.line(P(U0 + x, V0 - 0.40), P(U0 + x, POOL["v0"]), "selv w3")
        c_ = P(U0 + x, POOL["v0"])
        s.circ(c_[0], c_[1], 1.2, "k w1 flt")
    lel = (AL["u"] - 0.70, AL["v"] + 0.70)
    sw_, ne_ = POOL["v0"] - 0.25, POOL["v1"] + 0.25
    s.pl([P(*lel), P(WALL_OUT - 0.30, lel[1]), P(WALL_OUT - 0.30, sw_), P(U0 + FITTINGS["ladder"][0][0], sw_), P(U0 + FITTINGS["ladder"][0][0], POOL["v0"])], "pe")
    s.pl([P(WALL_OUT - 0.30, CASC_MID + 0.30), P(U0 - 0.05, CASC_MID + 0.30)], "pe")
    s.pl([P(WALL_OUT - 0.30, V0 + 2.5), P(U0 + PIT["x1"], V0 + 2.5)], "pe")
    x_, y_ = P(*lel)
    s.circ(x_, y_, 1.4, "k w2 fs")
    s.line((x_ - 1.0, y_), (x_ + 1.0, y_), "k w1")
    s.line((x_, y_ - 1.0), (x_, y_ + 1.0), "k w1")
    s.add("</g>")
    x_, y_ = P(AL["u"], AL["v"])
    s.rect(x_ - 2.4, y_ - 1.6, 4.8, 3.2, "red w3 fs")
    s.t(x_, y_ + 1.0, "AL", "t tiny2 b red-t")

    def lab(u, v, t_, c="t tiny2", a="middle"):
        x_, y_ = P(u, v)
        s.t(x_, y_, t_, c, a)
    lab(11.55, 20.75, "VOLUME 0 - bassin : projecteurs 12 V (TBTS) seulement, aucune pompe dans l'eau", "t tiny2 b red-t")
    lab(11.55, POOL["v1"] + 1.15, "VOLUME 1 (2.00 m)", "t tiny2 b")
    lab(11.55, POOL["v1"] + 2.85, "VOLUME 2 (de 2.00 à 3.50 m)", "t tiny2 b")
    lab(AL["u"] - 0.40, AL["v"] - 0.25, "boîtier AL - hors volumes", "t tiny2 b red-t", "start")
    lab(AL["u"] - 0.40, AL["v"] + 0.15, f"poteau à {U0 - AL['u']:.2f} m du bassin", "t tiny2 red-t", "start")
    lab(COFFRET["u"] + 0.15, COFFRET["v"] + 1.2, "TGBT villa : départ 16 A", "t tiny2 b", "start")
    lab(3.45, 16.0, "3G2.5 230 V", "t tiny2", "start")
    lab(4.15, RV["v0"] - 0.30, "230 V pompe 3G2.5 + commande 12 V", "t tiny2", "middle")
    for i, (t_, c_, sz) in enumerate((("CT : pompe A 230 V", "t tiny2 b red-t", 2.0), ("volume 1, porte à clé", "t tiny2 red-t", 1.85),
                                      ("ouverte = pompe coupée", "t tiny2 red-t", 1.85))):
        xx, yy = P(RV["u0"] - 0.08, RV["v1"] + 0.26 + i * 0.32)
        s.t(xx, yy, t_, c_, "start", size=sz)
    lab(9.6, V0 - 0.70, "12 V projecteurs", "t tiny2", "middle")
    lab(lel[0] - 0.25, lel[1] + 0.45, "LEL + piquet", "t tiny2 b", "start")
    lab(U0 + 0.25, V0 + 3.9, "puisard", "t tiny2 b", "start")
    s.dim(P(AL["u"], AL["v"] + 1.6), P(U0, AL["v"] + 1.6), 0, f"{U0 - AL['u']:.2f}", size=2.5)
    s.dim(P(9.0, POOL["v1"]), P(9.0, POOL["v1"] + 2.0), 0, "2.00", size=2.5)
    s.dim(P(9.0, POOL["v1"] + 2.0), P(9.0, POOL["v1"] + 3.5), 0, "1.50", size=2.5)
    s.t(127, 18.5, "VOLUMES DE SÉCURITÉ ET CHEMINEMENTS  1/100", "t ct")
    band_north(s, 180 - U_ANG)
    items = [("box:z1", "Volume 1 : 2.00 m autour du bassin"), ("box:z2", "Volume 2 : de 2.00 à 3.50 m"), ("elec", "230 V : TGBT → boîtier AL"),
             ("selv", "TBTS 12 V : projecteurs"), ("pe", "Liaison équipotentielle (LEL)"), ("box:red w3 fs", "Boîtier AL ; compartiment CT")]
    legend_c(s, 238, 26, items, w=74, title="LÉGENDE")
    # ---- single-line diagram of the AL box
    y0 = 188
    s.t(22, 177, "SCHÉMA UNIFILAIRE DE PRINCIPE (boîtier AL)", "t cl", "start")
    s.rect(22, y0 - 4, 22, 8, "k w2 fs")
    s.t(33, y0 + 1, "TGBT villa", "t tiny2 b")
    s.t(33, y0 + 7.4, "départ 16 A", "t tiny")
    s.line((44, y0), (58, y0), "elec w3")
    s.t(51, y0 - 2, "3G2.5", "t tiny")
    s.rect(56, y0 - 7, 150, 56, "red w2 dash")
    s.t(204, y0 + 47, "BOÎTIER AL - IP65, fermé à clé, hors volumes", "t tiny2 b red-t", "end")
    s.circ(62, y0, 1.6, "k w2 fs")
    s.t(62, y0 - 3, "I0", "t tiny2 b")
    s.t(62, y0 + 5.6, "cadenassable", "t tiny")
    s.line((63.6, y0), (68, y0), "k w2")
    s.rect(68, y0 - 3.5, 17, 7, "k w2 fs")
    s.t(76.5, y0 + 1, "DDR 30 mA", "t tiny2 b")
    s.t(76.5, y0 + 6.4, "type A", "t tiny")
    s.line((85, y0), (200, y0), "k w4")
    s.line((89, y0), (89, y0 + 6), "k w2")
    s.rect(86.5, y0 + 6, 5, 4, "k w2 fs")
    s.t(93, y0 + 9.5, "parafoudre", "t tiny", "start")
    feeders = [(106, "Q1 2P 10 A", "KM1", "M", f"Pompe A {C.U_PUMP:.0f} V", f"{PUMP['cv']:g} CV, classe I, dans CT"),
               (136, "Q2 2P 2 A", "T2", "L", "P1-P3 12 V 30 W", "transfo 300 VA"),
               (162, "Q3 2P 10 A", "T3", "L", "Éclairage jardin", "TBTS si < 3.50 m"),
               (186, "Q4 2P 16 A", None, "PC", "Prise 16 A IP55", "poteau AL")]
    for x, q, dev, load, l1, l2 in feeders:
        s.line((x, y0), (x, y0 + 8), "k w2")
        _brk(s, x, y0 + 12, q)
        yy = y0 + 16
        if dev == "KM1":
            s.line((x, yy), (x, yy + 2), "k w2")
            s.line((x, yy + 2), (x + 1.8, yy + 5.6), "k w2")
            s.line((x, yy + 6), (x, yy + 8), "k w2")
            s.rect(x - 2.2, yy + 8, 4.4, 3.0, "k w2 fs")
            s.t(x + 3, yy + 4.6, "KM1", "t tiny2 b", "start")
            s.t(x + 3, yy + 10.6, "F1", "t tiny2 b", "start")
            s.line((x, yy + 11), (x, yy + 14), "k w2")
        elif dev:
            s.line((x, yy), (x, yy + 3), "k w2")
            s.circ(x, yy + 5, 2.0, "k w2")
            s.circ(x, yy + 8, 2.0, "k w2")
            s.t(x + 3, yy + 7.6, dev, "t tiny2 b", "start")
            s.line((x, yy + 10), (x, yy + 14), "selv w3" if dev != "T3" else "k w2")
        else:
            s.line((x, yy), (x, yy + 14), "k w2")
        s.circ(x, yy + 17, 3.0, "k w2 fs")
        s.t(x, yy + 18.1, load, "t tiny2 b")
        s.t(x, yy + 24.5, l1, "t tiny2", "middle")
        s.t(x, yy + 28, l2, "t tiny", "middle")
    s.rect(95, y0 + 18.5, 7, 4, "k w2 fs")
    s.t(98.5, y0 + 21.6, "H", "t tiny2 b")
    s.line((102, y0 + 20.5), (106, y0 + 20.5), "k w1")
    s.t(98.5, y0 + 26, "horloge", "t tiny", "middle")
    s.t(60, y0 + 47, f"Bobine de KM1 en TBTS {C.U_CMD:.0f} V : horloge H, marche / arrêt, contact de porte CP et flotteur FL de CT en série", "t tiny", "start", size=2.1)
    s.rect(22, y0 + 58, 30, 9, "k w2 fs")
    s.t(37, y0 + 63.5, "LEL + piquet", "t tiny2 b")
    s.line((52, y0 + 62.5), (204, y0 + 62.5), "pe")
    s.t(128, y0 + 66.5, "ferraillages du bassin et du puisard - cadre et cage inox - lame de la cascade - échelle - PE de la pompe et du boîtier AL", "t tiny", "middle")
    mz = [("Alimentation", "départ dédié 16 A au TGBT de la villa, câble 3G2,5 sous TPC jusqu'au boîtier AL."),
          ("Boîtier AL", f"IP65, fermé à clé, sur poteau à {U0 - AL['u']:.2f} m du bassin : hors des volumes 0, 1 et 2."),
          ("Protection", "DDR 30 mA type A en tête, un disjoncteur par départ, parafoudre."),
          ("Pompe A", f"{C.U_PUMP:.0f} V classe I, au sec dans CT (volume 1), jamais dans l'eau ; PE relié, câble 3G2,5 depuis AL."),
          ("Compartiment CT", "ouvrable seulement avec une clé ; la porte ouverte coupe tous les conducteurs actifs (contact CP → KM1)."),
          ("Inondation", "flotteur FL au sol de CT : de l'eau au sol coupe la pompe ; siphon de sol avec clapet vers le tube 2."),
          ("Projecteurs", "12 V par transformateur de sécurité dans AL ; bornes de jardin à < 3.50 m en 12 V."),
          ("Liaisons", "LEL : ferraillages, cadre et cage inox, lame de la cascade, échelle, PE de la pompe, piquet de terre."),
          ("Pompe 220 V", "votre pompe de forage 1 HP 220 V ne va jamais dans le bassin : elle reste au puits du terrain.")]
    s.t(214, 177, "MESURES RETENUES", "t cl", "start")
    for i, (a_, b_) in enumerate(mz):
        yy = 183 + i * 8.6
        s.t(214, yy, a_, "t tiny2 b", "start")
        words, line, lines = b_.split(" "), "", []
        for w_ in words:
            if len(line) + len(w_) > 54:
                lines.append(line)
                line = w_
            else:
                line = (line + " " + w_).strip()
        lines.append(line)
        for j, l_ in enumerate(lines[:2]):
            s.t(236, yy + j * 3.5, l_, "t tiny", "start", size=2.3)
    s.rect(214, 262, 98, 22, "red w3 fs")
    s.t(216.5, 267.5, "CONFORMITÉ : NON VÉRIFIÉE", "t tiny2 b red-t", "start")
    for i, l_ in enumerate(["Concept établi sur les principes de la NF C 15-100 section 702 /",
                            "CEI 60364-7-702. À faire valider puis réceptionner par un électricien",
                            "qualifié, avec les fiches des matériels réellement achetés."]):
        s.t(216.5, 272.5 + i * 3.8, l_, "t tiny", "start", size=2.35)
    return _frame(s, "VC-07", "VC-07 Sécurité électrique")


# ==========================================================================
# VC-08  Nomenclature des équipements, coûts, exploitation, options
# ==========================================================================

def vc08():
    s = S("c8")
    lots, opts = C.dqe_c()
    it = {i[0]: i for _, _, _, items in lots for i in items}
    amt = lambda *codes: sum(it[c][4] * it[c][5] for c in codes)
    p = RC["pipes"]
    rows = [
        ("P", "Pompe A : pompe de piscine 230 V", "1", f"auto-amorçante {PUMP['cv']:g} CV, préfiltre, ≥ {C.Q_C:.0f} m³/h à {PUMP['head']} mCE, ≥ {C.Q_GARDEN:.0f} m³/h à {PUMP['head_2']} mCE", "Compartiment CT", "Cascade, vidange", amt("4.02"), "Vider le panier chaque semaine"),
        ("AC", "Accessoires de la pompe", "1", "crépine d'aspiration, vanne VA à unions, manchons souples, plots, socle", "Puisard et CT", "Aspiration, anti-vibration", amt("4.03"), "Rincer la crépine 1 fois par an"),
        ("CG", "Cage inox 316L", "1", f"{CAGE['L'] * 1000:.0f} × {CAGE['W'] * 1000:.0f}, trous Ø8 au pas de 12, 2 panneaux, vis inviolables", "Grand fond, au ras du fond", "Protection, passage de l'eau", amt("4.01"), "Brosser la cage chaque semaine"),
        ("CT", "Compartiment technique", "1", f"{RV['u1'] - RV['u0']:.2f} × {RV['v1'] - RV['v0']:.2f}, porte basse à clé ventilée, socle, té Ø63, V1, V2", "Bout du mur de cascade, côté villa", "Abri de la pompe, tube 1 / 2", amt("4.07"), "Manœuvrer V1 et V2 chaque mois"),
        ("SI", "Siphon de sol + clapet", "1", "raccordé au tube 2 sous le fond de CT", "Fond de CT", "Évacuer une fuite", amt("4.12"), "-"),
        ("CAS", "Mur de cascade + lame", "1", "1.80 × 0.40, lame 600 × 6 mm, chambre inox 316L", "Grand fond, voile NO", "Retour par le tube 1", amt("4.08"), "Détartrer la fente 2 fois par an"),
        ("A0, T1", "Canalisations PVC PN16 Ø63", f"{p['d63']:.0f} ml", "collées, essai 24 h", "Puisard → CT → cascade", "Aspiration, refoulement", amt("4.05"), "-"),
        ("T2", "Tube 2 PEHD Ø50", f"{p['pehd']:.0f} ml", "PN10, sortie à grille dans le puits perdu", "Jardin NO", "Vidange vers le verger", amt("4.06"), "-"),
        ("FC", "Fourreaux à collerette", "3", "bague hydrogonflante", "Voile NO, cascade, fond de CT", "Étanchéité", amt("4.04"), "-"),
        ("AL", "Boîtier AL sur poteau", "1", "IP65 à clé : I0, DDR 30 mA A, disjoncteurs, horloge, parafoudre", f"Jardin NO, à {U0 - AL['u']:.2f} m", "Protection, commande", amt("5.02"), "Test du DDR chaque mois"),
        ("KM1", "Commande de la pompe", "1", f"contacteur + relais thermique, transfo {C.U_CMD:.0f} V, contact de porte, flotteur", "AL et CT", "Coupure porte ouverte", amt("5.03"), "Essayer la porte chaque mois"),
        ("T2 12 V", "Transformateur de sécurité 12 V", "1", "230 / 12 V, 300 VA", "Boîtier AL", "Projecteurs", amt("5.05"), "-"),
        ("P1-P3", "Projecteurs LED", "3", "12 V 30 W + niche + presse-étoupe", "Voile SO", "Éclairage du bassin", amt("5.04"), "Joint neuf à chaque ouverture"),
        ("C1", "Câble 230 V", f"{C.L['cable']:.0f} ml", "U1000 R2V 3G2.5 sous TPC Ø63", "Tranchée", "Alimentation de AL", amt("5.01"), "-"),
        ("FO", "Fourreaux et câbles", f"{C.L['pwr'] + C.L['light']:.0f} ml", "TPC Ø40 : pompe 3G2.5 et commande 12 V (AL → CT), câbles 12 V", "Tranchées", "Pompe, projecteurs", amt("5.06"), "-"),
        ("LEL", "Liaison équipotentielle", "1", "ferraillages, cadre et cage, lame, échelle, PE de la pompe, piquet", "Bassin et puisard", "Sécurité électrique", amt("5.07"), "Contrôle de continuité 1 fois par an"),
        ("ECH", "Échelle inox 316L", "1", "4 marches", "Grand fond", "Sortie du bassin", amt("4.10"), "Serrage des fixations"),
        ("KIT", "Kit d'entretien", "1", "épuisette, brosse, trousse d'analyse, diffuseur flottant", "Remise", "Entretien", amt("4.11"), "-"),
    ]
    tot = sum(r[6] for r in rows)
    trs = [(a, b_, c, d, e, f, money(g), h) for a, b_, c, d, e, f, g, h in rows]
    trs.append(("", "TOTAL ÉQUIPEMENTS (DH HT)", "", "prix unitaires du devis, lots 4 et 5", "", "", money(tot), ""))
    s.t(18, 18, "NOMENCLATURE DES ÉQUIPEMENTS - VARIANTE C (coûts estimés, DH HT, mêmes prix unitaires que le devis)", "t cl", "start")
    table(s, 18, 20, ("Rep.", "Composant", "Qté", "Spécification", "Emplacement", "Fonction", "Coût est.", "Entretien"), trs,
          (15, 40, 11, 80, 32, 33, 18, 66), rh=4.55, size=2.25, align="llrlllrl")
    orig, _ = M.dqe()
    io = {i[0]: i for _, _, _, items in orig for i in items}
    rem = [("2.06", "Local technique 2.40 × 2.00"), ("4.01", "Skimmers SK1-SK2"), ("4.02", "Bondes de fond BF1-BF2"), ("4.03", "Buses R1-R4"),
           ("4.04", "Prise balai PB"), ("4.06", "Nourrices du local technique"), ("4.08", "Filtre à sable Ø600 + vanne 6 voies")]
    rr = [(c_, t_, money(io[c_][4] * io[c_][5])) for c_, t_ in rem]
    rr.append(("", "Total supprimé (DH HT)", money(sum(io[c_][4] * io[c_][5] for c_, _ in rem))))
    y2 = 20 + 4.55 * (len(trs) + 1) + 9
    s.t(18, y2 - 2, "SUPPRIMÉS PAR RAPPORT À L'INDICE E", "t cl", "start")
    table(s, 18, y2, ("Art.", "Ouvrage", "Montant"), rr, (12, 70, 24), rh=4.4, size=2.3, align="llr")
    bd = C.budget()
    rows2 = [(c_, f_, money(v)) for c_, f_, v in bd["rows"]]
    rows2 += [("", "TOTAL HT", money(bd["total"])), ("", "TVA 20 %", money(bd["tva"])), ("", "TOTAL TTC", money(bd["ttc"])),
              ("", f"Objectif du propriétaire : {money(bd['target'])} HT - écart", f"{bd['gap']:+,.0f}".replace(",", " "))]
    s.t(132, y2 - 2, "BUDGET PAR LOT - PRIX LOCAUX (MAD HT)", "t cl", "start")
    table(s, 132, y2, ("Lot", "Ouvrage", "MAD HT"), rows2, (12, 116, 24), rh=4.4, size=2.3, align="llr")
    s.t(132, y2 + 4.4 * 13 + 5, f"Bassin 10 × 5 m gardé : le gros œuvre (lots 1 à 3) fait {money(sum(v for c_, _, v in bd['rows'] if c_ in '123'))} MAD HT à lui seul.", "t tiny2", "start", size=2.3)
    s.t(132, y2 + 4.4 * 13 + 9.4, "Prix unitaires d'entrepreneur local (région de Tanger) : à confirmer par devis ; quantités inchangées (BET).", "t tiny2", "start", size=2.3)
    y3 = y2 + 4.4 * 15 + 12
    orow = [(c_, d_, money(q * pu)) for c_, d_, en, u, q, pu in opts[3]]
    s.t(18, y3 - 2, "OPTIONS (non comprises dans le total) - à ajouter plus tard sans toucher au bassin", "t cl red-t", "start")
    table(s, 18, y3, ("Art.", "Option", "MAD HT"), orow, (16, 232, 22), rh=4.6, size=2.3, align="llr")
    y4 = y3 + 4.6 * (len(orow) + 1) + 10
    care = [("Chaque jour", "épuisette sur la surface (pas de skimmer) ; cascade en marche à l'horloge, quelques heures par jour."),
            ("Chaque semaine", "vider le panier du préfiltre (porte ouverte = pompe coupée) ; brosser la cage et les parois ; chlore libre 1 à 3 mg/L, pH 7.2 à 7.6."),
            ("Chaque mois", "manœuvrer V1 et V2 ; tester le DDR du boîtier AL et le contact de porte ; détartrer la lame de la cascade si besoin."),
            ("Eau trouble", "chlore choc, puis vidange par le tube 2 et remplissage si l'eau ne s'éclaircit pas (sans filtre, pas de floculant)."),
            ("Avant une vidange", "arrêter le chlore 5 à 7 jours : chlore libre < 0.1 mg/L et pH 6.5 à 8.5 avant d'ouvrir V2 vers le verger."),
            ("Chaque année", "fermer VA, déposer la cage, rincer la crépine d'aspiration ; graisser le joint du couvercle du préfiltre.")]
    s.t(18, y4 - 2, "SANS FILTRE : L'ENTRETIEN À PRÉVOIR", "t cl", "start")
    table(s, 18, y4, ("Quand", "Quoi"), care, (30, 240), rh=4.6, size=2.3, align="ll")
    return _frame(s, "VC-08", "VC-08 Nomenclature et coûts")


# ==========================================================================
# Hooks for PL-01 / PL-02 (no technical room)
# ==========================================================================

def _pl01(s, P):
    s.pl([P(*p) for p in rect_uv(CASC_BACK, CASC_V[0], U0, CASC_V[1])], "red w2 fcc", True)
    x_, y_ = P(RV["u"], RV["v"])
    s.rect(x_ - 0.6, y_ - 0.6, 1.2, 1.2, "red w2 fs")
    x_, y_ = P(AL["u"], AL["v"])
    s.circ(x_, y_, 0.8, "red w2 fs")


def _pl02(s, P):
    draw_cascade_plan(s, P)
    draw_pit_plan(s, P, holes=False, pump=False)
    draw_rv_plan(s, P)
    draw_al_plan(s, P)


def _pl02_lab(s, P, lab):
    lab(RV["u0"] - 0.30, RV["v"] + 0.12, "Compartiment CT (VC-06)", "t lab red-t", 0, "end")
    lab(AL["u"] - 0.45, AL["v"] + 0.12, "Boîtier AL (VC-07)", "t lab red-t", 0, "end")
    lab(CASC_BACK - 0.30, CASC_MID + 0.30, "Cascade (VC-06)", "t lab red-t", 0, "end")


HOOKS = dict(pl01=_pl01, pl02=_pl02, pl02_lab=_pl02_lab)


def pit_figure():
    s = S("pitfig")
    I = draw_pit_iso(s, 50, VC01_BOX)
    place_callouts(s, I, pit_items(), bounds=(22, 20, 208, 172), dist=17, r=2.6)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="18 16 194 160" class="sheet iso" role="img" aria-label="Puisard, cage et crépine d’aspiration, vue rapprochée">'
            + "\n".join(s.o) + "</svg>")


def principle_figure():
    s = S("prfig")
    draw_principle(s, 4, 8, 288, 92)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 296 108" class="sheet conn" role="img" aria-label="Principe des tubes 1 et 2">'
            + "\n".join(s.o) + "</svg>")


SHEET_FUNCS = [vc01, vc02, vc03, vc04, vc05, vc06, vc07, vc08, SH.pl01, SH.pl02, SH.pl05]
