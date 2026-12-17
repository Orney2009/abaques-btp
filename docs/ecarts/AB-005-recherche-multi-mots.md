# AB-005 : recherche à plusieurs mots

- Date : 2026-12-17
- Ticket : #40
- Branche : fix/search-accents
- Réf. DTS : § 6.2 (`GET /abaques/?q=`)
- Type : Lacune
- Niveau : N2
- Statut : Ouvert
- Déclencheur : aucun

## Contexte
`?q=` cherche le terme normalisé comme une seule sous-chaîne (AB-004). L'exemple affiché sur l'accueil, « classe de béton » (`frontend/src/views/AccueilView.vue`), ne trouve donc pas « Classes de béton EC2 », et « béton 1992 » ne trouve rien parce que les mots viennent du nom et de la norme. La DTS ne dit pas comment traiter plusieurs mots. Relevé par la revue de la branche (constat R-01).

## Options
**A.** Garder la sous-chaîne unique. Conséquences : aucun code ; les exemples de l'accueil restent sans résultat, à corriger côté frontend.
**B.** Découper `q` en mots et exiger que chacun apparaisse (ET), dans le nom ou la norme, dans n'importe quel ordre. Conséquences : quelques lignes dans le filtre, deux tests ; « classe de béton », « béton 1992 » et « EC2 classes » trouvent l'abaque.

## Recommandation
B : c'est ce qu'un étudiant tape, et le résultat reste restrictif (ET) sur un catalogue de quelques dizaines d'abaques.

## Décision
En attente d'Orlando.

## Propagation
- [ ] Code fait
- [ ] Documentation portée : ligne du registre des écarts à reporter (DTS § 6.2)
- [ ] Test qui fige la décision
- [ ] CONTEXT.md : N/A
- [ ] ADR : N/A
- [ ] docs/API.md : N/A, le fichier n'existe pas encore
- [ ] Fiche miroir dans l'autre dépôt : N/A, dépôt unique
- [ ] Commentaire sur le ticket : N/A, rattaché à #40 via la PR
- [ ] Ligne dans le registre projet : N/A (N2)
