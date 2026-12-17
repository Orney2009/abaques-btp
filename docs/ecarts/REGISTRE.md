# Registre des écarts d'implémentation — Abaques BTP

Une ligne par écart, le détail dans la fiche `AB-NNN-*.md`. On ajoute des lignes ; on ne modifie que les colonnes Statut et Décision.

| ID | Date | Ticket | Réf. DTS | Type | Niveau | Statut | Résumé | Décision |
|---|---|---|---|---|---|---|---|---|
| [AB-001](AB-001-enveloppe-erreurs.md) | 2026-12-16 | #5 (L06) | § 6.1 | Écart | N2 | Clos | Les erreurs de l'API suivaient le format DRF par défaut au lieu de l'enveloppe `{ "error": { code, message, details } }` | Implémenter l'enveloppe de la DTS (Orlando) |
| [AB-002](AB-002-erreurs-hors-drf.md) | 2026-12-16 | #5 (L06) | § 6.1 | Lacune | N2 | Clos | Les erreurs levées hors DRF (URL inconnue, 400 Django) renvoyaient du HTML sans enveloppe | `handler404`/`handler400` JSON sous `/api/` (Orlando) |
| [AB-003](AB-003-limites-signalements.md) | 2026-12-17 | #31 | § 6.1, § 5.2 | Écart | N2 | Tranché | Le POST public de `/signalements/` n'avait ni limite d'envois ni longueur maximale du `message` | Scope `signalement-creation` 5/heure sur le POST, `message` ≤ 2000 caractères (principe : Orlando, #31 ; valeurs soumises à Orlando dans la PR) |
| [AB-004](AB-004-cache-throttling.md) | 2026-12-17 | #31 | § 9.3, § 6.1 | Contradiction | N2 | Ouvert | Les compteurs de throttling sont dans un cache mémoire par processus : quota approximatif en production (2 workers, arrêt automatique), signalements et `/auth/token/` | En attente d'Orlando (recommandation : `DatabaseCache`) |
