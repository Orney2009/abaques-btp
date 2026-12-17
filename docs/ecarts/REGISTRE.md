# Registre des écarts d'implémentation — Abaques BTP

Une ligne par écart, le détail dans la fiche `AB-NNN-*.md`. On ajoute des lignes ; on ne modifie que les colonnes Statut et Décision.

| ID | Date | Ticket | Réf. DTS | Type | Niveau | Statut | Résumé | Décision |
|---|---|---|---|---|---|---|---|---|
| [AB-001](AB-001-enveloppe-erreurs.md) | 2026-12-16 | #5 (L06) | § 6.1 | Écart | N2 | Clos | Les erreurs de l'API suivaient le format DRF par défaut au lieu de l'enveloppe `{ "error": { code, message, details } }` | Implémenter l'enveloppe de la DTS (Orlando) |
| [AB-002](AB-002-erreurs-hors-drf.md) | 2026-12-16 | #5 (L06) | § 6.1 | Lacune | N2 | Clos | Les erreurs levées hors DRF (URL inconnue, 400 Django) renvoyaient du HTML sans enveloppe | `handler404`/`handler400` JSON sous `/api/` (Orlando) |
| [AB-007](AB-007-historique-une-entree-par-abaque.md) | 2026-12-17 | #33 | § 5.2, § 6.2 | Lacune | N2 | Clos | Chaque calcul créait une nouvelle entrée d'historique : 25 calculs donnaient 25 lignes identiques | Une entrée par (utilisateur, abaque), date mise à jour à chaque calcul (Orlando, option A) |
