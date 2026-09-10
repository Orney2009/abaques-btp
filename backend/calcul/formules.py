"""Logique de calcul propre à chaque abaque de type `interpolation`
(DTS section 5.1 — "les abaques à formule/interpolation ... gardent leur
logique de calcul codée en Python côté backend ... non éditable en base,
pour éviter qu'une modification admin ne corrompe une formule normative").

⚠️ Les sources normatives ne sont pas encore fiabilisées par Orlando
(voir docs/Abaques-BTP-docs/Sources-Abaques-MVP.md, risque R2 du PRD).
Les formules ci-dessous sont des formules fermées standard et stables
(EC3 §6.3.1.2, Terzaghi classique Nq/Nc) — sans ambiguïté de source. En
revanche Nγ (Terzaghi) n'a pas de forme fermée unique : sa table de
référence (φ', Nγ) reste à saisir/valider par Orlando en admin, comme les
autres tableaux de référence purs (béton EC2, bois EN 338, profilés).
"""

import math

CALCULS = {}


class ValeurHorsPlage(Exception):
    """Paramètre d'entrée manquant, invalide, ou hors du domaine de validité du calcul."""


def enregistrer(slug):
    def decorateur(fonction):
        CALCULS[slug] = fonction
        return fonction

    return decorateur


def executer(abaque, parametres):
    """Dispatch générique appelé par CalculerView (DTS section 6.2, POST .../calculer/)."""
    if abaque.type_interaction == abaque.TypeInteraction.INTERPOLATION:
        fonction = CALCULS.get(abaque.slug_calcul)
        if fonction is None:
            raise ValeurHorsPlage("Aucune fonction de calcul n'est configurée pour cet abaque.")
        return fonction(abaque, parametres)

    if abaque.type_interaction == abaque.TypeInteraction.VALEUR_DERIVEE:
        return _lookup_par_cle(abaque, parametres)

    raise ValeurHorsPlage("Ce type d'abaque ne propose pas de calcul.")


def _lookup_par_cle(abaque, parametres):
    cle = parametres.get("cle")
    if not cle:
        raise ValeurHorsPlage("Le paramètre cle est requis.")
    donnee = abaque.donnees.filter(cle=cle).first()
    if donnee is None:
        raise ValeurHorsPlage(f"Aucune donnée de référence trouvée pour la clé {cle!r}.")
    return {"parametres": {"cle": cle}, "resultat": donnee.valeurs, "courbe": None}


def _nombre(parametres, nom, description):
    valeur = parametres.get(nom)
    if valeur is None:
        raise ValeurHorsPlage(f"Le paramètre {nom} ({description}) est requis.")
    try:
        return float(valeur)
    except (TypeError, ValueError):
        raise ValeurHorsPlage(f"{nom} ({description}) doit être un nombre.")


# --- Terzaghi — facteurs de portance (Sources-Abaques-MVP.md section 6) ---


def _nq_nc(phi_deg):
    if not (0 <= phi_deg < 90):
        raise ValeurHorsPlage("φ' doit être compris entre 0° et 90° (exclu).")
    phi = math.radians(phi_deg)
    nq = math.exp(math.pi * math.tan(phi)) * math.tan(math.pi / 4 + phi / 2) ** 2
    nc = (2 + math.pi) if phi_deg == 0 else (nq - 1) / math.tan(phi)
    return nq, nc


def _n_gamma(phi_deg, table):
    """Interpolation linéaire sur la table (φ', Nγ) saisie en admin —
    Terzaghi n'a pas de formule fermée universellement admise pour Nγ
    (valeurs d'origine graphiques/numériques), contrairement à Nq et Nc."""
    if not table:
        raise ValeurHorsPlage("Aucune donnée de référence Nγ n'a été saisie pour cet abaque.")

    points = sorted(table, key=lambda p: p["phi"])
    phis = [p["phi"] for p in points]

    if phi_deg < phis[0] or phi_deg > phis[-1]:
        raise ValeurHorsPlage(f"φ' = {phi_deg}° est hors de la plage de la table ({phis[0]}° à {phis[-1]}°).")

    for i in range(len(points) - 1):
        phi_bas, phi_haut = phis[i], phis[i + 1]
        if phi_bas <= phi_deg <= phi_haut:
            if phi_haut == phi_bas:
                return points[i]["n_gamma"]
            ratio = (phi_deg - phi_bas) / (phi_haut - phi_bas)
            return points[i]["n_gamma"] + ratio * (points[i + 1]["n_gamma"] - points[i]["n_gamma"])

    return points[-1]["n_gamma"]


@enregistrer("terzaghi")
def terzaghi(abaque, parametres):
    phi_deg = _nombre(parametres, "phi", "angle de frottement interne φ', en degrés")

    table = [donnee.valeurs for donnee in abaque.donnees.all()]
    nq, nc = _nq_nc(phi_deg)
    n_gamma = _n_gamma(phi_deg, table)

    phis_table = sorted(p["phi"] for p in table)
    courbe = []
    for i in range(21):
        phi_i = phis_table[0] + (phis_table[-1] - phis_table[0]) * i / 20
        nq_i, nc_i = _nq_nc(phi_i)
        courbe.append({
            "phi": round(phi_i, 2),
            "nq": nq_i,
            "nc": nc_i,
            "n_gamma": _n_gamma(phi_i, table),
        })

    return {
        "parametres": {"phi": phi_deg},
        "resultat": {"nq": nq, "nc": nc, "n_gamma": n_gamma},
        "courbe": courbe,
    }


# --- Flambement EC3 — coefficient de réduction χ (NF EN 1993-1-1 §6.3.1.2) ---

ALPHA_PAR_COURBE = {
    "a0": 0.13,
    "a": 0.21,
    "b": 0.34,
    "c": 0.49,
    "d": 0.76,
}


def _chi(lambda_barre, courbe):
    alpha = ALPHA_PAR_COURBE[courbe]
    phi = 0.5 * (1 + alpha * (lambda_barre - 0.2) + lambda_barre**2)
    return min(1 / (phi + math.sqrt(max(phi**2 - lambda_barre**2, 0))), 1.0)


@enregistrer("flambement_ec3")
def flambement_ec3(abaque, parametres):
    lambda_barre = _nombre(parametres, "lambda_barre", "élancement réduit λ̄")
    if lambda_barre <= 0:
        raise ValeurHorsPlage("lambda_barre doit être strictement positif.")

    courbe = parametres.get("courbe")
    if courbe not in ALPHA_PAR_COURBE:
        raise ValeurHorsPlage(f"Courbe de flambement inconnue : {courbe!r}. Attendu : {', '.join(ALPHA_PAR_COURBE)}.")

    chi = _chi(lambda_barre, courbe)

    lambda_max = max(lambda_barre * 1.2, 2.0)
    courbe_points = [
        {"lambda_barre": round(l, 3), "chi": _chi(l, courbe)}
        for l in (0.2 + (lambda_max - 0.2) * i / 40 for i in range(41))
    ]

    return {
        "parametres": {"lambda_barre": lambda_barre, "courbe": courbe},
        "resultat": {"chi": chi, "alpha": ALPHA_PAR_COURBE[courbe]},
        "courbe": courbe_points,
    }
