"""Variante C - pompe au puisard du grand fond, deux tubes (schéma du propriétaire).

Owner's brief: no technical room, no filter, no water treatment plant - one pump and two lines
chosen by the owner: line (tube) 1 sends the water to the cascade, from where it falls back into
the pool; line (tube) 2 takes it out to water the garden (drainage). The pump lies horizontally in a pit at the deepest point of the pool, under a
breathable stainless cage flush with the floor.

Safety change kept from v2.1.0: the owner's 1 HP 220 V borehole pump cannot be placed in the pool
water (volume 0 allows only SELV, <= 12 V AC or 30 V DC). The pump in the pit has the same shape
and length (4", 1.50 m) with a 24 V DC motor, fed by the AL box on a post outside the zones.
What remains besides the pump and the two tubes: the cage, a 0.40 x 0.40 valve box (tee + V1 + V2)
and the AL box (protection, 24 V safety supply, 12 V for the lights).

Author: AbodyStudio Limited - https://abodystudio.com/
"""
import math

import model as M
from model import LV, POOL, FINISH, WALL, SLAB, Q, FLOOR_DEEP, HA
import variant_b as B
from variant_b import hw, kloss, vel, area, PIPE, G, RHO, SLOT, CASCADE, NE_A2, SE_A2, CASC_BACK, COFFRET, plen, OPS

VERSION = "2.4.1"
INDICE = "K"
SUBTITLE = "Variante C : pompe au puisard, deux tubes"
Q_C = 9.0                # flow to the cascade (m3/h)
Q_GARDEN = 6.0           # flow to the garden, V2 partly closed (m3/h)
U_DC = 24.0              # SELV, ripple-free DC (<= 30 V allowed in volume 0)
ETA = 0.40               # wire-to-water efficiency of a small DC pump (hypothesis)
RHO_CU = 0.0225          # ohm.mm2/m, copper at service temperature
DROP_MAX = 0.05          # voltage drop limit at the rated point

# pit at the deepest point, pool-local x from the NW wall, y from the SW wall
PIT = dict(x0=0.0, x1=0.50, y0=1.55, y1=3.45, depth=0.35)
PIT["floor"] = FLOOR_DEEP - PIT["depth"]
CAGE = dict(L=PIT["y1"] - PIT["y0"], W=PIT["x1"] - PIT["x0"], hole=0.008, pitch=0.012, plate=0.003)
CAGE["open_ratio"] = 0.9069 * (CAGE["hole"] / CAGE["pitch"]) ** 2          # 60 deg staggered holes
# 4" borehole-type pump (the owner's pump shape) at 24 V DC, lying horizontally along y:
# brass discharge head + 1-1/4" outlet at the SW end, stainless multi-stage pump end, perforated inlet between two
# brass rings, motor; proportions taken from the owner's photo; cooling sleeve over inlet + motor
PUMP_C = dict(D=0.10, head_L=0.06, stages_L=0.63, inlet_L=0.12, motor_L=0.69, outlet="1-1/4\"", outlet_id=0.0352,
              sleeve_D=0.15, cradle=0.05, y0=1.70, x=0.25, head=3.0, flow=Q_C, cable_s=4.0)
PUMP_C["L"] = PUMP_C["head_L"] + PUMP_C["stages_L"] + PUMP_C["inlet_L"] + PUMP_C["motor_L"]
PUMP_C["y_inlet"] = PUMP_C["y0"] + PUMP_C["head_L"] + PUMP_C["stages_L"]
PUMP_C["y_motor"] = PUMP_C["y_inlet"] + PUMP_C["inlet_L"]
PUMP_C["y1"] = PUMP_C["y0"] + PUMP_C["L"]
PUMP_C["sleeve"] = (PUMP_C["y_inlet"] - 0.02, PUMP_C["y1"] + 0.10)
PUMP_C["axis"] = PIT["floor"] + PUMP_C["cradle"] + PUMP_C["sleeve_D"] / 2
PUMP_C["top"] = PUMP_C["axis"] + PUMP_C["sleeve_D"] / 2
STUB_Z = PIT["floor"] + 0.12            # fixed stubs through the pit / NW wall
OUT_STUB_Y, CABLE_Y = 1.62, 1.85        # T0 outlet; the flat cable leaves the body near the head
B.PIPE[40] = PUMP_C["outlet_id"]

U0, V0 = POOL["u0"], POOL["v0"]
WALL_OUT = U0 - FINISH - WALL
# cascade on the NW wall (deep end, orchard side), right above the pump pit; owner's sketch of 11/12/2026
CASC = dict(y0=1.75, y1=3.55, top=B.CASCADE["top"], thick=0.40)
CASC_BACK_C = U0 - CASC["thick"]          # back face of the cascade wall (u)
CASC_MID_V = V0 + (CASC["y0"] + CASC["y1"]) / 2
# technical compartment CT at the SW end of the cascade wall: tee, V1, V2 and the 24 V control box (key-locked door)
# (kept under the name RV in the code: u, v = centre, a = inner size, wall = thickness)
RV = dict(u=WALL_OUT - 0.35, v=V0 + 1.40, a=0.50, wall=0.10, top=CASC["top"], bottom=-1.35)
RV["depth"] = RV["top"] - RV["bottom"]
RV["z_pipe"] = -0.95                     # T0, tee and tube 1 ; tube 2 leaves 0.15 lower
RV["z_t2"] = RV["z_pipe"] - 0.15
RV["u0"], RV["u1"] = RV["u"] - RV["a"] / 2 - RV["wall"], RV["u"] + RV["a"] / 2 + RV["wall"]
RV["v0"], RV["v1"] = RV["v"] - RV["a"] / 2 - RV["wall"], RV["v"] + RV["a"] / 2 + RV["wall"]
AL = dict(u=U0 - 3.60, v=V0 + 2.75, top=0.40, w=0.30, h=0.40)    # the only electrical box, on a post outside volume 2
OUTLET = dict(u=M.SOAKAWAY["u"] + M.SOAKAWAY["r"], v=M.SOAKAWAY["v"], z=-1.20)   # tube 2 ends in the soakaway (orchard)
T2_U = 3.40                             # tube 2 runs along the orchard edge

ROUTES = dict(
    T0=[(WALL_OUT - 0.10, V0 + OUT_STUB_Y), (RV["u"], V0 + OUT_STUB_Y), (RV["u"], RV["v"])],
    T1=[(RV["u"], RV["v"]), (RV["u"], RV["v1"]), (U0 - 0.30, RV["v1"]), (U0 - 0.30, CASC_MID_V)],
    T2=[(RV["u"], RV["v"]), (RV["u0"], RV["v"]), (T2_U, RV["v"]), (T2_U, OUTLET["v"]), (OUTLET["u"], OUTLET["v"])],
    CABLE=[(COFFRET["u"], COFFRET["v"]), (COFFRET["u"], COFFRET["v"] + 0.50), (AL["u"], COFFRET["v"] + 0.50), (AL["u"], AL["v"])],
    DC=[(AL["u"], AL["v"]), (AL["u"], RV["v"] + 0.22), (RV["u0"], RV["v"] + 0.22), (WALL_OUT - 0.10, RV["v"] + 0.22), (WALL_OUT - 0.10, V0 + CABLE_Y)],
    LIGHT=[(AL["u"], AL["v"]), (AL["u"], V0 - 0.40), (U0 + M.FITTINGS["lights"][-1][0], V0 - 0.40)],
)


def lengths():
    rise_rv = RV["z_pipe"] - STUB_Z
    return dict(
        hose=0.80,
        t0=plen(ROUTES["T0"]) + rise_rv + 0.30,
        t1=plen(ROUTES["T1"]) + 0.30 + (SLOT["level"] - RV["z_pipe"]),
        t2=plen(ROUTES["T2"]) + abs(OUTLET["z"] - RV["z_t2"]) + 0.30,
        cable=plen(ROUTES["CABLE"]) + 2 * 0.60,
        conduit=plen(ROUTES["DC"]) + (-1.00 - STUB_Z) + 0.60,
        pump_cable=plen(ROUTES["DC"]) + (-1.00 - STUB_Z) + 0.60 + (AL["top"] + 1.00) + 1.00,
        light=plen(ROUTES["LIGHT"]) + 3 * 0.60 + 2.0,
    )


L = lengths()


def entry_loss(q):
    """Cage (negligible) + cooling sleeve + inlet screen of the pump."""
    v_s = q / 3600 / (math.pi / 4 * (PUMP_C["sleeve_D"] ** 2 - PUMP_C["D"] ** 2))
    return 0.10 * (q / Q_C) ** 2 + 1.5 * v_s ** 2 / (2 * G)


def tdh(mode="1", q=None, level=None):
    """Total head (mCE). mode 1: line 1, cascade at Q_C; mode 2: line 2, garden at Q_GARDEN.
    level: pool water level for mode 2 (None = full pool; 'end' = pool almost empty, water at the pit floor)."""
    q = q or (Q_C if mode == "1" else Q_GARDEN)
    rows = [("Entrée : cage, chemise et crépine de la pompe", entry_loss(q)),
            (f"Sortie {PUMP_C['outlet']} + flexible ({L['hose']:.2f} m) + raccord rapide + coude", hw(q, 40, L["hose"]) + kloss(0.5 + 0.9, q, 40)),
            (f"Tube T0 Ø63 ({L['t0']:.2f} m) + 3 coudes, puisard → compartiment CT", hw(q, 63, L["t0"]) + kloss(2.7, q, 63))]
    if mode == "1":
        rows.append(("Té + vanne V1 du compartiment CT", kloss(1.5, q, 63)))
        rows.append((f"Tube 1 Ø63 ({L['t1']:.2f} m) + 3 coudes, CT → chambre de la cascade", hw(q, 63, L["t1"]) + kloss(2.7, q, 63)))
        v_slot = q / 3600 / (SLOT["width"] * SLOT["gap"])
        rows.append(("Chambre de répartition + lame 600 × 6 mm", kloss(1.5, q, 63) + v_slot ** 2 / (2 * G)))
        rows.append((f"Hauteur statique : lame à {SLOT['level'] - LV['water']:.2f} m au-dessus de l'eau", SLOT["level"] - LV["water"]))
    else:
        rows.append(("Té + vanne V2 du compartiment CT (V2 ouverte)", kloss(1.5, q, 50)))
        rows.append((f"Tube 2 PEHD Ø50 ({L['t2']:.2f} m) + 4 coudes, CT → puits perdu", hw(q, 50, L["t2"]) + kloss(3.6, q, 50)))
        if level == "end":
            rows.append((f"Hauteur statique en fin de vidange : eau au fond du puisard ({PIT['floor']:+.2f}) → té du compartiment CT ({RV['z_pipe']:+.2f})", RV["z_pipe"] - PIT["floor"]))
        else:
            rows.append((f"Niveau : sortie au puits perdu ({OUTLET['z']:+.2f}) sous le plan d'eau ({LV['water']:+.2f})", OUTLET["z"] - LV["water"]))
    return rows, sum(v for _, v in rows)


def calc():
    r = {}
    r["L"] = L
    r["turnover"] = Q["water_vol"] / Q_C
    r["tdh_1"] = tdh("1")
    r["tdh_2"] = tdh("2")
    r["tdh_2_end"] = tdh("2", level="end")
    ga = CAGE["L"] * CAGE["W"]
    r["cage_open"] = ga * CAGE["open_ratio"]
    r["v_cage"] = Q_C / 3600 / r["cage_open"]
    r["unblockable"] = max(CAGE["L"], CAGE["W"]) >= B.UNBLOCKABLE[1] and min(CAGE["L"], CAGE["W"]) >= B.UNBLOCKABLE[0]
    r["v_t0"] = vel(Q_C, 63)
    r["v_hose"] = vel(Q_C, 40)
    r["v_sleeve"] = Q_C / 3600 / (math.pi / 4 * (PUMP_C["sleeve_D"] ** 2 - PUMP_C["D"] ** 2))
    r["v_t2"] = vel(Q_GARDEN, 50)
    r["slot_q_per_m"] = Q_C / 3.6 / SLOT["width"]
    r["sheet_ok"] = Q_C >= B.Q_SHEET_MIN
    # pump: two duty points, rounded up with 0.3 m margin
    PUMP_C["head"] = math.ceil(r["tdh_1"][1] + 0.3)
    PUMP_C["head_2"] = math.ceil(r["tdh_2_end"][1] + 0.3)
    h = r["tdh_1"][1]
    r["p_hyd"] = RHO * G * Q_C / 3600 * h
    r["p1"] = r["p_hyd"] / ETA                                   # cascade, average running power
    r["p1_max"] = RHO * G * Q_C / 3600 * PUMP_C["head"] / ETA    # at the rated point
    r["i_dc"] = r["p1_max"] / U_DC
    # the pump's own flat cable runs in the conduit from the pit to the AL box, in one piece
    s_min = 2 * L["pump_cable"] * r["i_dc"] * RHO_CU / (DROP_MAX * U_DC)
    s = next(x for x in (2.5, 4, 6, 10, 16) if x >= s_min)
    i_avg = r["p1"] / U_DC
    drop = 2 * L["pump_cable"] * r["i_dc"] * RHO_CU / s
    r["cable"] = dict(s_min=s_min, s=s, drop=drop, drop_pct=drop / U_DC * 100,
                      drop_avg_pct=2 * L["pump_cable"] * i_avg * RHO_CU / s / U_DC * 100, i_avg=i_avg)
    PUMP_C["cable_s"] = s
    r["drain_h"] = Q["water_vol"] / Q_GARDEN
    # quantities
    pl, pw, pd = CAGE["L"] + 0.40, CAGE["W"] + 0.40, PIT["depth"] + 0.20
    r["caisson"] = (pl, pw, pd)
    r["c_pit"] = pl * pw * pd - CAGE["L"] * CAGE["W"] * PIT["depth"]
    r["pit_surf"] = CAGE["L"] * CAGE["W"] + 2 * (CAGE["L"] + CAGE["W"]) * PIT["depth"]
    trench_len = plen(ROUTES["T2"]) + plen(ROUTES["CABLE"]) + plen(ROUTES["DC"]) + plen(ROUTES["LIGHT"]) - 3.0
    r["trench"] = 0.4 * 0.6 * trench_len + 1.0                   # T0/DC share the trench near the wall; + over-dig of the pit
    r["pipes"] = dict(d63=L["t0"] + L["t1"], pehd=L["t2"])
    r["rebar"] = [
        dict(pos=14, desc="Puisard - radier du caisson HA10 e=15, 2 nappes", d=10, n=2 * (int(pw / 0.15) + 1 + int(pl / 0.15) + 1), L=(pl + pw) / 2 + 0.30),
        dict(pos=15, desc="Puisard - voiles du caisson, U HA10 e=15", d=10, n=int(2 * (pl + pw) / 0.15), L=2 * pd + 0.40),
        dict(pos=16, desc="Puisard - chevêtres autour de l'ouverture du radier HA12", d=12, n=8, L=CAGE["L"] + 0.80),
        dict(pos=17, desc="Mur de cascade (voile NO) - noyau HA10 e=20, 2 faces", d=10, n=2 * int((CASC["y1"] - CASC["y0"]) / 0.20) + 8, L=0.95),
    ]
    for b in r["rebar"]:
        b["kg"] = b["n"] * b["L"] * HA[b["d"]]
    r["steel"] = sum(b["kg"] for b in r["rebar"])
    return r


R = calc()


# ---------------------------------------------------------------------------
# Estimate (DQE) - variant C, budget version: same quantities as indice E for the pool shell,
# local contractor unit prices (Tanger region), epoxy finish + zellige frieze, garden works in phase 2
# ---------------------------------------------------------------------------
TARGET_HT = 120000
PRICE = {   # unit prices (MAD HT) replacing those of indice E; quantities unchanged
    "1.01": 1500, "1.02": 600, "1.03": 8, "1.04": 30, "1.05": 40, "1.06": 15, "1.07": 180, "1.08": 600, "1.09": 60, "1.10": 180, "1.11": 35,
    "2.01": 950, "2.02": 1300, "2.03": 1300, "2.04": 11, "2.05": 60,
    "3.01": 45, "3.02": 20, "3.03": 85, "3.06": 400,
    "7.02": 1000,
}
FRIEZE_H = 0.20                         # zellige band at the waterline (m)


def dqe_c():
    lots, _ = M.dqe()
    out = []
    p = R["pipes"]
    pl, pw, pd = R["caisson"]
    io = {it[0]: it for _, _, _, items in lots for it in items}
    phase2 = sum(it[4] * it[5] for it in lots[5][3] if it[0] != "6.10") + io["5.06"][4] * io["5.06"][5]
    for code, fr, en, items in lots:
        items = [(it[0], it[1], it[2], it[3], it[4], PRICE.get(it[0], it[5])) for it in items]
        if code == "1":
            items = [it if it[0] != "1.05" else ("1.05", "Fouilles en tranchée (tube 2, câbles), fouille du compartiment CT et surcreusement du puisard", it[2], "m³", round(R["trench"], 1), it[5]) for it in items]
            items = [it if it[0] != "1.06" else ("1.06", "Évacuation des déblais excédentaires ou régalage sur le terrain (foisonnement 1.25)", it[2], it[3], it[4], it[5]) for it in items]
        if code == "2":
            items = [it for it in items if it[0] != "2.06"]
            items.append(("2.06", f"Caisson du puisard {pl:.2f} × {pw:.2f} × {pd:.2f} hors tout : béton B25 + hydrofuge, coulé avec le radier", "Pump pit concrete", "m³", round(R["c_pit"], 2), 1300))
            items.append(("2.07", "Acier HA FeE500 pour le caisson du puisard et le noyau du mur de cascade (repères 14 à 17)", "Rebar for pit and cascade core", "kg", round(R["steel"], -1), 11))
        if code == "3":
            area = io["3.04"][4]
            per = 2 * (M.POOL_L + M.POOL_W)
            items = [it for it in items if it[0] not in ("3.04", "3.05")]
            items.insert(3, ("3.04", "Revêtement époxy pour piscine : primaire + 2 couches, teinte claire, sur enduit et membrane", "Epoxy pool coating", "m²", area, 60))
            items.insert(4, ("3.05", "Margelles préfabriquées en béton 50 × 50, nez arrondi, antidérapantes", "Precast coping", "ml", io["3.05"][4], 180))
            items.append(("3.07", "Puisard : enduit hydrofuge + membrane ciment flexible 2 couches + époxy (continuité avec le bassin)", "Pit lining", "m²", round(R["pit_surf"], 1), 120))
            items.append(("3.08", f"Frise de zellige {FRIEZE_H * 100:.0f} cm à la ligne d'eau, collée C2TE S1, joints époxy", "Zellige waterline frieze", "m²", round(FRIEZE_H * per, 1), 450))
        if code == "4":
            items = [
                ("4.01", f"Cage inox 316L perforée {CAGE['L'] * 1000:.0f} × {CAGE['W'] * 1000:.0f} en 2 panneaux (tôle 3 mm, trous Ø8 au pas de 12), cadre scellé au ras du fond, vis inviolables", "Stainless pit cage", "U", 1, 4000),
                ("4.02", f"Pompe de forage 4\" immergée TBTS {U_DC:.0f} V CC, Ø{PUMP_C['D'] * 1000:.0f} × {PUMP_C['L']:.2f} m, {Q_C:.0f} m³/h à {PUMP_C['head']} mCE et {Q_GARDEN:.0f} m³/h à {PUMP_C['head_2']} mCE, pose horizontale admise, inox, contrôleur, câble plat 2 × {PUMP_C['cable_s']:g} mm² de {math.ceil(L['pump_cable'])} m", "24 V DC borehole pump", "U", 1, 6000),
                ("4.03", "Kit de pose : chemise de refroidissement Ø150, berceau inox, flexible 1-1/4\", raccord rapide inox, anneaux et perche de levage", "Pump installation kit", "Ft", 1, 1500),
                ("4.04", "Fourreaux à collerette + bagues hydrogonflantes (sortie T0, fourreau du câble, tube 1 dans le mur de cascade)", "Puddle-flange sleeves", "U", 3, 150),
                ("4.05", "Canalisations PVC pression PN16 Ø63 collées (T0 et tube 1)", "PVC Ø63 pipework", "ml", round(p["d63"]), 50),
                ("4.06", "Tube 2 : PEHD Ø50 PN10 du compartiment CT au puits perdu (verger), sortie à grille", "PE tube 2", "ml", round(p["pehd"]), 35),
                ("4.07", f"Compartiment technique CT dans le mur de cascade, {RV['a'] + 2 * RV['wall']:.2f} × {RV['a'] + 2 * RV['wall']:.2f} hors tout, fond {RV['bottom']:+.2f} drainant : porte pierre fermée à clé, té Ø63, vannes 1/4 de tour V1 (tube 1) et V2 (tube 2), raccords union, purge", "Technical compartment", "Ft", 1, 2200),
                ("4.08", "Mur de cascade sur le voile NO (grand fond, au-dessus du puisard) : noyau BA, enduit et chapeau pierre, lame inox 600 mm avec chambre de répartition (tube 1)", "Cascade wall with slot outlet", "Ft", 1, 4500),
                ("4.09", "Essai de mise en pression des canalisations 24 h", "24 h pressure test", "Ft", 1, 300),
                ("4.10", "Échelle inox 316L 4 marches (grand fond 1.80 m)", "Ladder", "U", 1, 2500),
                ("4.11", "Kit d'entretien (épuisette de surface, brosse, manche, trousse d'analyse, diffuseur de chlore flottant)", "Maintenance kit", "Ft", 1, 600),
            ]
        if code == "5":
            items = [
                ("5.01", "Alimentation 230 V depuis un départ dédié du TGBT : câble U1000 R2V 3G2,5 mm² sous TPC Ø63 + grillage avertisseur", "230 V supply cable", "ml", round(L["cable"]), 50),
                ("5.02", f"Boîtier AL IP65 fermé à clé sur poteau, à {U0 - AL['u']:.2f} m du bassin (hors volumes) : interrupteur, DDR 30 mA type A, disjoncteurs, horloge, parafoudre", "AL box on a post", "Ft", 1, 3200),
                ("5.03", f"Alimentation de sécurité 230 V / {U_DC:.0f} V CC (transformateur de sécurité NF EN 61558-2-6) dans le boîtier AL", "24 V DC safety supply", "U", 1, 1300),
                ("5.04", "Projecteur LED 12 V 30 W + niche + presse-étoupe", "12 V LED pool light", "U", 3, 950),
                ("5.05", "Transformateur de sécurité 12 V 300 VA (dans le boîtier AL)", "12 V safety transformer", "U", 1, 800),
                ("5.06", "Fourreaux TPC Ø40 (câble de la pompe, câbles 12 V des projecteurs) et câbles 12 V", "Conduits and 12 V cables", "ml", round(L["conduit"] + L["light"]), 35),
                ("5.07", "Liaison équipotentielle : ferraillages, cadre et cage inox, lame de la cascade, échelle + piquet de terre", "Equipotential bonding", "Ft", 1, 900),
                ("5.08", f"Boîtier de commande TBTS {U_DC:.0f} V dans le compartiment CT (marche / arrêt de la pompe, voyant), IP65, câble de commande vers AL", "24 V control box in CT", "U", 1, 600),
            ]
        if code == "6":
            items = [("6.10", "Puits perdu Ø1.20 m prof. 2.50 m rempli de pierres + regard : exutoire du tube 2 et du drain périphérique", "Soakaway", "Ft", 1, 2500)]
        if code == "7":
            items = [("7.01", "Eau du puits du terrain, pompée par votre pompe 220 V (hors du bassin) : essai d'étanchéité + remplissage, tuyaux", "Well water for test and filling", "Ft", 1, 300)] + [it for it in items if it[0] != "7.01"]
        fr = {"4": "Hydraulique : pompe, tubes 1 et 2, cascade", "6": "Exutoire du tube 2 (abords et jardins : phase 2, en option)"}.get(code, fr)
        out.append((code, fr, en, items))
    area = io["3.04"][4]
    opts = ("O", "Options (non comprises dans le total)", "Options", [
        ("OPT.1", "Phase 2 - abords et jardins de l'indice E : plage solarium, escalier d'accès, gazon, massifs, haie de cyprès, arrosage, douche, caniveau, bordures, allée, clôture du poulailler, éclairage extérieur", "Phase 2 - garden works", "Ft", 1, round(phase2, -2)),
        ("OPT.2", "Zellige sur toutes les faces du bassin au lieu de l'époxy (supplément, joints époxy)", "Full zellige instead of epoxy (extra)", "m²", area, 390),
        ("OPT.3", "Filtre à cartouche 13.9 m² sur le tube 1, dans un coffre accolé au compartiment CT (couvercle pierre, cartouche de rechange) : l'eau reste claire", "Cartridge filter on tube 1", "Ft", 1, 9500),
        ("OPT.4", "Robot nettoyeur sans fil à filtre intégré (batterie rechargée hors volumes) : aspire le fond et filtre l'eau sans aucun tuyau", "Cordless robot cleaner", "U", 1, 7000),
        ("OPT.5", "Deux skimmers raccordés au puisard (écrémage de la surface)", "Two skimmers to the pit", "Ft", 1, 3200),
        ("OPT.6", "Clôture de sécurité amovible h 1.20 m + portillon auto-fermant", "Safety fence", "ml", 36, 400),
        ("OPT.7", "Couverture de sécurité à barres", "Safety bar cover", "U", 1, 12000),
    ])
    return out, opts


def totals(lots):
    return sum(it[4] * it[5] for _, _, _, items in lots for it in items)


def ops_costs():
    """Running cost: pump electricity only (no filter, no wash water)."""
    o = OPS
    hours = o["days_summer"] * o["h_summer"] + o["days_winter"] * o["h_winter"]
    e = R["p1"] * hours / 1000
    return dict(hours=hours, energy=e, cost=e * o["tariff"])


def budget():
    """Lot totals, total HT / TVA / TTC and the gap to the owner's target (120 000 MAD HT)."""
    lots, opts = dqe_c()
    rows = [(code, fr, sum(it[4] * it[5] for it in items)) for code, fr, en, items in lots]
    tot = sum(r[2] for r in rows)
    oc = ops_costs()
    return dict(rows=rows, total=tot, tva=tot * 0.20, ttc=tot * 1.20, target=TARGET_HT, gap=tot - TARGET_HT,
                opts=opts[3], energy=oc["energy"], ops=oc["cost"], hours=oc["hours"])


if __name__ == "__main__":
    print("lengths", {k: round(v, 2) for k, v in L.items()})
    for k in ("tdh_1", "tdh_2", "tdh_2_end"):
        rows, t = R[k]
        print(k, round(t, 2), [(n[:30], round(v, 3)) for n, v in rows])
    print("pump", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in PUMP_C.items()})
    print("p1", round(R["p1"]), "p1 max", round(R["p1_max"]), "I", round(R["i_dc"], 1), "cable", {k: round(v, 2) for k, v in R["cable"].items()}, "L", round(L["pump_cable"], 2))
    print("cage", round(R["cage_open"], 3), round(R["v_cage"], 4), "sleeve", round(R["v_sleeve"], 3), "drain h", round(R["drain_h"], 1))
    print("pit", round(R["c_pit"], 3), "surf", round(R["pit_surf"], 2), "steel", round(R["steel"], 1), "trench", round(R["trench"], 1), "pipes", {k: round(v, 1) for k, v in R["pipes"].items()})
    bd = budget()
    print([(c, f, round(v)) for c, f, v in bd["rows"]], "TOTAL", round(bd["total"]), "TTC", round(bd["ttc"]), "gap", round(bd["gap"]), "ops", round(bd["ops"]))
