# Registre des écarts d'implémentation — Abaques BTP

Une ligne par écart, le détail dans la fiche `AB-NNN-*.md`. On ajoute des lignes ; on ne modifie que les colonnes Statut et Décision.

| ID | Date | Ticket | Réf. DTS | Type | Niveau | Statut | Résumé | Décision |
|---|---|---|---|---|---|---|---|---|
| [AB-001](AB-001-enveloppe-erreurs.md) | 2026-12-16 | #5 (L06) | § 6.1 | Écart | N2 | Clos | Les erreurs de l'API suivaient le format DRF par défaut au lieu de l'enveloppe `{ "error": { code, message, details } }` | Implémenter l'enveloppe de la DTS (Orlando) |
| [AB-002](AB-002-erreurs-hors-drf.md) | 2026-12-16 | #5 (L06) | § 6.1 | Lacune | N2 | Clos | Les erreurs levées hors DRF (URL inconnue, 400 Django) renvoyaient du HTML sans enveloppe | `handler404`/`handler400` JSON sous `/api/` (Orlando) |
| [AB-004](AB-004-recherche-catalogue.md) | 2026-12-17 | #40 | § 5, § 6.2 | Écart | N2 | Clos | `?q=` ne cherche que dans `nom`, sensible aux accents (et à la casse hors ASCII sur SQLite) | Champ normalisé `recherche` (nom + référence normative), même code SQLite/PostgreSQL (Orlando) |
| [AB-005](AB-005-recherche-multi-mots.md) | 2026-12-17 | #40 | § 6.2 | Lacune | N2 | Clos | `?q=` à plusieurs mots est cherché comme une seule sous-chaîne : « classe de béton » ne trouve rien | Chaque mot doit apparaître, dans le nom ou la norme, dans n'importe quel ordre (Orlando) |
