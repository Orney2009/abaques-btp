# AB-002 : erreurs levées hors de DRF

- Date : 2026-12-16
- Ticket : #5 (L06 — Finalisation & Déploiement)
- Branche : feature/api-error-envelope
- Réf. DTS : § 6.1
- Type : Lacune
- Niveau : N2
- Statut : Clos
- Déclencheur : aucun

## Contexte
L'`EXCEPTION_HANDLER` d'AB-001 ne voit que les erreurs levées dans une vue DRF. Une URL inconnue sous `/api/v1/` (404) ou une requête rejetée par Django avant la vue (400 : `SuspiciousOperation`, `RequestDataTooBig`) renvoie la page HTML de Django, sans l'enveloppe de la DTS § 6.1. Relevé par la revue de la branche (constat R-08).

## Options
**A.** `handler404` et `handler400` dans `config/urls.py` : enveloppe JSON pour les chemins `/api/`, page HTML de Django conservée ailleurs (admin). Conséquences : une trentaine de lignes, deux tests.
**B.** Consigner la limite dans AB-001 : l'enveloppe ne couvre que les erreurs gérées par DRF. Conséquences : aucun code, contrat partiellement tenu.

## Recommandation
A : peu de code, et le contrat devient vrai pour tout `/api/`.

## Décision
Option A, retenue par Orlando le 2026-12-16.

## Propagation
- [x] Code fait : `backend/core/views.py` (`page_introuvable`, `requete_invalide`), `backend/config/urls.py` (`handler404`, `handler400`)
- [x] Documentation portée : N/A, la DTS décrit déjà ce comportement
- [x] Test qui fige la décision : `backend/core/tests.py::ErreurHorsDrfTests`
- [x] CONTEXT.md : N/A
- [x] ADR : N/A
- [x] docs/API.md : N/A, le fichier n'existe pas encore
- [x] Fiche miroir dans l'autre dépôt : N/A, dépôt unique
- [x] Commentaire sur le ticket : N/A, rattaché à #5 via la PR
- [x] Ligne dans le registre projet : N/A (N2)
