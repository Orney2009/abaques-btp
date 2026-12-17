import unicodedata


def normaliser(texte):
    """Forme de comparaison de la recherche du catalogue : sans accents, casse repliée (AB-004)."""
    decompose = unicodedata.normalize("NFKD", texte)
    sans_accents = "".join(c for c in decompose if not unicodedata.combining(c))
    return sans_accents.casefold()
