"""Construit la variante C (pompe au compartiment CT, deux tubes) : page HTML, planches SVG, archive zip.

Même bassin que l'indice E (v1.3.1). Ni local technique, ni filtre, ni skimmer : une pompe de piscine
230 V auto-amorçante au sec dans le compartiment CT fermé à clé, l'eau prise au puisard du grand fond
sous une cage, et deux tubes (tube 2 vers le jardin, tube 1 vers la cascade).
Author: AbodyStudio Limited - https://abodystudio.com/
Usage : python3 build_c.py
"""
import os
import re
import shutil
import sys
import unicodedata
import zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "src"))

import model  # noqa: E402
import variant_b as B  # noqa: E402
import variant_c as VC  # noqa: E402

DATE = "11/12/2026"
model.VERSION, model.INDICE, model.DATE = VC.VERSION, VC.INDICE, DATE

import sheets as SH  # noqa: E402
import sheets_c as SC  # noqa: E402
import build  # noqa: E402
from build import esc, fr, nf, money, hm, ic, NB  # noqa: E402
from model import Q, LV, POOL_L, POOL_W, WATER_SHALLOW, WATER_DEEP, AUTHOR, CONTRACTOR, hu  # noqa: E402

VERSION, INDICE = VC.VERSION, VC.INDICE
ZIP_NAME = f"AbodyStudio_Gharsa-Foquiya_Piscine-Sans-Local-Technique_v{VERSION}.zip"
R, PM, CG, RV, AL = VC.R, VC.PUMP, VC.CAGE, VC.RV, VC.AL
L = VC.L
DIST_AL = model.POOL["u0"] - AL["u"]
CT_SIZE = f"{nf(RV['u1'] - RV['u0'])} × {nf(RV['v1'] - RV['v0'])}"
PUMP_TXT = f"pompe de piscine {nf(PM['cv'], 1)}{NB}CV ({nf(PM['p2'])}{NB}kW), 230{NB}V, auto-amorçante, avec préfiltre"

# ---------------------------------------------------------------------------
# Wiring: variant sheets, estimate, cartouche
# ---------------------------------------------------------------------------
SH.SHEETS = SC.VC_SHEETS
SH.VARIANT = SC.HOOKS
SH.FRAME_SUB = VC.SUBTITLE
build.SHEETS = SC.VC_SHEETS
build.dqe = VC.dqe_c
build.ICONS["solid"] += ["arrow-down", "plug", "ban", "scale-balanced", "toolbox", "gauge-high", "droplet", "circle-plus", "lock", "recycle"]

BD = VC.budget()


def n0(x):
    return money(round(x))


def sgn(x):
    return (f"+{money(round(x))}" if x >= 0 else f"−{money(round(-x))}")


# ---------------------------------------------------------------------------
# Content overrides (French)
# ---------------------------------------------------------------------------

def facts():
    rows = [
        ("Bassin (inchangé)", f"{nf(POOL_L)} × {nf(POOL_W)} m - 50 m²"),
        ("Profondeur d'eau", f"{nf(WATER_SHALLOW)} m → {nf(WATER_DEEP)} m"),
        ("Volume d'eau", f"{hu(Q['water_vol']).replace('.', ',')} m³"),
        ("Local technique", "aucun"),
        ("Pompe", f"piscine 230 V au compartiment CT - {nf(VC.Q_C, 0)} m³/h"),
        ("Tubes", "1 cascade - 2 jardin"),
        ("Budget", f"{n0(BD['total'])} MAD HT"),
    ]
    return "".join(f"<div><dt>{esc(a)}</dt><dd>{esc(b)}</dd></div>" for a, b in rows)


build.facts = facts

build.HYD = [
    ("Pompe", f"{PUMP_TXT[0].upper() + PUMP_TXT[1:]}, posée au sec dans le compartiment CT sur un socle à {nf(RV['base'])}, juste au-dessus de l'eau ({nf(LV['water'])}) ; amorçage jusqu'à {nf(PM['self_prime'], 1)} m, hauteur d'aspiration {nf(R['lift_end'])} m en fin de vidange ; {nf(VC.Q_C, 0)} m³/h à {PM['head']} mCE (cascade) et {nf(VC.Q_GARDEN, 0)} m³/h à {PM['head_2']} mCE (fin de vidange)"),
    ("Puisard et prise d'eau", f"Puisard {nf(CG['L'])} × {nf(CG['W'])} × {nf(VC.PIT['depth'])} m au point le plus bas, fond {nf(VC.PIT['floor'])} : seulement la crépine d'aspiration au bout du tube A0, rien d'électrique ; cage inox 316L au ras du fond, trous Ø8 au pas de 12 mm ({CG['open_ratio'] * 100:.0f} % de vide), plus grande qu'un corps"),
    ("Tube A0 (aspiration)", f"PVC PN16 Ø63, {nf(L['a0'], 1)} m, de la crépine du puisard à la pompe : traverse le voile NO par un fourreau à collerette, monte dans le compartiment CT, vanne VA avant le préfiltre"),
    ("Tube 1", f"PVC PN16 Ø63, {nf(L['t1'], 1)} m, du compartiment CT à la cascade, dans le mur : la lame 600 × 6 mm renvoie l'eau au bassin juste au-dessus du puisard, vanne V1"),
    ("Tube 2", f"PEHD Ø50, {nf(L['t2'], 1)} m, du compartiment CT au puits perdu du verger : vidange et arrosage, vanne V2"),
    ("Cascade et compartiment CT", f"Mur de cascade sur le voile NO (grand fond), au-dessus du puisard ; à son extrémité côté villa, le compartiment CT {CT_SIZE} m hors tout à porte pierre fermée à clé : pompe, VA, té, V1, V2, raccords union, siphon de sol avec clapet vers le tube 2"),
    ("Filtration", "Aucune : ni filtre ni skimmer, à la demande du propriétaire. Options sans toucher au bassin : filtre à cartouche sur le tube 1 près du compartiment CT, ou robot sans fil à filtre intégré"),
    ("Traitement", "Chlore (diffuseur flottant ou dosage manuel) et correction du pH ; pas d'électrolyseur au sel : l'eau doit pouvoir aller au verger"),
    ("Canalisations", f"PVC PN16 Ø63 : {nf(R['pipes']['d63'], 1)} ml (A0 et tube 1) ; PEHD Ø50 : {nf(R['pipes']['pehd'], 1)} ml (tube 2). Essai de pression 24 h avant remblai"),
]
build.ELEC = [
    ("Alimentation", f"Départ dédié 16 A au TGBT de la villa, câble 3G2,5 sous TPC jusqu'au boîtier AL, {nf(L['cable'], 1)} m"),
    ("Boîtier AL", f"IP65, fermé à clé, sur poteau à {nf(DIST_AL)} m du bassin, hors des volumes 0, 1 et 2 ; interrupteur I0 cadenassable, DDR 30 mA type A, disjoncteur 10 A de la pompe, contacteur KM1 avec relais thermique, horloge H, transformateur de commande 12 V, parafoudre"),
    ("Compartiment CT (volume 1)", f"La pompe 230 V classe I y est admise parce que le compartiment ne s'ouvre qu'avec une clé et que son ouverture coupe la pompe (CEI 60364-7-702 § 702.55.4) : contact de porte CP et flotteur FL en série avec l'horloge sur la bobine de KM1, commande en 12 V TBTS. Câble 3G2,5 de {nf(L['pwr'], 1)} m sous fourreau depuis AL, presse-étoupe IP68, pompe reliée à la terre"),
    ("Bassin (volume 0)", "Seulement les projecteurs 12 V. Aucun moteur ni câble 230 V dans l'eau ou dans le puisard : le puisard ne contient que la crépine d'aspiration"),
    ("Éclairage", "3 projecteurs LED 12 V 30 W par transformateur de sécurité dans AL. Les bornes de jardin à moins de 3,50 m du bassin passent en TBTS 12 V"),
    ("Liaison équipotentielle", "Ferraillages du bassin et du puisard, cadre et cage inox, lame de la cascade et échelle reliés à la LEL et au piquet de terre"),
    ("Conformité", "Concept établi sur les principes de la NF C 15-100 section 702 / CEI 60364-7-702, non vérifié : à valider et réceptionner par un électricien qualifié"),
]

build.SPECS = [
    ("trowel-bricks", "Lot 1 - Terrassements", [
        "Mêmes terrassements que l'indice E pour le bassin, sans local technique. La fouille du grand fond est surcreusée au droit du puisard.",
        f"Fouilles : {nf(R['trench'], 1)} m³ pour le tube 2 (vers le verger), les câbles, le compartiment CT et la remontée du tube A0 ; le tube 1 reste dans le mur de cascade.",
        "Remblai seulement après l'essai d'étanchéité et l'essai de pression des canalisations.",
    ]),
    ("helmet-safety", "Lot 2 - Béton armé", [
        "Bassin identique à l'indice E (radier, voiles, chaînage, escalier, aciers repères 1 à 13).",
        f"Caisson du puisard {R['caisson'][0]:.2f} × {R['caisson'][1]:.2f} × {R['caisson'][2]:.2f} m coulé avec le radier ({nf(R['c_pit'])} m³), chevêtres HA12 autour de l'ouverture, cadre de la cage scellé.",
        "Fourreau à collerette posé avant coulage dans le voile NO pour le tube A0 (aspiration) ; plus aucun câble ne traverse le bassin.",
        f"Mur de cascade : noyau BA de 0,20 m sur le voile NO (repère 17), fourreau du tube 1 vers la chambre de répartition. Compartiment CT {CT_SIZE} m : radier de 0,15 m à {nf(RV['floor'])}, socle de la pompe, voiles de 0,10 m.",
    ]),
    ("water", "Lot 3 - Étanchéité", [
        "Bassin : enduit hydrofuge + ciment flexible 2 couches, continu dans le puisard et remonté sur la face mouillée de la cascade jusqu'à l'arase. L'époxy et la frise de zellige sont des finitions : elles n'étanchent pas.",
        "Joints hydrogonflants à toutes les reprises ; bagues hydrogonflantes à toutes les traversées.",
        "Essai d'étanchéité du bassin pendant 7 jours avant remblai.",
    ]),
    ("faucet-drip", "Lot 4 - Hydraulique", [
        f"{PUMP_TXT[0].upper() + PUMP_TXT[1:]} posée sur son socle dans le compartiment CT, raccords union à l'entrée et à la sortie, vanne VA sur l'aspiration : elle se dépose sans vider le bassin. Crépine d'aspiration au bout du tube A0 dans le puisard.",
        f"Cage inox 316L {CG['L'] * 1000:.0f} × {CG['W'] * 1000:.0f} vissée au ras du fond : rien ne dépasse et elle ne peut pas être obstruée par une personne.",
        "Compartiment CT dans le mur de cascade : V1 ouverte = cascade, V2 ouverte = jardin. V2 reste fermée hors vidange. Siphon de sol avec clapet anti-retour vers le tube 2 : le compartiment ne garde pas d'eau.",
        "Pas de filtre ni de skimmer : options possibles plus tard (filtre sur le tube 1 près du compartiment CT, robot sans fil).",
    ]),
]

build.SEQ = [
    ("Préparation", "Relevé et implantation à partir de la façade, comme à l'indice E. Laisser le chlore de la piscine Intex se dissiper 3 à 4 jours, puis la vider dans le verger."),
    ("Terrassement", "Fouille du bassin et surcreusement du puisard au grand fond. Contrôle du fond de forme."),
    ("Fondation", "Hérisson, béton de propreté, lit du drain périphérique ; fond du caisson du puisard."),
    ("Radier et puisard", "Ferraillage du radier et du caisson, chevêtres, cadre de la cage, aciers en L des voiles. <b>Point d'arrêt :</b> réception du ferraillage. Coulage en une fois."),
    ("Voiles", "Joint hydrogonflant, voiles et chaînage avec le fourreau du tube A0 sous la cascade, les niches des projecteurs et l'attente du mur de cascade sur le voile NO."),
    ("Cascade et tranchées", "Noyau du mur de cascade au-dessus du puisard et compartiment CT ; tranchées du tube 2 (verger) et des câbles."),
    ("Canalisations", "A0 et sa crépine, VA, té, V2, V1, tube 2 et tube 1. <b>Point d'arrêt :</b> essai de pression 24 h avant de recouvrir."),
    ("Cure", "21 à 28 jours. Pendant ce temps : fourreaux électriques, poteau et boîtier AL, puits perdu, escalier d'accès."),
    ("Étanchéité", "Bassin, puisard et face de la cascade. <b>Point d'arrêt :</b> essai d'étanchéité de 7 jours, puis remblai."),
    ("Finitions", "Primaire et 2 couches d'époxy, frise de zellige à la ligne d'eau, margelles, porte du compartiment CT, enduit et chapeau de la cascade, chambre et lame inox."),
    ("Équipements", "Cage, pompe et préfiltre dans le compartiment CT, contact de porte et flotteur, boîtier AL. L'électricien vérifie le DDR, la coupure de la pompe à l'ouverture de la porte, la mise à la terre et la liaison équipotentielle."),
    ("Essais", "Amorçage de la pompe (préfiltre rempli), cascade (V1), puis jardin (V2) ; réglage de V2 pour le débit au verger ; essai porte ouverte : la pompe doit s'arrêter."),
    ("Mise en eau", "Remplissage avec l'eau du puits du terrain (votre pompe 220 V reste dans le puits), équilibrage de l'eau, remise au propriétaire de la procédure plastifiée et des clés. Abords et jardins : phase 2."),
]

build.GANTT = [
    ("Préparation et implantation", 1, 1), ("Dépose de la piscine Intex", 1, 1), ("Terrassement, fondation, puisard", 2, 1.5),
    ("Radier et caisson du puisard", 3, 1), ("Voiles et chaînage", 4, 1.5), ("Noyau de la cascade, tranchées", 5, 1),
    ("Canalisations et essai de pression", 5, 1.5), ("Cure du béton", 5.5, 3.5), ("Enduit et membrane", 9, 1),
    ("Essai d'étanchéité et remblai", 10, 1), ("Époxy, zellige, margelles, cascade", 11, 2),
    ("Électricité, cage, pompe au CT", 11, 2), ("Mise en eau et essais", 13, 1),
]

GL = dict(build.GLOSS)
for k in ("Local technique", "Filtre à sable", "Bonde de fond", "Prise balai", "Nourrice (collecteur)", "Skimmer", "Buse de refoulement", "Mosaïque pâte de verre"):
    GL.pop(k, None)
GL.update({
    "Puisard": "حوض تجميع",
    "Cage de protection": "قفص حماية",
    "Pompe auto-amorçante": "مضخة ذاتية التحضير",
    "Panier préfiltre": "سلة المرشح الأولي",
    "Crépine d'aspiration": "مصفاة الشفط",
    "Cascade / lame d'eau": "شلال / شفرة مائية",
    "Compartiment technique": "حجرة تقنية",
    "Vanne": "صمام",
    "Très basse tension de sécurité": "جهد منخفض جدا للسلامة",
    "Tuyau": "أنبوب",
    "Revêtement époxy": "طلاء إيبوكسي",
    "Zellige": "زليج",
})
build.GLOSS = list(GL.items())

build.VERIFY = build.VERIFY + [
    f"Prix : les prix unitaires sont ceux d'un entrepreneur local (budget de {money(round(BD['total']))} MAD HT pour un objectif de {money(BD['target'])}) ; les faire confirmer par un devis signé avant de commander. Ne pas réduire l'acier ni le béton sans l'accord du BET.",
    f"Fiche de la pompe réellement achetée : auto-amorçante jusqu'à {nf(PM['self_prime'], 1)} m au moins, points {nf(VC.Q_C, 0)} m³/h à {PM['head']} mCE et {nf(VC.Q_GARDEN, 0)} m³/h à {PM['head_2']} mCE sur sa courbe, puissance absorbée ≤ {n0(PM['p1_max'])} W, encombrement ≤ {nf(PM['L'])} × {nf(PM['W'])} × {nf(PM['H'])} m pour tenir dans le compartiment CT, raccords Ø50/63.",
    "Électricité : l'électricien valide le concept (boîtier AL hors volumes, compartiment CT fermé à clé dont l'ouverture coupe la pompe, commande 12 V, DDR 30 mA, terre, liaison équipotentielle) avant l'achat de la pompe et du boîtier.",
    "Rejet au jardin : vérifier la capacité d'infiltration du verger par un essai à l'eau claire avant la première vidange.",
    "Sans filtre, l'eau se trouble plus vite : décider avant le chantier si l'on ajoute le filtre sur le tube 1 (option) : il se loge dans un coffre accolé au compartiment CT.",
]


# ---------------------------------------------------------------------------
# New sections
# ---------------------------------------------------------------------------

def tbl(head, rows, num=()):
    th = "".join(f'<th class="num">{esc(h)}</th>' if i in num else f"<th>{esc(h)}</th>" for i, h in enumerate(head))
    body = []
    for r in rows:
        cells = []
        for i, c in enumerate(r):
            tag = "th" if i == 0 else "td"
            cls = ' class="num"' if i in num else ""
            cells.append(f"<{tag}{cls}>{c if str(c).startswith('<') else esc(c)}</{tag}>")
        body.append("<tr>" + "".join(cells) + "</tr>")
    return f'<div class="tbl"><table><thead><tr>{th}</tr></thead><tbody>{"".join(body)}</tbody></table></div>'


def sec_principle():
    orig = [("BASSIN", "10 × 5 m, 50,373 m³"), ("LOCAL TECHNIQUE EXTÉRIEUR", "2,40 × 2,00 m, à 3,55 m"), ("ÉQUIPEMENTS CLASSIQUES", "sable, vanne 6 voies, 4 aspirations, 4 buses")]
    new = [("BASSIN", "inchangé"), ("UNE POMPE", "230 V, au sec dans le CT"), ("UNE CAGE", "sur la prise d'eau"),
           ("TUBE 2", "vers le jardin"), ("TUBE 1", "vers la cascade"), ("UN BOÎTIER", f"AL, à {nf(DIST_AL)} m")]
    chip = lambda a, b, c="": f'<div class="chip{c}"><b>{esc(a)}</b><span>{esc(b)}</span></div>'
    return f'''<section class="blk" id="principe">
  <h2><span class="sn">03</span>Principe : une pompe, deux tubes</h2>
  <p class="lead">{fr("Le bassin de l'indice E ne change pas : dimensions, implantation, niveaux, profil du fond et structure ; la finition devient un époxy clair avec une frise de zellige à la ligne d'eau. Tout le reste est remplacé par votre schéma : une pompe qui prend l'eau au point le plus bas, sous une cage métallique ajourée, et deux tubes. Le tube 1 l'envoie vers la cascade, au-dessus du grand fond, d'où elle retombe dans le bassin ; le tube 2 l'envoie dehors, vers le jardin.")}</p>
  <div class="flow"><p class="flow-l">Indice E</p><div class="chips">{"".join(chip(a, b) for a, b in orig)}</div>
  <p class="flow-a">{ic("arrow-down")}</p><p class="flow-l red">Variante C</p><div class="chips">{"".join(chip(a, b, " new") for a, b in new)}</div>
  <p class="flow-k">{ic("ban")} Ni local technique, ni filtre, ni skimmer</p></div>
  <div class="two">
    <div class="spec"><h3>{ic("shield-halved")}Ce qui reste en plus de la pompe et des tubes</h3><ul>
      <li>{fr(f"La cage inox au ras du fond, sur le puisard : elle laisse entrer l'eau vers la crépine du tube A0 et ne peut pas retenir une personne ({nf(CG['L'])} × {nf(CG['W'])} m).")}</li>
      <li>{fr(f"La cascade sur le grand fond, au-dessus du puisard, avec à son bout le compartiment CT de {CT_SIZE} m fermé à clé : la pompe au sec, la vanne VA, le té et les deux vannes qui choisissent le tube 1 ou le tube 2. Ouvrir la porte arrête la pompe.")}</li>
      <li>{fr(f"Le boîtier AL sur un poteau à {nf(DIST_AL)} m du bassin : DDR 30 mA, contacteur et horloge de la pompe, transformateurs 12 V des projecteurs et de la commande.")}</li>
    </ul></div>
    <div class="spec"><h3>{ic("circle-check")}Ce qui ne change pas</h3><ul>
      <li>{fr("Bassin 10,00 × 5,00 m centré sur la façade, à 5,00 m de la villa ; margelles à −0,70, eau à −0,85.")}</li>
      <li>{fr(f"Profondeur 0,55 → 1,80 m, rupture de pente à 1,20 m, volume {hu(Q['water_vol']).replace('.', ',')} m³.")}</li>
      <li>{fr("Radier, voiles et chaînage de l'indice E, escalier d'entrée, projecteurs, échelle, plage, jardins, escalier d'accès.")}</li>
    </ul></div>
  </div>
</section>'''


def sec_pump():
    items = SC.pit_items()
    lis = "".join(f"<li>{esc(t_)}</li>" for _, _, t_ in items)
    pos = [("Cascade (usage normal)", "ouverte", "fermée", "tube 1 → cascade → bassin", f"{nf(VC.Q_C, 0)} m³/h"),
           ("Jardin, vidange", "fermée", "ouverte, réglée", "tube 2 → verger, puits perdu", f"{nf(VC.Q_GARDEN, 0)} m³/h"),
           ("Arrêt, entretien", "fermée", "fermée", "pompe arrêtée (porte ouverte ou AL coupé)", "0")]
    return f'''<section class="blk" id="pompe">
  <h2><span class="sn">00</span>La prise d'eau au puisard, la pompe au compartiment CT</h2>
  <p class="lead">{fr(f"L'eau est prise au point le plus bas du bassin, dans un puisard de {nf(CG['L'])} × {nf(CG['W'])} × {nf(VC.PIT['depth'])} m fermé par une cage inox perforée au ras du fond. Le puisard ne contient qu'une crépine au bout du tube A0 : rien d'électrique dans l'eau. Le tube A0 traverse le voile et monte dans le compartiment CT, au bout du mur de cascade, où la {PUMP_TXT} est posée au sec, juste au-dessus de l'eau ({nf(RV['z_in'])} pour une eau à {nf(LV['water'])}). Elle aspire l'eau à travers son panier préfiltre et la renvoie par le té vers le tube 1 (cascade, juste à côté) ou le tube 2 (jardin).")}</p>
  <p class="note">{ic("triangle-exclamation")}<span>{fr(f"Une pompe 230 V ne doit jamais être posée dans l'eau du bassin. Ici elle est hors de l'eau, dans un compartiment qui ne s'ouvre qu'avec une clé, et l'ouverture de la porte coupe la pompe : un contact de porte et un flotteur commandent son contacteur dans le boîtier AL, en 12 V. Le boîtier AL, à {nf(DIST_AL)} m du bassin, porte le différentiel 30 mA ; la pompe est reliée à la terre. En fin de vidange, la pompe aspire de {nf(R['lift_end'])} m : elle doit être auto-amorçante (≥ {nf(PM['self_prime'], 1)} m). Votre pompe de forage 220 V reste utile dans le puits du terrain. Conformité non vérifiée : un électricien qualifié doit valider ce concept.")}</span></p>
  <figure class="plan" id="fig-pit"><figcaption><span class="pl-n mono">VC-01</span><span class="pl-t">Puisard, cage et prise d'eau, vue rapprochée<small>écorché sans échelle ; cage représentée soulevée</small></span>
  <button type="button" class="zoom" aria-pressed="false" aria-label="Agrandir la vue du puisard">{ic("expand")}<span>Agrandir</span></button></figcaption>
  <div class="plan-scroll">{SC.pit_figure()}</div></figure>
  <ol class="callouts">{lis}</ol>
  <h3>{ic("toolbox")}La pompe : une pompe de piscine ordinaire, au sec</h3>
  <figure class="plan"><figcaption><span class="pl-n mono">VC-05</span><span class="pl-t">Pompe de piscine auto-amorçante {nf(PM['cv'], 1)} CV, 230 V<small>élévation ; cotes et détails sur VC-05</small></span></figcaption>
  <div class="plan-scroll">{SC.pump_figure()}</div></figure>
  <h3>{ic("faucet-drip")}Les deux tubes</h3>
  <figure class="plan"><div class="plan-scroll">{SC.principle_figure()}</div></figure>
  {tbl(("Usage", "V1 (tube 1)", "V2 (tube 2)", "L'eau va vers", "Débit"), pos, num=(4,))}
  <p class="mute small">{fr(f"V2 reste fermée hors vidange : la sortie du puits perdu est plus basse que l'eau du bassin, le tube 2 se viderait seul par gravité. Le bassin se vide entièrement par le tube 2 en {nf(R['drain_h'], 1)} h : la crépine est au point le plus bas et la pompe auto-amorçante aspire jusqu'au fond du puisard.")}</p>
</section>'''


def loss_table(key, title, q):
    rows, tot = R[key]
    trs = "".join(f"<tr><td>{esc(n)}</td><td class='num'>{nf(v)}</td></tr>" for n, v in rows)
    return (f'<div class="loss"><h4>{esc(title)} <span class="mono">{nf(q, 0)}{NB}m³/h</span></h4><div class="tbl"><table><tbody>{trs}'
            f'<tr class="vol-tot"><th>HMT</th><td class="num">{nf(tot)}{NB}mCE</td></tr></tbody></table></div></div>')


def sec_calc():
    data = [
        ("Volume d'eau", f"{hu(Q['water_vol']).replace('.', ',')} m³"),
        ("Débit vers la cascade", f"{nf(VC.Q_C, 0)} m³/h : tout le volume passe par la cascade en {hm(Q['water_vol'] / VC.Q_C)}"),
        ("Cage du puisard", f"{nf(CG['L'])} × {nf(CG['W'])} m, {CG['open_ratio'] * 100:.0f} % de vide : {nf(R['cage_open'], 3)} m² de passage, {nf(R['v_cage'], 4)} m/s au travers (limite usuelle 0,5 m/s)"),
        ("Cage non obstruable par un corps", f"plus grande que 457 × 584 mm (gabarit d'une personne couchée) : {'oui' if R['unblockable'] else 'non'}"),
        ("Vitesses dans les tubes", f"A0 (aspiration) et tube 1 Ø63 : {nf(R['v_a0'])} m/s (aspiration ≤ 1,5 m/s) ; tube 2 Ø50 : {nf(R['v_t2'])} m/s"),
        ("Hauteur d'aspiration", f"{nf(R['lift_full'])} m bassin plein, {nf(R['lift_end'])} m en fin de vidange, pertes comprises : sous l'amorçage de la pompe ({nf(PM['self_prime'], 1)} m)"),
        ("NPSH disponible", f"{nf(R['npsh_a'])} m en fin de vidange, pour 2 à 3 m demandés par une pompe de piscine à ce débit : pas de cavitation"),
        ("Lame d'eau 600 × 6 mm", f"{nf(R['slot_q_per_m'])} L/s par mètre (minimum usuel {nf(B.SHEET_MIN, 1)} L/s/m) : lame continue {'oui' if R['sheet_ok'] else 'non'}"),
        ("Pompe retenue", f"{PUMP_TXT} ; demande {nf(VC.Q_C, 0)} m³/h à {PM['head']} mCE et {nf(VC.Q_GARDEN, 0)} m³/h à {PM['head_2']} mCE, largement couverte par sa courbe ({nf(VC.Q_C, 0)} m³/h à {nf(PM['h_at_qc'], 0)} mCE environ)"),
        ("Puissance", f"hydraulique utile {n0(R['p_hyd'])} W ; absorbée environ {n0(R['p1'])} W en cascade (rendement {nf(PM['eta'])}, hypothèse), {n0(R['p1_max'])} W au plus"),
        ("Courant et câble", f"{nf(R['i_pump'], 1)} A au plus sous {nf(VC.U_PUMP, 0)} V ; câble 3G2,5 de {nf(L['pwr'], 1)} m depuis AL, disjoncteur 10 A, relais thermique réglé sur l'intensité de la plaque"),
        ("Vidange complète par le tube 2", f"{nf(R['drain_h'], 1)} h à {nf(VC.Q_GARDEN, 0)} m³/h"),
    ]
    losses = loss_table("tdh_1", "Tube 1 - cascade", VC.Q_C) + loss_table("tdh_2", "Tube 2 - bassin plein", VC.Q_GARDEN) + loss_table("tdh_2_end", "Tube 2 - fin de vidange", VC.Q_GARDEN)
    return f'''<section class="blk" id="calc">
  <h2><span class="sn">05</span>Calculs hydrauliques et électriques</h2>
  <p class="lead">{fr("Pertes de charge calculées par Hazen-Williams (PVC, C = 150) et coefficients de singularités, sur les longueurs mesurées sur les plans. La hauteur d'aspiration est comptée depuis le niveau de l'eau, puis depuis le fond du puisard en fin de vidange.")}</p>
  {tbl(("Grandeur", "Valeur"), data)}
  <div class="losses">{losses}</div>
</section>'''


def sec_budget():
    rows = [(f"Lot {c}", f_, n0(v)) for c, f_, v in BD["rows"]]
    rows += [("", "Total HT", n0(BD["total"])), ("", "TVA 20 %", n0(BD["tva"])), ("", "Total TTC", n0(BD["ttc"]))]
    shell = sum(v for c, _, v in BD["rows"] if c in "123")
    opts = [(o[0], build.decfr(o[1]), n0(o[4] * o[5])) for o in BD["opts"]]
    gap = BD["gap"]
    return f'''<section class="blk" id="budget">
  <h2><span class="sn">06</span>Budget : {n0(BD["total"])} MAD HT pour un objectif de {n0(BD["target"])}</h2>
  <p class="lead">{fr("Le budget compte la piscine, la pompe et ses deux tubes, la cascade, l'électricité et la mise en eau. Les abords et les jardins de l'indice E passent en phase 2. Les prix unitaires sont ceux d'un entrepreneur local de la région de Tanger ; les quantités de béton et d'acier restent celles du calcul.")}</p>
  {tbl(("Lot", "Ouvrage", "MAD HT"), rows, num=(2,))}
  <p class="note">{ic("scale-balanced")}<span>{fr(f"Le bassin de 10 × 5 m est gardé : le terrassement, le béton armé et l'étanchéité (lots 1 à 3) font {money(round(shell))} MAD HT à eux seuls, et la pompe, les tubes, la cascade et l'électricité {money(round(BD['rows'][3][2] + BD['rows'][4][2]))} MAD HT. Le total dépasse l'objectif de {money(round(gap))} MAD HT. Pour descendre à 120 000 MAD HT, il faudrait réduire le bassin à 9 × 4,5 m (environ 122 500 MAD HT), et non toucher à l'acier ou au béton sans l'avis du BET.")}</span></p>
  <p class="mute small">{fr(f"Pas de filtre ni d'eau de lavage : l'exploitation ne compte que l'électricité de la pompe 230 V, environ {n0(BD['energy'])} kWh soit {n0(BD['ops'])} MAD par an pour {BD['hours']} h de marche. Le remplissage se fait avec l'eau de votre puits. Prix à confirmer par le devis de l'entreprise.")}</p>
  <h3>{ic("circle-plus")}Options, non comprises dans le total</h3>
  {tbl(("Art.", "Option", "MAD HT"), opts, num=(2,))}
</section>'''


def sec_equipment():
    rows = [
        ("Local technique 2,40 × 2,00", "supprimé", "la pompe tient dans le compartiment CT du mur de cascade", "-"),
        ("Filtre à sable + vanne 6 voies", "supprimé", "à votre demande : pas de filtre (option sur le tube 1)", "-"),
        ("Skimmers SK1-SK2", "supprimés", "à votre demande (option : 2 skimmers raccordés au puisard)", "épuisette chaque jour"),
        ("Bondes de fond, prise balai, buses R1-R4", "supprimées", "remplacées par le puisard et la cascade", "-"),
        ("Mosaïque pâte de verre", "remplacée", "époxy clair 2 couches + frise de zellige à la ligne d'eau (budget)", "nouvelle couche d'époxy tous les 5 à 7 ans"),
        ("Abords et jardins (plage, gazon, haie...)", "reportés", "phase 2, en option : hors budget de la piscine", "-"),
        ("Pompe 230 V", "conservée, déplacée", f"pompe de piscine auto-amorçante {nf(PM['cv'], 1)} CV au sec dans le compartiment CT", "vider le panier préfiltre chaque semaine"),
        ("Projecteurs P1-P3, échelle", "conservés", "inchangés ; transformateur 12 V dans AL", "joint de lampe à chaque ouverture"),
        ("Puisard + cage inox + crépine A0", "ajoutés", "prise d'eau au point bas, sans risque de coincement", "brosser la cage chaque semaine"),
        ("Compartiment CT (pompe, VA, té, V1, V2)", "ajouté", "dans le mur de cascade, fermé à clé : la porte ouverte coupe la pompe", "manœuvrer les vannes chaque mois"),
        ("Cascade + lame inox", "ajoutée", "retour de l'eau au bassin (tube 1)", "détartrer la lame 2 fois par an"),
        ("Tube 2 vers le verger", "ajouté", "vidange et arrosage", "contrôle du chlore avant chaque vidange"),
        ("Boîtier AL sur poteau", "ajouté", "le seul tableau : DDR 30 mA, KM1, horloge, 12 V", "test du DDR chaque mois"),
    ]
    return f'''<section class="blk" id="equip">
  <h2><span class="sn">07</span>Équipements supprimés, conservés et ajoutés</h2>
  {tbl(("Équipement", "Statut", "Pourquoi", "Entretien"), rows)}
  <p class="mute small">{fr("La nomenclature complète (quantités, spécifications, emplacements, coûts, entretien sans filtre) est sur la planche VC-08.")}</p>
</section>'''


def sec_points():
    lay = [("Membrane ciment flexible 2 couches", "étanchéité du bassin", "faces mouillées, puisard, face de la cascade"),
           ("Enduit hydrofuge", "support régulier", "sous la membrane"),
           ("Béton B25 + hydrofuge", "structure, non considérée comme étanche", "radier, voiles, caisson du puisard"),
           ("Époxy 2 couches + frise de zellige", "finition, n'étanche pas", "sur la membrane"),
           ("Joints hydrogonflants, fourreaux à collerette", "continuité", "reprises de bétonnage et traversées")]
    rej = [("Chlore libre", "< 0,1 mg/L", "arrêter le chlore 5 à 7 jours, ou neutraliser"),
           ("pH", "6,5 à 8,5", "corriger avant le rejet"),
           ("Sel, algicide, floculant, cuivre", "aucun", "puits perdu ou évacuation autorisée"),
           ("Débit", f"≤ {nf(VC.Q_GARDEN, 0)} m³/h, V2 réglée", "arrêter dès qu'une flaque se forme"),
           ("Destination", "verger NO / NE seulement", "jamais vers le chemin ni les voisins")]
    el = "".join(f"<li><b>{esc(a)}.</b> {esc(b)}</li>" for a, b in build.ELEC)
    care = [("Chaque jour", "épuisette sur la surface ; cascade en marche à l'horloge, quelques heures par jour"),
            ("Chaque semaine", "vider le panier préfiltre de la pompe ; brosser la cage et les parois ; chlore libre 1 à 3 mg/L, pH 7,2 à 7,6"),
            ("Chaque mois", "manœuvrer VA, V1 et V2 ; tester le DDR du boîtier AL ; vérifier que la porte ouverte arrête la pompe"),
            ("Eau trouble", "chlore choc ; si elle ne s'éclaircit pas, vidange par le tube 2 et remplissage"),
            ("Chaque année", "couper AL (I0 cadenassé), déposer la cage, rincer la crépine du tube A0 ; contrôler le joint du couvercle du préfiltre")]
    return f'''<section class="blk" id="points">
  <h2><span class="sn">08</span>Étanchéité, électricité, vidange et entretien</h2>
  <h3>{ic("water")}Quelle couche étanche</h3>
  {tbl(("Couche", "Rôle", "Où"), lay)}
  <div class="two">
    <div class="spec"><h3>{ic("bolt")}Concept de sécurité électrique</h3><ul>{el}</ul>
      <p class="note">{ic("triangle-exclamation")}<span>{fr("Conformité non vérifiée. Ce concept reprend les principes de la NF C 15-100 section 702 et de la CEI 60364-7-702 ; un électricien qualifié doit le valider avec les fiches des matériels achetés, puis réceptionner l'installation.")}</span></p></div>
    <div class="spec"><h3>{ic("seedling")}Vidange vers le jardin (tube 2)</h3>
      {tbl(("Paramètre", "Seuil", "Sinon"), rej)}
      <ul>
        <li>{fr("V2 reste fermée hors vidange : la sortie du tube 2 est plus basse que l'eau, le bassin se viderait seul par gravité.")}</li>
        <li>{fr("Vidange totale seulement de mai à octobre : un bassin vide en saison des pluies peut se soulever (voir PL-05).")}</li>
      </ul></div>
  </div>
  <h3>{ic("droplet")}Sans filtre : l'entretien à prévoir</h3>
  {tbl(("Quand", "Quoi"), care)}
</section>'''


EXTRA_CSS = """
.plan-scroll .sheet.iso,.plan-scroll .sheet.conn{min-width:0}
.plan.big .plan-scroll .sheet.iso{min-width:1150px}
.callouts{margin:0;padding-left:2.2em;columns:2 260px;column-gap:28px;font-size:14px}
.callouts li{break-inside:avoid;padding:2px 0}
.flow{display:grid;gap:10px;border:1px solid var(--rule);background:var(--panel);padding:14px 16px}
.flow-l{font:600 11.5px/1 var(--f-mono);letter-spacing:.08em;text-transform:uppercase;color:var(--ink-2)} .flow-l.red{color:var(--accent)}
.chips{display:grid;grid-template-columns:repeat(auto-fit,minmax(112px,1fr));gap:8px}
.chip{border:1px solid var(--ink);background:var(--sheet);padding:8px 10px;display:grid;gap:2px;min-width:0}
.chip b{font:700 12.5px/1.25 var(--f-disp)} .chip span{font-size:12.5px;color:var(--ink-2)}
.chip.new{border-color:var(--accent)} .chip.new b{color:var(--accent)}
.flow-a{font-size:20px;color:var(--accent);margin:0} .flow-k{font:800 17px/1.3 var(--f-disp);color:var(--accent);display:flex;gap:8px;align-items:center}
.losses{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px}
.loss{display:grid;gap:6px;min-width:0} .loss h4{margin:0;font:700 14px/1.3 var(--f-disp);display:flex;justify-content:space-between;gap:8px}
.loss td{font-size:13px}
"""


def page_c(objs):
    html_ = build.page(objs)

    def rep(a, b, n=1):
        nonlocal html_
        assert html_.count(a) == n, (a[:80], html_.count(a))
        html_ = html_.replace(a, b)
    rep("<title>Piscine et jardins Gharsa Foquiya</title>", "<title>Piscine, pompe et deux tubes</title>")
    rep(f"Dossier d'exécution de la piscine et des jardins, Douar Ghanem, Tanger-Assilah - AbodyStudio Limited, v{VERSION}",
        f"Variante C de la piscine (pompe au compartiment CT, deux tubes), Douar Ghanem, Tanger-Assilah - AbodyStudio Limited, v{VERSION}")
    rep("<h1>Piscine et jardins, terrain Gharsa Foquiya</h1>", "<h1>Piscine : une pompe, deux tubes, terrain Gharsa Foquiya</h1>")
    rep(f"Dossier d'exécution - indice {INDICE} - v{VERSION}</p>", f"Variante C - indice {INDICE} - v{VERSION}</p>")
    lead_old = fr("Bassin en béton armé de 10 × 5 m, implanté à 5,00 m devant la villa existante et centré sur sa façade de 12 m, avec l'aménagement des jardins autour. Plans établis selon l'usage marocain : cartouche, cotes en mètres, niveaux rapportés au ±0,00 du sol fini du rez-de-chaussée.")
    rep(lead_old, fr("Même bassin que l'indice E (v1.3.1) : 10 × 5 m, 5,00 m devant la villa, mêmes niveaux, même profil, même structure. Votre schéma remplace tout le reste : ni local technique, ni filtre, ni skimmer. Une pompe de piscine 230 V au sec dans le compartiment CT fermé à clé, l'eau prise au point le plus bas sous une cage, un tube vers le jardin et un tube vers la cascade."))
    rep(fr("Villa existante avec l'escalier extérieur côté allée et l'ancien coffret de filtration. Le nouveau local technique se place côté NO."),
        fr("Villa existante avec l'escalier extérieur côté allée et l'ancien coffret de filtration. Dans cette variante, aucun local technique : la pompe est dans un petit compartiment fermé à clé au bout du mur de cascade."))
    rep(fr("Six planches A3. En rouge : constructions neuves ; hachuré gris : villa existante ; tirets jaunes : piscine Intex à déposer. Touchez « Agrandir » pour lire une planche en pleine taille. Les mêmes planches sont dans le zip en fichiers SVG, imprimables en A3 à 100 % aux échelles indiquées."),
        fr("Onze planches A3 : VC-01 à VC-08 pour la variante C, puis PL-01, PL-02 et PL-05 mis à jour. En rouge : ouvrages neufs. Touchez « Agrandir » pour lire une planche en pleine taille. Les mêmes planches sont dans le zip en fichiers SVG, imprimables en A3 à 100 % aux échelles indiquées."))
    fit_at = html_.index('<section class="blk" id="plans">')
    html_ = html_[:fit_at] + sec_principle() + sec_pump() + html_[fit_at:]
    plans_end = html_.index('<section class="blk" id="spec">')
    html_ = html_[:plans_end] + sec_calc() + sec_budget() + sec_equipment() + sec_points() + html_[plans_end:]
    count = iter(range(1, 100))
    html_ = re.sub(r'(<section class="blk" id="[a-z0-9]+">\s*<h2><span class="sn">)\d+(</span>)', lambda m: f"{m.group(1)}{next(count):02d}{m.group(2)}", html_)
    rep('  <li><a href="#plans">Plans</a></li>', '  <li><a href="#principe">Principe : une pompe, deux tubes</a></li>\n  <li><a href="#pompe">Prise d’eau et pompe</a></li>\n  <li><a href="#plans">Plans</a></li>')
    rep('  <li><a href="#spec">Descriptif technique</a></li>',
        '  <li><a href="#calc">Calculs</a></li>\n  <li><a href="#budget">Budget</a></li>\n  <li><a href="#equip">Équipements</a></li>\n'
        '  <li><a href="#points">Étanchéité, électricité, entretien</a></li>\n  <li><a href="#spec">Descriptif technique</a></li>')
    rep(fr("Deux bondes de fond anti-vortex, margelles et plage antidérapantes, marquage des profondeurs et « Plongeon interdit » (1,80 m ne suffit pas pour plonger)."),
        fr(f"Cage inox de {nf(CG['L'])} × {nf(CG['W'])} m vissée au ras du fond sur le puisard : plus grande qu'un corps, elle ne peut pas retenir une personne. Margelles et plage antidérapantes, marquage des profondeurs et « Plongeon interdit » (1,80 m ne suffit pas pour plonger, la cascade n'est pas un plongeoir)."))
    rep(fr("Gardez les poules clôturées à au moins 8 m de l'eau, et les produits chimiques dans un coffre fermé à clé dans le local technique."),
        fr("Gardez les poules clôturées à au moins 8 m de l'eau. Produits chimiques dans un coffre fermé à clé dans la villa ou la remise. Le boîtier AL et le compartiment CT restent fermés à clé ; la porte ouverte arrête la pompe."))
    rep(fr("Contre-lavage quand le manomètre monte de 0,3 à 0,5 bar au-dessus de la pression du filtre propre. Sable à changer tous les 5 à 6 ans."),
        fr("Pas de filtre : épuisette chaque jour, panier préfiltre et brosse sur la cage chaque semaine. Si l'eau se trouble malgré le chlore, vidange par le tube 2 et remplissage, ou ajout du filtre sur le tube 1 (option)."))
    rep(fr("pH 7,2 à 7,6. Chlore libre 1 à 3 mg/L, ou sel 4 g/L avec électrolyseur. TAC 80 à 120 mg/L."),
        fr("pH 7,2 à 7,6. Chlore libre 1 à 3 mg/L. TAC 80 à 120 mg/L. Pas d'électrolyseur au sel : l'eau doit pouvoir aller au verger. La cascade fait monter le pH : contrôlez-le plus souvent quand elle tourne."))
    rep(fr("Ce dossier est un plan d'exécution de principe. Le béton armé est prédimensionné selon les règles BAEL 91 mod. 99 ; le RPS 2000 (version 2011) reste à appliquer. Un bureau d'études agréé (BET) doit vérifier et viser le radier, les voiles et le local technique avant le démarrage, et un électricien qualifié doit réceptionner l'installation."),
        fr("Ce dossier est un plan d'exécution de principe. Le béton armé est prédimensionné selon les règles BAEL 91 mod. 99 ; le RPS 2000 (version 2011) reste à appliquer. Un bureau d'études agréé (BET) doit vérifier et viser le radier, les voiles et le puisard avant le démarrage. Le concept électrique n'est pas vérifié pour la conformité : un électricien qualifié doit le valider puis réceptionner l'installation."))
    rep(fr("Durée de filtration en été : température de l'eau ÷ 2, en heures ; 2 à 4 h par jour en hiver (hivernage actif)."),
        fr("Cascade à l'horloge : quelques heures par jour en été pour brasser l'eau et répartir le chlore, 1 à 2 h par jour en hiver."))
    rep(fr("Chaque semaine : vider les paniers, brosser la ligne d'eau, passer le balai, analyser l'eau."),
        fr("Chaque semaine : vider le panier préfiltre, brosser la cage du puisard, la ligne d'eau et les parois, analyser l'eau."))
    html_ = html_.replace("@media (prefers-reduced-motion:reduce)", EXTRA_CSS + "@media (prefers-reduced-motion:reduce)", 1)
    return html_


FINISH_FIX = [("mosaïque pâte de verre 25 × 25", "époxy + frise de zellige"),
              ("membrane ciment flexible 2 couches + mosaïque 25×25 (colle C2TE S1, joint époxy)", "membrane ciment flexible 2 couches + époxy 2 couches (frise de zellige à la ligne d'eau)"),
              ("+ mosaïque 25×25", "+ époxy (frise de zellige)")]


def main():
    objs = [f() for f in SC.SHEET_FUNCS]
    for o in objs:                       # PL sheets of indice E: the finish is now epoxy + zellige frieze
        o.o = [x for x in o.o]
        for a, b in FINISH_FIX:
            o.o = [x.replace(a, b) for x in o.o]
    dist = os.path.join(ROOT, "dist", f"v{VERSION}")
    if os.path.isdir(dist):
        shutil.rmtree(dist)
    os.makedirs(os.path.join(dist, "img"))
    os.makedirs(os.path.join(dist, "plans-svg"))
    SH.SVG_CSS = build.SVG_CSS
    body = page_c(objs)
    with open(os.path.join(dist, "index.body.html"), "w") as fh:
        fh.write(body)
    with open(os.path.join(dist, "index.html"), "w") as fh:
        fh.write('<!doctype html>\n<html lang="fr"><head><meta charset="utf-8">'
                 '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
                 f'<meta name="author" content="{AUTHOR["name"]}"></head><body>\n' + body + "\n</body></html>\n")
    for f in os.listdir(os.path.join(ROOT, "assets", "photos")):
        shutil.copy(os.path.join(ROOT, "assets", "photos", f), os.path.join(dist, "img", f))
    gdir = os.path.join(ROOT, "assets", "gallery")
    for f in sorted(os.listdir(gdir)) if os.path.isdir(gdir) else []:
        if f.lower().rsplit(".", 1)[-1] in ("png", "jpg", "jpeg", "webp"):
            shutil.copy(os.path.join(gdir, f), os.path.join(dist, "img", f))
    fonts = ('<style>@import url("https://fonts.googleapis.com/css2?family=Archivo+Narrow:wght@400;600;700'
             '&amp;family=Cairo:wght@600&amp;display=swap");</style>')
    for (num, fr_, en, sc), o in zip(SH.SHEETS, objs):
        svg = o.svg(o.title, standalone=True).replace("<style>", "<style>" + build.LIGHT_SVG_VARS).replace("<defs>", fonts + "<defs>", 1)
        slug = unicodedata.normalize("NFKD", fr_.split(" - ")[0].split(" : ")[0]).encode("ascii", "ignore").decode()
        name = f"{num}_{slug.replace(',', '').replace(' ', '-').replace(chr(39), '')}.svg"
        with open(os.path.join(dist, "plans-svg", name), "w") as fh:
            fh.write('<?xml version="1.0" encoding="UTF-8"?>\n' + svg)
    readme = f"""Gharsa Foquiya - Piscine - Variante C : une pompe au compartiment CT, deux tubes
Version {VERSION} (indice {INDICE}) - {DATE}
Même bassin que l'indice E (v1.3.1). Ni local technique, ni filtre, ni skimmer : une pompe de piscine 230 V
au sec dans le compartiment CT fermé à clé, l'eau prise au puisard sous une cage inox, le tube 2 vers le jardin,
le tube 1 vers la cascade.
Conception : {AUTHOR['name']} - {AUTHOR['url']} - {AUTHOR['email']} - WhatsApp {AUTHOR['whatsapp']}
Exécution : {CONTRACTOR['name']} - {CONTRACTOR['form']} - RC {CONTRACTOR['rc']} {CONTRACTOR['tribunal']} - ICE {CONTRACTOR['ice']}
            {CONTRACTOR['address']} - Tél. {CONTRACTOR['phones']} - {CONTRACTOR['emails']}

index.html        Dossier : principe, prise d'eau et pompe, plans, calculs, comparaison E / B / C, équipements,
                  étanchéité, électricité, entretien, descriptif, phasage, devis, planning, lexique
plans-svg/        Planches VC-01 à VC-08, PL-01, PL-02, PL-05 (format A3, imprimer à 100 %)
img/              Photos du site + cover.png et image1.png, image2.png... (galerie) :
                  déposez-les dans img/, ils s'affichent automatiquement à l'ouverture de index.html

Ouvrir index.html dans un navigateur (connexion internet pour les polices).
Aucune pompe ni câble 230 V dans l'eau : la pompe est au sec, la porte du compartiment CT ouverte la coupe.
Sans filtre, l'eau se trouble plus vite : options possibles (filtre sur le tube 1, robot sans fil).
Concept électrique non vérifié pour la conformité : à valider par un électricien qualifié.
"""
    with open(os.path.join(dist, "LISEZMOI.txt"), "w") as fh:
        fh.write(readme)
    rel = os.path.join(os.path.dirname(ROOT), "releases")
    os.makedirs(rel, exist_ok=True)
    zpath = os.path.join(rel, ZIP_NAME)
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for dp, dn, fn in os.walk(dist):
            for f in sorted(fn):
                if f == "index.body.html":
                    continue
                p = os.path.join(dp, f)
                z.write(p, os.path.join(f"Piscine-Variante-C_v{VERSION}", os.path.relpath(p, dist)))
    print("built", dist, "zip", zpath, os.path.getsize(zpath))


if __name__ == "__main__":
    main()
