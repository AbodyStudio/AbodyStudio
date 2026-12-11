"""Variante C - prise d'eau au puisard du grand fond, pompe de piscine au compartiment CT, deux tubes.

Owner's brief: no technical room, no filter, no water treatment plant - one pump and two lines
chosen by the owner: line (tube) 1 sends the water to the cascade, from where it falls back into
the pool; line (tube) 2 takes it out to water the garden (drainage). The water is taken at the
deepest point of the pool, in a pit under a breathable stainless cage flush with the floor.

v2.5.0 (pump A, owner's choice of 11/12/2026): no electrical device in the water any more. The pump is
a 230 V self-priming pool pump with strainer basket, standing dry in the key-locked compartment CT at
the villa end of the cascade wall, just above the water line. The pit and its cage stay as the water
intake (suction A0). The door of CT cuts the pump (IEC 60364-7-702 / NF C 15-100 702.55.4 principle).
What remains besides the pump and the two tubes: the cage, the compartment CT (pump, VA, tee, V1, V2)
and the AL box on a post (protection, contactor, 12 V for the lights and the control circuit).

Author: AbodyStudio Limited - https://abodystudio.com/
"""
import math

import model as M
from model import LV, POOL, FINISH, WALL, SLAB, Q, FLOOR_DEEP, HA
import variant_b as B
from variant_b import hw, kloss, vel, area, PIPE, G, RHO, SLOT, CASCADE, NE_A2, SE_A2, CASC_BACK, COFFRET, plen, OPS

VERSION = "2.5.0"
INDICE = "L"
SUBTITLE = "Variante C : pompe au compartiment CT, deux tubes"
Q_C = 9.0                # flow to the cascade (m3/h), set with V1
Q_GARDEN = 6.0           # flow to the garden, V2 partly closed (m3/h)
U_CMD = 12.0             # SELV control circuit (door contact, float switch), volume 1
U_PUMP = 230.0           # pump supply, single phase

# pit at the deepest point, pool-local x from the NW wall, y from the SW wall: the water intake
PIT = dict(x0=0.0, x1=0.50, y0=1.55, y1=3.45, depth=0.35)
PIT["floor"] = FLOOR_DEEP - PIT["depth"]
CAGE = dict(L=PIT["y1"] - PIT["y0"], W=PIT["x1"] - PIT["x0"], hole=0.008, pitch=0.012, plate=0.003)
CAGE["open_ratio"] = 0.9069 * (CAGE["hole"] / CAGE["pitch"]) ** 2          # 60 deg staggered holes
STUB_Z = PIT["floor"] + 0.12            # suction A0 through the NW wall, near the pit floor
A0_Y = 1.62                             # pool-local y of the suction stub (SW end of the pit)
INTAKE = dict(x0=0.14, x1=0.28, D=0.11)   # suction strainer (bell + grid) on the end of A0, inside the pit

# pump A: self-priming pool pump with strainer basket, 230 V single phase, standing on a plinth in CT.
# Pump-local p = 0 at the motor fan end, p = L at the end of the inlet nozzle; heights from the base.
PUMP = dict(cv=0.5, p2=0.37, p1_max=550.0, eta=0.38, h_at_qc=7.0, L=0.66, W=0.25, H=0.33,
            fan=(0.0, 0.06), motor=(0.06, 0.30), flange=(0.30, 0.34), volute=(0.34, 0.44), pot=(0.44, 0.60), nozzle=(0.60, 0.66),
            z_axis=0.15, r_motor=0.095, r_volute=0.12, z_in=0.17, p_out=0.39, z_out=0.33, pot_top=0.26, lid=0.05,
            self_prime=3.0, head=4, head_2=5, cost=3200)
B.PIPE[40] = 0.0352

U0, V0 = POOL["u0"], POOL["v0"]
WALL_OUT = U0 - FINISH - WALL
# cascade on the NW wall (deep end, orchard side), right above the pump pit; owner's sketch of 11/12/2026
CASC = dict(y0=1.80, y1=3.60, top=B.CASCADE["top"], thick=0.40)
CASC_BACK_C = U0 - CASC["thick"]          # back face of the cascade wall (u)
CASC_MID_V = V0 + (CASC["y0"] + CASC["y1"]) / 2
# technical compartment CT at the SW end of the cascade wall: suction valve VA, pump A, tee, V1, V2 (key-locked door
# on the NW face). Kept under the name RV in the code: u, v = centre; au, av = inner sizes; wall = thickness.
RV = dict(au=0.80, av=1.20, wall=0.10, top=CASC["top"], floor=-0.95, plinth=0.10, z_tee=-0.40, z_t2=-1.10)
RV["u1"] = WALL_OUT                                   # its own SE wall against the pool wall
RV["u0"] = RV["u1"] - RV["au"] - 2 * RV["wall"]
RV["v1"] = V0 + 1.80                                  # NE wall shared with the SW end of the cascade
RV["v0"] = RV["v1"] - RV["av"] - 2 * RV["wall"]
RV["u"], RV["v"] = (RV["u0"] + RV["u1"]) / 2, (RV["v0"] + RV["v1"]) / 2
RV["iu0"], RV["iu1"] = RV["u0"] + RV["wall"], RV["u1"] - RV["wall"]
RV["iv0"], RV["iv1"] = RV["v0"] + RV["wall"], RV["v1"] - RV["wall"]
RV["bottom"] = RV["floor"] - 0.15                     # underside of the floor slab
RV["depth"] = RV["top"] - RV["floor"]
RV["base"] = RV["floor"] + RV["plinth"]               # pump base, on the water line
RV["z_in"] = RV["base"] + PUMP["z_in"]                # pump inlet axis, above the water line
RV["z_out"] = RV["base"] + PUMP["z_out"]
RV["pu"] = RV["iu1"] - 0.22                           # pump axis (u), along v
RV["pv0"] = RV["iv0"] + 0.10                          # motor fan end (v); 10 cm left free for the fan
RV["pv_out"] = RV["pv0"] + PUMP["p_out"]
RV["pv_in"] = RV["pv0"] + PUMP["L"]                   # end of the inlet nozzle
RV["riser_v"] = V0 + A0_Y                             # suction riser A0, from the pit stub up through the floor
RV["tee_u"] = RV["iu0"] + 0.14                        # tee and valves near the door
RV["door"] = (-0.75, -0.15, 0.80)                     # sill, head, width
DRAIN = dict(u=RV["iu0"] + 0.30, v=RV["iv0"] + 0.15)  # floor drain + check valve, into tube 2 under the floor
AL = dict(u=U0 - 3.60, v=V0 + 2.75, top=0.40, w=0.30, h=0.40)    # the only electrical box, on a post outside volume 2
OUTLET = dict(u=M.SOAKAWAY["u"] + M.SOAKAWAY["r"], v=M.SOAKAWAY["v"], z=-1.20)   # tube 2 ends in the soakaway (orchard)
T2_U = 3.40                             # tube 2 runs along the orchard edge

ROUTES = dict(
    A0=[(WALL_OUT - 0.02, V0 + A0_Y), (RV["pu"], V0 + A0_Y)],
    T1=[(RV["tee_u"], RV["pv_out"]), (RV["tee_u"], RV["v1"]), (U0 - 0.30, RV["v1"]), (U0 - 0.30, CASC_MID_V)],
    T2=[(RV["tee_u"], RV["iv0"] + 0.12), (RV["u0"], RV["iv0"] + 0.12), (T2_U, RV["iv0"] + 0.12), (T2_U, OUTLET["v"]), (OUTLET["u"], OUTLET["v"])],
    CABLE=[(COFFRET["u"], COFFRET["v"]), (COFFRET["u"], COFFRET["v"] + 0.50), (AL["u"], COFFRET["v"] + 0.50), (AL["u"], AL["v"])],
    PWR=[(AL["u"], AL["v"]), (AL["u"], RV["v0"] + 0.18), (RV["u0"], RV["v0"] + 0.18)],
    LIGHT=[(AL["u"], AL["v"]), (AL["u"], V0 - 0.40), (U0 + M.FITTINGS["lights"][-1][0], V0 - 0.40)],
)


def lengths():
    return dict(
        a0=(INTAKE["x0"] + FINISH + WALL) + plen(ROUTES["A0"]) + (RV["z_in"] - STUB_Z) + (RV["riser_v"] - RV["pv_in"]),
        t1=abs(RV["z_tee"] - RV["z_out"]) + (RV["pu"] - RV["tee_u"]) + plen(ROUTES["T1"]) + 0.30 + abs(SLOT["level"] - RV["z_tee"]),
        t2=plen(ROUTES["T2"]) + abs(RV["z_t2"] - RV["z_tee"]) + abs(OUTLET["z"] - RV["z_t2"]) + 0.30,
        cable=plen(ROUTES["CABLE"]) + 2 * 0.60,
        pwr=plen(ROUTES["PWR"]) + (AL["top"] + 1.00) + 0.60 + 1.00,
        light=plen(ROUTES["LIGHT"]) + 3 * 0.60 + 2.0,
    )


L = lengths()


def suction(q):
    """Pit -> pump inlet: cage (negligible), intake strainer, A0 pipe, VA, clean strainer basket."""
    return [("Aspiration : cage, crépine d'aspiration au puisard", 0.10 * (q / Q_C) ** 2 + kloss(1.0, q, 63)),
            (f"Tube A0 Ø63 ({L['a0']:.2f} m) + 4 coudes, puisard → pompe", hw(q, 63, L["a0"]) + kloss(3.6, q, 63)),
            ("Vanne VA ouverte + panier du préfiltre propre", kloss(0.2, q, 63) + 0.20 * (q / Q_C) ** 2)]


def tdh(mode="1", q=None, level=None):
    """Total head (mCE). mode 1: line 1, cascade at Q_C; mode 2: line 2, garden at Q_GARDEN.
    level: pool water level for mode 2 (None = full pool; 'end' = pool almost empty, water at the pit floor)."""
    q = q or (Q_C if mode == "1" else Q_GARDEN)
    rows = suction(q)
    rows.append(("Refoulement de la pompe : raccord union, coudes, té", kloss(0.5 + 0.9 + 0.9, q, 63)))
    if mode == "1":
        rows.append(("Vanne V1 ouverte", kloss(0.2, q, 63)))
        rows.append((f"Tube 1 Ø63 ({L['t1']:.2f} m) + 3 coudes, CT → chambre de la cascade", hw(q, 63, L["t1"]) + kloss(2.7, q, 63)))
        v_slot = q / 3600 / (SLOT["width"] * SLOT["gap"])
        rows.append(("Chambre de répartition + lame 600 × 6 mm", kloss(1.5, q, 63) + v_slot ** 2 / (2 * G)))
        rows.append((f"Hauteur statique : lame à {SLOT['level'] - LV['water']:.2f} m au-dessus de l'eau", SLOT["level"] - LV["water"]))
    else:
        rows.append(("Vanne V2 ouverte", kloss(0.2, q, 50)))
        rows.append((f"Tube 2 PEHD Ø50 ({L['t2']:.2f} m) + 4 coudes, CT → puits perdu", hw(q, 50, L["t2"]) + kloss(3.6, q, 50)))
        if level == "end":
            rows.append((f"Hauteur statique en fin de vidange : eau au fond du puisard ({PIT['floor']:+.2f}) → té du compartiment CT ({RV['z_tee']:+.2f})", RV["z_tee"] - PIT["floor"]))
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
    r["v_a0"] = vel(Q_C, 63)
    r["v_t0"] = r["v_a0"]
    r["v_t2"] = vel(Q_GARDEN, 50)
    r["slot_q_per_m"] = Q_C / 3.6 / SLOT["width"]
    r["sheet_ok"] = Q_C >= B.Q_SHEET_MIN
    # duty points asked of the pump, rounded up with 0.3 m margin (a 0.5 CV pool pump is well above both: V1 / V2 throttle)
    PUMP["head"] = math.ceil(r["tdh_1"][1] + 0.3)
    PUMP["head_2"] = math.ceil(r["tdh_2_end"][1] + 0.3)
    # suction side: static lift from the water to the pump inlet, plus suction losses
    s_full = sum(v for _, v in suction(Q_C))
    s_end = sum(v for _, v in suction(Q_GARDEN))
    r["lift_full"] = RV["z_in"] - LV["water"] + s_full
    r["lift_end"] = RV["z_in"] - PIT["floor"] + s_end
    r["npsh_a"] = 10.33 - 0.32 - r["lift_end"]            # atmospheric - vapour pressure at 25 C - lift and losses
    r["p_hyd"] = RHO * G * Q_C / 3600 * r["tdh_1"][1]
    # running power at the cascade point: the pump runs at about h_at_qc on its curve, V1 absorbs the surplus
    r["p1"] = RHO * G * Q_C / 3600 * PUMP["h_at_qc"] / PUMP["eta"]
    r["p1_max"] = PUMP["p1_max"]
    r["i_pump"] = r["p1_max"] / (U_PUMP * 0.85)
    r["drain_h"] = Q["water_vol"] / Q_GARDEN
    # quantities
    pl, pw, pd = CAGE["L"] + 0.40, CAGE["W"] + 0.40, PIT["depth"] + 0.20
    r["caisson"] = (pl, pw, pd)
    r["c_pit"] = pl * pw * pd - CAGE["L"] * CAGE["W"] * PIT["depth"]
    r["pit_surf"] = CAGE["L"] * CAGE["W"] + 2 * (CAGE["L"] + CAGE["W"]) * PIT["depth"]
    trench_len = plen(ROUTES["T2"]) + plen(ROUTES["CABLE"]) + plen(ROUTES["PWR"]) + plen(ROUTES["LIGHT"]) - 3.0
    ct_dig = (RV["u1"] - RV["u0"] + 0.40) * (RV["v1"] - RV["v0"] + 0.40) * (LV["tn"] - RV["bottom"] + 0.10)
    riser_dig = 0.6 * 0.6 * (RV["bottom"] - (STUB_Z - 0.10))
    r["trench"] = 0.4 * 0.6 * trench_len + ct_dig + riser_dig + 1.0
    r["pipes"] = dict(d63=L["a0"] + L["t1"], pehd=L["t2"])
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
                ("4.02", f"Pompe de piscine auto-amorçante {PUMP['cv']:g} CV, 230 V mono, avec préfiltre (panier, couvercle transparent), classe I, IPX5 : {Q_C:.0f} m³/h à {PUMP['head']} mCE et {Q_GARDEN:.0f} m³/h à {PUMP['head_2']} mCE au moins, auto-amorçage ≥ {PUMP['self_prime']:.0f} m", "Self-priming pool pump with strainer", "U", 1, PUMP["cost"]),
                ("4.03", "Accessoires de la pompe : crépine d'aspiration au puisard, vanne d'isolement VA Ø63 à raccords union, 2 manchons souples, plots antivibratiles, socle BA", "Pump fittings", "Ft", 1, 900),
                ("4.04", "Fourreaux à collerette + bagues hydrogonflantes (aspiration A0 dans le voile NO, tube 1 dans le mur de cascade, traversée du fond de CT)", "Puddle-flange sleeves", "U", 3, 150),
                ("4.05", "Canalisations PVC pression PN16 Ø63 collées (aspiration A0 et tube 1)", "PVC Ø63 pipework", "ml", round(p["d63"]), 50),
                ("4.06", "Tube 2 : PEHD Ø50 PN10 du compartiment CT au puits perdu (verger), sortie à grille", "PE tube 2", "ml", round(p["pehd"]), 35),
                ("4.07", f"Compartiment technique CT au bout du mur de cascade, {RV['u1'] - RV['u0']:.2f} × {RV['v1'] - RV['v0']:.2f} hors tout, fond {RV['floor']:+.2f}, socle de la pompe, porte basse à clé avec grilles d'aération haute et basse, té Ø63, vannes 1/4 de tour V1 (tube 1) et V2 (tube 2), raccords union", "Technical compartment with pump", "Ft", 1, 3000),
                ("4.08", "Mur de cascade sur le voile NO (grand fond, au-dessus du puisard) : noyau BA, enduit et chapeau pierre, lame inox 600 mm avec chambre de répartition (tube 1)", "Cascade wall with slot outlet", "Ft", 1, 4500),
                ("4.09", "Essai de mise en pression des canalisations 24 h", "24 h pressure test", "Ft", 1, 300),
                ("4.10", "Échelle inox 316L 4 marches (grand fond 1.80 m)", "Ladder", "U", 1, 2500),
                ("4.11", "Kit d'entretien (épuisette de surface, brosse, manche, trousse d'analyse, diffuseur de chlore flottant)", "Maintenance kit", "Ft", 1, 600),
                ("4.12", "Siphon de sol du compartiment CT + clapet anti-retour, raccordé au tube 2 sous le fond", "CT floor drain", "Ft", 1, 700),
            ]
        if code == "5":
            items = [
                ("5.01", "Alimentation 230 V depuis un départ dédié du TGBT : câble U1000 R2V 3G2,5 mm² sous TPC Ø63 + grillage avertisseur", "230 V supply cable", "ml", round(L["cable"]), 50),
                ("5.02", f"Boîtier AL IP65 fermé à clé sur poteau, à {U0 - AL['u']:.2f} m du bassin (hors volumes) : interrupteur, DDR 30 mA type A, disjoncteurs, horloge, parafoudre", "AL box on a post", "Ft", 1, 3200),
                ("5.03", f"Commande de la pompe dans AL : contacteur KM1 + relais thermique, transformateur de commande 230 / {U_CMD:.0f} V ; dans CT : contact de porte et flotteur de sol en TBTS {U_CMD:.0f} V", "Pump contactor, door switch, float", "Ft", 1, 1000),
                ("5.04", "Projecteur LED 12 V 30 W + niche + presse-étoupe", "12 V LED pool light", "U", 3, 950),
                ("5.05", "Transformateur de sécurité 12 V 300 VA (dans le boîtier AL)", "12 V safety transformer", "U", 1, 800),
                ("5.06", f"Fourreaux TPC Ø40 et câbles : pompe 3G2,5 (AL → CT, {L['pwr']:.0f} m), commande 4 × 1,5 TBTS, câbles 12 V des projecteurs", "Conduits and cables", "ml", round(L["pwr"] + L["light"]), 35),
                ("5.07", "Liaison équipotentielle : ferraillages, cadre et cage inox, lame de la cascade, échelle, canalisations métalliques de CT + piquet de terre", "Equipotential bonding", "Ft", 1, 900),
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
    """Running cost: pump electricity only (no filter, no wash water), at the cascade point."""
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
    print("pump", PUMP["head"], PUMP["head_2"], "lift", round(R["lift_full"], 2), round(R["lift_end"], 2), "npsh_a", round(R["npsh_a"], 2))
    print("p1", round(R["p1"]), "p1 max", round(R["p1_max"]), "I", round(R["i_pump"], 1), "v_a0", round(R["v_a0"], 2))
    print("RV", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in RV.items()})
    print("cage", round(R["cage_open"], 3), round(R["v_cage"], 4), "drain h", round(R["drain_h"], 1))
    print("pit", round(R["c_pit"], 3), "surf", round(R["pit_surf"], 2), "steel", round(R["steel"], 1), "trench", round(R["trench"], 1), "pipes", {k: round(v, 1) for k, v in R["pipes"].items()})
    bd = budget()
    print([(c, f, round(v)) for c, f, v in bd["rows"]], "TOTAL", round(bd["total"]), "TTC", round(bd["ttc"]), "gap", round(bd["gap"]), "ops", round(bd["ops"]))
