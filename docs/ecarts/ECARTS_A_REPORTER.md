# Registre des écarts à reporter — Abaques BTP

Changements à reporter dans les documents de référence (DTS, PRD…) à leur prochaine réédition. Une ligne ne se supprime jamais : son statut passe de « à reporter » à « reporté » avec la version du document réédité.

| N° | Date | Document et section | Ce qui change | Proposition de texte | Statut |
|---|---|---|---|---|---|
| 2 | 2026-12-17 | DTS § 5 (entité Abaque) et § 6.2 (`GET /abaques/?q=`) | `?q=` cherche dans `nom` et `reference_normative`, sans tenir compte des accents ni de la casse, via un champ dérivé `recherche` (AB-005) | § 5, `nom` : « Nom affiché ». Nouvelle ligne `recherche` : « TextField, dérivé, non exposé : nom et référence normative sans accents ni casse, recalculé à chaque enregistrement ; cible de `?q=` ». § 6.2 : « `?q=` : nom ou référence normative, insensible aux accents et à la casse » | à reporter |
| 3 | 2026-12-17 | PRD § Recherche et consultation, US-01 (critères d'acceptation) | La recherche porte aussi sur la référence normative, sans tenir compte des accents ni de la casse (AB-005) | « Recherche par nom, norme ou catégorie, insensible aux accents et à la casse » | à reporter |
| 4 | 2026-12-17 | DTS § 6.2 (`GET /abaques/?q=`) | Un `q` de plusieurs mots retient les abaques qui contiennent chacun des mots, dans le nom ou la norme, dans n'importe quel ordre (AB-006) | « `?q=` : un ou plusieurs mots, tous présents dans le nom ou la référence normative, insensible aux accents et à la casse » | à reporter |
