# AB-001 : enveloppe d'erreur de l'API

- Date : 2026-12-16
- Ticket : #5 (L06 — Finalisation & Déploiement)
- Branche : feature/api-error-envelope
- Réf. DTS : § 6.1
- Type : Écart
- Niveau : N2
- Statut : Clos
- Déclencheur : aucun

## Contexte
La DTS § 6.1 prévoit que toute erreur de l'API ait la forme `{ "error": { "code", "message", "details" } }`. Aucun `EXCEPTION_HANDLER` n'était configuré : l'API renvoyait le format DRF par défaut (`{"detail": "..."}`, ou `{"champ": ["..."]}` pour la validation), et `CalculerView` construisait elle-même `{"detail": ...}`. Le frontend lisait ce format dans `stores/calcul.ts` et `InscriptionView.vue`.

## Options
**A.** Implémenter l'enveloppe de la DTS. Conséquences : handler côté backend, frontend à adapter (calcul, inscription), ~0,5 j.
**B.** Garder le format DRF et amender la DTS. Conséquences : aucun code touché, une ligne d'amendement de la DTS à reporter.

## Recommandation
B : un seul client (le frontend du projet), format DRF standard et déjà testé, MVP en retard.

## Décision
Option A, retenue par Orlando le 2026-12-16 : respecter le contrat d'API tel que la DTS le décrit.

Codes produits : `validation_error` (détails par champ dans `details`), `not_authenticated`, `token_not_valid`, `permission_denied`, `not_found`, `throttled`, `calcul_impossible`, et plus généralement le `default_code` de l'exception DRF. Les erreurs 500 restent gérées par Django (et Sentry), hors enveloppe.

## Propagation
- [x] Code fait : `backend/core/exceptions.py`, `backend/calcul/views.py` (`CalculImpossible`), `frontend/src/services/erreurs.ts`, `frontend/src/stores/calcul.ts`, `frontend/src/views/InscriptionView.vue`
- [x] Documentation portée : N/A, la DTS décrit déjà ce comportement
- [x] Test qui fige la décision : `backend/core/tests.py::EnveloppeErreurTests`, `frontend/src/services/__tests__/erreurs.spec.ts`
- [x] CONTEXT.md : N/A
- [x] ADR : N/A
- [x] docs/API.md : N/A, le fichier n'existe pas encore
- [x] Fiche miroir dans l'autre dépôt : N/A, backend et frontend partagent ce dépôt
- [x] Commentaire sur le ticket : N/A, rattaché à #5 via la PR
- [x] Ligne dans le registre projet : mise à jour (N2, la ligne existait déjà)
