"""Modèle économique et statistique de CallGuard (bibliothèque standard uniquement).

    python Modele/modele_economique.py        # depuis Report/

Toutes les hypothèses sont en tête de fichier. Le script réécrit Metadata/Figures.tex (macros LaTeX utilisées dans le
rapport) et affiche les mêmes valeurs : changer une hypothèse ici puis recompiler met le rapport à jour.
Les phrases qui interprètent un résultat (« ne s'amortit pas », etc.) doivent alors être relues.
Origine : [D] donnée de l'entreprise, [M] mesurée sur le prototype le 25/12/2026, [H] hypothèse à valider.
"""
from math import sqrt
from pathlib import Path

# --- Volumes -------------------------------------------------------------------------------------------------------
APPELS_JOUR = 170_000          # [D]
DUREE_MOY_S = 133.07           # [M] 608 appels, base relue le 27/12/2026
OCTETS_S = 8_000               # [M] WAV téléphonique 8 kHz
JOURS_MOIS, JOURS_AN = 21, 250 # [H]
# --- Picking manuel ------------------------------------------------------------------------------------------------
AGENTS = 850                   # [H] 200 appels par agent et par jour
MANAGERS = 50                  # [H] 17 agents par manager
H_PICKING = 1.5                # [H] heures par manager et par jour
MIN_PAR_ECOUTE = 5.0           # [H] recherche, écoute (2 min 13), notation
COUT_H_MANAGER = 18.0          # [H] TND, 2 500 brut x 1,25 / 173,33 h
H_UTILES_ETP = 7.0             # [H]
# --- Cible ---------------------------------------------------------------------------------------------------------
AUDITS_IA_JOUR = 5_000         # [H] échantillon stratifié par le risque
H_REVUE = 1.0                  # [H] heures par manager et par jour
MIN_PAR_REVUE = 2.5            # [H] extrait, transcription, décision
# --- Qualifications erronées ---------------------------------------------------------------------------------------
PART_CONVERSATION = 0.25       # [H]
TAUX_ERREUR_COUTEUSE = 0.02    # [H] volontairement bas ; l'écart brut du pilote n'est PAS utilisé
MIX = (("rappel inutile", 0.70, 0.67), ("piste perdue ou refroidie", 0.25, 4.0), ("faux rendez-vous", 0.05, 10.0))  # [H]
# --- Coûts ---------------------------------------------------------------------------------------------------------
EQUIPE = (("Développement full-stack", 1.0, 4500), ("Données et parole", .5, 5000), ("Product Owner métier", .2, 4000),
          ("Qualité et ergonomie", .4, 3500), ("Référent données personnelles", .1, 4500))  # [H] part, TND/mois chargé
MOIS_PROJET = 12 / (52 / 12)
MATERIEL, FORMATION, JURIDIQUE, ALEAS = 25_000, 6_000, 8_000, 0.20                    # [H]
RUN = (("Maintenance évolutive", 27_000), ("Hébergement, énergie, sauvegarde", 6_000), ("API de modèles de langage", 6_000),
       ("Jeu de référence annoté", 14_400), ("Revue annuelle de conformité", 4_000))   # [H]
# --- Scénarios : part du temps libéré réellement réemployée, baisse des erreurs coûteuses, dérive du budget projet --
SCENARIOS = {"Prudent": (0.30, 0.05, 1.30), "Central": (0.60, 0.20, 1.00), "Favorable": (0.90, 0.35, 1.00)}
MONTEE_AN1, ACTUALISATION = 0.50, 0.10                                                 # [H]
# --- Capacité technique --------------------------------------------------------------------------------------------
PREP_S = 1.2                   # [M] médiane de asr.prepare
RTF_CPU_BANC, RTF_CPU_REEL = 0.30, 1.03  # [M] banc à 9 threads ; lot réel, diarisation et attentes comprises
VITESSE_GPU = 40               # [H] prudent, à mesurer sur la carte retenue
DIAR_S = 27.8                  # [M] moyenne de asr.diarize
JETONS_IN, JETONS_OUT = 2639, 108  # [M] par requête
USD_IN, USD_OUT, TND_USD = 0.10, 0.40, 3.1  # [H] USD par million de jetons
PAGES = {"Metadonnee": 1_000, "Audit": 17_500}  # octets par appel en base : [H], [M]

Z = 1.96
marge = lambda p, n: Z * sqrt(p * (1 - p) / n)
taille = lambda p, e: Z * Z * p * (1 - p) / e**2


def wilson(k, n):
    p = k / n
    c, h = p + Z * Z / 2 / n, Z * sqrt(p * (1 - p) / n + Z * Z / 4 / n / n)
    d = 1 + Z * Z / n
    return (c - h) / d, (c + h) / d


v = {}  # nom de macro -> (valeur, décimales)
ecoutes = MANAGERS * H_PICKING * 60 / MIN_PAR_ECOUTE
v["EcoutesJour"] = ecoutes, 0
v["HeuresPickingJour"] = MANAGERS * H_PICKING, 0
v["CouvManuelle"] = 100 * ecoutes / APPELS_JOUR, 2
v["CoutPickingAn"] = MANAGERS * H_PICKING * JOURS_AN * COUT_H_MANAGER, 0
v["HeuresAudioJour"] = APPELS_JOUR * DUREE_MOY_S / 3600, 0
v["EtpExhaustif"] = APPELS_JOUR * MIN_PAR_ECOUTE / 60 / H_UTILES_ETP, 0
v["CoutExhaustifAn"] = APPELS_JOUR * MIN_PAR_ECOUTE / 60 * COUT_H_MANAGER * JOURS_AN / 1e6, 1
v["MargeGlobale"] = 100 * marge(.2, ecoutes), 1
n_am = ecoutes * JOURS_MOIS / AGENTS
v["EcoutesAgentMois"] = n_am, 0
v["MargeAgent"] = 100 * marge(.2, round(n_am)), 1
v["TailleAgent"] = taille(.2, .05) + .5, 0
v["EcoutesNecessairesMois"] = round(taille(.2, .05) + .5) * AGENTS, 0
v["EcoutesDispoMois"] = ecoutes * JOURS_MOIS, 0
v["TailleReference"] = taille(.85, .035) + .5, 0
f = ecoutes / APPELS_JOUR
v["ProbaTroisErreurs"] = 100 * (1 - (1 - f) ** 3), 1
v["CouvIA"] = 100 * AUDITS_IA_JOUR / APPELS_JOUR, 1
v["FacteurCouv"] = AUDITS_IA_JOUR / ecoutes, 1
v["AuditsAgentMois"] = AUDITS_IA_JOUR * JOURS_MOIS / AGENTS, 0
v["MargeAgentIA"] = 100 * marge(.2, AUDITS_IA_JOUR * JOURS_MOIS / AGENTS), 1
v["RevuesJour"] = MANAGERS * H_REVUE * 60 / MIN_PAR_REVUE, 0
heures_lib = MANAGERS * (H_PICKING - H_REVUE) * JOURS_AN
v["HeuresLibereesAn"] = heures_lib, 0
v["ValeurTempsAn"] = heures_lib * COUT_H_MANAGER, 0
cout_u = round(sum(p * c for _, p, c in MIX), 1)
v["CoutUnitaireErreur"] = cout_u, 1
v["ErreursJour"] = APPELS_JOUR * PART_CONVERSATION * TAUX_ERREUR_COUTEUSE, 0
expo = APPELS_JOUR * PART_CONVERSATION * TAUX_ERREUR_COUTEUSE * cout_u * JOURS_AN
v["ExpositionAn"] = expo, 0
equipe = sum(p * c for _, p, c in EQUIPE) * MOIS_PROJET
capex = (equipe + MATERIEL + FORMATION + JURIDIQUE) * (1 + ALEAS)
v["CoutEquipe"], v["CoutAleas"], v["Capex"] = (equipe, 0), (capex - capex / (1 + ALEAS), 0), (capex, 0)
run = sum(c for _, c in RUN)
v["Run"] = run, 0
# coût unitaire et effet d'échelle (chapitre sur le service) ; l'investissement central est réparti sur trois ans
rev_an = MANAGERS * H_REVUE * JOURS_AN * COUT_H_MANAGER
total_cible = run + rev_an + capex / 3
v["CoutEcoute"] = COUT_H_MANAGER * MIN_PAR_ECOUTE / 60, 2
v["CoutRevue"] = COUT_H_MANAGER * MIN_PAR_REVUE / 60, 2
v["CoutRevuesAn"] = rev_an, 0
v["AmortAn"] = capex / 3, 0
v["CoutCibleAn"] = total_cible, 0
v["CoutControleCible"] = total_cible / (AUDITS_IA_JOUR * JOURS_AN), 2
v["FacteurCout"] = (COUT_H_MANAGER * MIN_PAR_ECOUTE / 60) / (total_cible / (AUDITS_IA_JOUR * JOURS_AN)), 0
v["HausseDecisions"] = 100 * (H_REVUE / MIN_PAR_REVUE / (H_PICKING / MIN_PAR_ECOUTE) - 1), 0
v["MoisJugerAvant"] = 246 / n_am, 0
v["MoisJugerApres"] = 246 / (AUDITS_IA_JOUR * JOURS_MOIS / AGENTS), 0
v["HeuresLibManager"] = heures_lib / MANAGERS, 0
v["HeuresLibAgent"] = heures_lib / AGENTS, 1
courbes = {}
for nom, (temps, erreurs, derive) in SCENARIOS.items():
    gain_t, gain_e, inv = heures_lib * COUT_H_MANAGER * temps, expo * erreurs, capex * derive
    gain = gain_t + gain_e
    flux = [gain * MONTEE_AN1 - run, gain - run, gain - run]
    cumul, c = [-inv], -inv
    for x in flux:
        c += x
        cumul.append(c)
    courbes[nom] = [round(x / 1000, 1) for x in cumul]
    van = -inv + sum(x / (1 + ACTUALISATION) ** (i + 1) for i, x in enumerate(flux))
    mois = 0
    if flux[1] > 0:  # flux constant à partir de l'année 2
        mois = 12 + 12 * -cumul[1] / flux[1]
    for cle, val in dict(GainTemps=gain_t, GainErreurs=gain_e, Gain=gain, Invest=inv, Net=gain - run, FluxUn=flux[0],
                         Cumul=cumul[-1], Van=van, Retour=mois,
                         Roi=100 * cumul[-1] / (inv + 3 * run)).items():
        v[nom + cle] = val, 0
# seuil : baisse des erreurs annulant le résultat annuel, puis la VAN à trois ans (temps réemployé du scénario central)
base = heures_lib * COUT_H_MANAGER * SCENARIOS["Central"][0]
a = [1 / (1 + ACTUALISATION) ** i for i in (1, 2, 3)]
v["SeuilExploitation"] = 100 * (run - base) / expo, 1
gain_req = (capex + run * sum(a)) / (MONTEE_AN1 * a[0] + a[1] + a[2])
v["SeuilVan"] = 100 * (gain_req - base) / expo, 1
# capacité
h_audio_ia = AUDITS_IA_JOUR * DUREE_MOY_S / 3600
v["HeuresAudioIA"] = h_audio_ia, 0
v["HeuresPrep"] = APPELS_JOUR * PREP_S / 3600, 0
v["CouloirsPrep"] = APPELS_JOUR * PREP_S / 3600 / 20 + .5, 0
v["HeuresCpuBanc"], v["HeuresCpuReel"] = (h_audio_ia * RTF_CPU_BANC, 0), (h_audio_ia * RTF_CPU_REEL, 0)
v["HeuresGpu"] = h_audio_ia / VITESSE_GPU, 1
v["HeuresGpuTout"] = APPELS_JOUR * DUREE_MOY_S / 3600 / VITESSE_GPU, 0
v["HeuresDiar"] = AUDITS_IA_JOUR * DIAR_S / 3600, 0
v["JetonsJour"] = AUDITS_IA_JOUR * (JETONS_IN + JETONS_OUT) / 1e6, 1
usd = AUDITS_IA_JOUR * (JETONS_IN * USD_IN + JETONS_OUT * USD_OUT) / 1e6
v["CoutLlmAn"] = usd * JOURS_AN * TND_USD, 0
v["AudioJourGo"] = APPELS_JOUR * DUREE_MOY_S * OCTETS_S / 1e9, 0
v["AudioIaJourGo"] = AUDITS_IA_JOUR * DUREE_MOY_S * OCTETS_S / 1e9, 1
v["BaseAnGo"] = ((APPELS_JOUR - AUDITS_IA_JOUR) * PAGES["Metadonnee"] + AUDITS_IA_JOUR * PAGES["Audit"]) * JOURS_AN / 1e9, 0
v["BaseAnToutGo"] = APPELS_JOUR * PAGES["Audit"] * JOURS_AN / 1e9, 0
v["GroqAppelsJour"] = 28800 * .9 / DUREE_MOY_S, 0
v["LlmGratuitJour"] = .9 * (3 * 400 + 250 + 50 + 1000 / 31), 0
bas, haut = wilson(84, 608)
v["PartRegles"], v["PartReglesBas"], v["PartReglesHaut"] = (100 * 84 / 608, 1), (100 * bas, 1), (100 * haut, 1)

if __name__ == "__main__":
    out = ["% Généré par Modele/modele_economique.py : ne pas modifier à la main."]
    for nom, (val, dec) in v.items():
        s = f"{val:.{dec}f}" if dec else str(int(val // 1 if nom in ("TailleAgent", "TailleReference", "CouloirsPrep") else round(val)))
        out.append(rf"\newcommand{{\V{nom}}}{{\num{{{s}}}}}")
        print(f"{nom:26s}{s}")
    for nom, c in courbes.items():
        pts = " ".join(f"({i},{y})" for i, y in enumerate(c))
        out.append(rf"\newcommand{{\Courbe{nom}}}{{{pts}}}")
        print(nom, c)
    dest = Path(__file__).resolve().parent.parent / "Metadata" / "Figures.tex"  # version anglaise ; Chiffres.tex reste figé avec la version française v2
    dest.write_text("\n".join(out) + "\n", encoding="utf-8")
