# Registre des écarts d'implémentation — Abaques BTP

Une ligne par écart, le détail dans la fiche `AB-NNN-*.md`. On ajoute des lignes ; on ne modifie que les colonnes Statut et Décision.

| ID | Date | Ticket | Réf. DTS | Type | Niveau | Statut | Résumé | Décision |
|---|---|---|---|---|---|---|---|---|
| [AB-001](AB-001-enveloppe-erreurs.md) | 2026-12-16 | #5 (L06) | § 6.1 | Écart | N2 | Clos | Les erreurs de l'API suivaient le format DRF par défaut au lieu de l'enveloppe `{ "error": { code, message, details } }` | Implémenter l'enveloppe de la DTS (Orlando) |
| [AB-002](AB-002-erreurs-hors-drf.md) | 2026-12-16 | #5 (L06) | § 6.1 | Lacune | N2 | Clos | Les erreurs levées hors DRF (URL inconnue, 400 Django) renvoyaient du HTML sans enveloppe | `handler404`/`handler400` JSON sous `/api/` (Orlando) |
| [AB-009](AB-009-terzaghi-masque.md) | 2026-12-17 | #43 | § 5.2, § 5.5 | Écart | N2 | Tranché | Terzaghi est publié sans table Nγ : fiche vide, calcul impossible | Masquer par `est_actif` (abaque + catégorie Sols) jusqu'à la saisie de Nγ (Orlando) ; réactivation déclenchée par #43 |
| [AB-010](AB-010-bois-en338-2016.md) | 2026-12-17 | #44 | § 5.5 ; Sources-Abaques-MVP § 5 | Écart | N2 | Clos | L'abaque bois cite NF EN 338:2009, remplacée par l'édition 2016 | Passer à 2016, classes C et D (26), sans les T ; valeurs à source unique saisies en citant la source (Orlando) |
