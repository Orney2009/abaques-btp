# AB-006 : recherche à plusieurs mots

- Date : 2026-12-17
- Ticket : #40
- Branche : fix/search-accents
- Réf. DTS : § 6.2 (`GET /abaques/?q=`)
- Type : Lacune
- Niveau : N2
- Statut : Clos
- Déclencheur : aucun

## Contexte
`?q=` cherche le terme normalisé comme une seule sous-chaîne (AB-005). L'exemple affiché sur l'accueil, « classe de béton » (`frontend/src/views/AccueilView.vue`), ne trouve donc pas « Classes de béton EC2 », et « béton 1992 » ne trouve rien parce que les mots viennent du nom et de la norme. La DTS ne dit pas comment traiter plusieurs mots. Relevé par la revue de la branche (constat R-01).

## Options
**A.** Garder la sous-chaîne unique. Conséquences : aucun code ; les exemples de l'accueil restent sans résultat, à corriger côté frontend.
**B.** Découper `q` en mots et exiger que chacun apparaisse (ET), dans le nom ou la norme, dans n'importe quel ordre. Conséquences : quelques lignes dans le filtre, deux tests ; « classe de béton », « béton 1992 » et « EC2 classes » trouvent l'abaque.

## Recommandation
B : c'est ce qu'un étudiant tape, et le résultat reste restrictif (ET) sur un catalogue de quelques dizaines d'abaques.

## Décision
Option B, retenue par Orlando le 2026-12-17 : c'est ce qu'un étudiant tape, et l'ET garde un résultat restrictif.

## Propagation
- [x] Code fait : `backend/catalogue/filters.py` (`filtrer_recherche` : un `contains` par mot)
- [x] Documentation portée : ligne n° 4 de `docs/ecarts/ECARTS_A_REPORTER.md`
- [x] Test qui fige la décision : `backend/catalogue/tests.py::AbaqueRechercheTests` (`test_plusieurs_mots_*`, `test_chaque_mot_doit_etre_present`)
- [x] CONTEXT.md : N/A
- [x] ADR : N/A
- [x] docs/API.md : N/A, le fichier n'existe pas encore
- [x] Fiche miroir dans l'autre dépôt : N/A, dépôt unique
- [x] Commentaire sur le ticket : N/A, rattaché à #40 via la PR
- [x] Ligne dans le registre projet : N/A (N2)
