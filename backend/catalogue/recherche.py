import unicodedata

CHAMPS_RECHERCHABLES = ("nom", "reference_normative")


def normaliser(texte):
    """Forme de comparaison de la recherche du catalogue : sans accents, casse repliée (AB-005)."""
    decompose = unicodedata.normalize("NFKD", texte)
    sans_accents = "".join(c for c in decompose if not unicodedata.combining(c))
    return sans_accents.casefold()


def texte_recherche(abaque, champs=CHAMPS_RECHERCHABLES):
    """Valeur du champ `Abaque.recherche` ; accepte aussi un modèle historique de migration.

    Changer cette règle impose une migration qui recalcule le champ des abaques existants.
    Une migration passe `champs` en dur : son modèle historique n'a pas les champs ajoutés après elle.
    """
    # Le saut de ligne évite qu'un terme chevauche la fin du nom et le début de la norme.
    return normaliser("\n".join(getattr(abaque, champ) or "" for champ in champs))
