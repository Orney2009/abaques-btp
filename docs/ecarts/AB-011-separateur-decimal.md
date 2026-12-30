# AB-011 : séparateur décimal des valeurs affichées et copiées

- Date : 2026-12-30
- Ticket : #41
- Branche : fix/front-labels
- Réf. DTS : § 7 (frontend) ; § 5.2 (`AbaqueDonnee.valeurs`)
- Type : Lacune
- Niveau : N2
- Statut : Clos
- Déclencheur : revue visuelle de la PR #56 (constat V-06, décision D-01)

## Contexte
L'interface est en français, mais les valeurs numériques s'affichent avec un point (« 2.9 », « 0.478 ») dans les tableaux, les résultats et le texte de « Copier le résultat ». La DTS ne fixe pas le format des nombres.

## Options
**A.** Garder le point : la valeur reste celle que renvoie l'API, et le texte copié se colle tel quel dans un tableur ou un script.
**B.** Virgule française (`Intl.NumberFormat('fr-FR')`) à l'affichage et dans le texte copié : plus cohérent avec la langue, mais un tableur réglé en anglais lirait le texte collé comme du texte.

## Recommandation
Aucune : choix d'usage laissé à Orlando.

## Décision
Option A, retenue par Orlando le 2026-12-30 : on garde le point.

## Propagation
- [x] Code fait : N/A, comportement actuel conservé
- [x] Documentation portée : N/A, la DTS ne décrit pas le format des nombres (aucune ligne dans `ECARTS_A_REPORTER.md`)
- [x] Test qui fige la décision : `frontend/src/components/calcul/__tests__/FlambementEc3Calcul.spec.ts` (texte copié « λ̄ : 1.2 », « χ : 0.478 »)
- [x] CONTEXT.md : N/A
- [x] ADR : N/A
- [x] Fiche miroir dans l'autre dépôt : N/A, dépôt unique
- [x] Commentaire sur le ticket : N/A, rattaché à #41 via la PR #56
- [x] Ligne dans le registre projet : N/A (N2)
