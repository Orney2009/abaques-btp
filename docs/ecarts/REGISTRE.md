# Registre des écarts d'implémentation — Abaques BTP

Une ligne par écart, le détail dans la fiche `AB-NNN-*.md`. On ajoute des lignes ; on ne modifie que les colonnes Statut et Décision.

| ID | Date | Ticket | Réf. DTS | Type | Niveau | Statut | Résumé | Décision |
|---|---|---|---|---|---|---|---|---|
| [AB-001](AB-001-enveloppe-erreurs.md) | 2026-12-16 | #5 (L06) | § 6.1 | Écart | N2 | Clos | Les erreurs de l'API suivaient le format DRF par défaut au lieu de l'enveloppe `{ "error": { code, message, details } }` | Implémenter l'enveloppe de la DTS (Orlando) |
| [AB-002](AB-002-erreurs-hors-drf.md) | 2026-12-16 | #5 (L06) | § 6.1 | Lacune | N2 | Clos | Les erreurs levées hors DRF (URL inconnue, 400 Django) renvoyaient du HTML sans enveloppe | `handler404`/`handler400` JSON sous `/api/` (Orlando) |
| [AB-003](AB-003-limites-signalements.md) | 2026-12-17 | #31 | § 6.1, § 5.2 | Écart | N2 | Clos | Le POST public de `/signalements/` n'avait ni limite d'envois ni longueur maximale du `message` | Scope `signalement-creation` 5/heure sur le POST, `message` ≤ 2000 caractères (Orlando, #31 et PR #45) |
| [AB-004](AB-004-cache-throttling.md) | 2026-12-17 | #31 | § 9.3, § 6.1 | Contradiction | N2 | Clos | Les compteurs de throttling sont dans un cache mémoire par processus : quota approximatif en production (2 workers, arrêt automatique), signalements et `/auth/token/` | `DatabaseCache` (table `cache_compteurs`, créée par migration) (Orlando, PR #45) |
| [AB-005](AB-005-recherche-catalogue.md) | 2026-12-17 | #40 | § 5, § 6.2 | Écart | N2 | Clos | `?q=` ne cherche que dans `nom`, sensible aux accents (et à la casse hors ASCII sur SQLite) | Champ normalisé `recherche` (nom + référence normative), même code SQLite/PostgreSQL (Orlando) |
| [AB-006](AB-006-recherche-multi-mots.md) | 2026-12-17 | #40 | § 6.2 | Lacune | N2 | Clos | `?q=` à plusieurs mots est cherché comme une seule sous-chaîne : « classe de béton » ne trouve rien | Chaque mot doit apparaître, dans le nom ou la norme, dans n'importe quel ordre (Orlando) |
| [AB-007](AB-007-historique-une-entree-par-abaque.md) | 2026-12-17 | #33 | § 5.2, § 6.2 | Lacune | N2 | Clos | Chaque calcul créait une nouvelle entrée d'historique : 25 calculs donnaient 25 lignes identiques | Une entrée par (utilisateur, abaque), date mise à jour à chaque calcul (Orlando, option A) |
| [AB-009](AB-009-terzaghi-masque.md) | 2026-12-17 | #43 | § 5.2, § 5.5 | Écart | N2 | Tranché | Terzaghi est publié sans table Nγ : fiche vide, calcul impossible | Masquer par `est_actif` (abaque + catégorie Sols) jusqu'à la saisie de Nγ (Orlando) ; réactivation déclenchée par #43 |
| [AB-010](AB-010-bois-en338-2016.md) | 2026-12-17 | #44 | § 5.5 ; Sources-Abaques-MVP § 5 | Écart | N2 | Clos | L'abaque bois cite NF EN 338:2009, remplacée par l'édition 2016 | Passer à 2016, classes C et D (26), sans les T ; valeurs à source unique saisies en citant la source (Orlando) |
| [AB-011](AB-011-separateur-decimal.md) | 2026-12-30 | #41 | § 7 | Lacune | N2 | Clos | Les nombres s'affichent et se copient avec un point dans une interface en français | Garder le point, pour le copier-coller vers un tableur (Orlando, D-01 de la PR #56) |
