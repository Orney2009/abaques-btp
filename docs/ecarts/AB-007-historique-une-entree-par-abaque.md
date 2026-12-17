# AB-007 : une entrée d'historique par abaque

- Date : 2026-12-17
- Ticket : #33
- Branche : fix/history-dedup
- Réf. DTS : § 5.2 (HistoriqueConsultation), § 6.2 (`POST /abaques/{slug}/calculer/`, `/historique/`)
- Type : Lacune
- Niveau : N2
- Statut : Clos
- Déclencheur : test manuel du 2026-12-16 (issue #33)

## Contexte
Chaque calcul d'un utilisateur connecté créait une nouvelle entrée d'historique. Après 25 calculs de flambement, l'historique affichait 25 lignes « Flambement EC3 » identiques. L'entrée ne conserve ni les paramètres ni le résultat : elle n'apporte rien de plus qu'un lien vers l'abaque. La DTS décrit l'écran comme « Abaques récemment consultés » sans dire si une consultation répétée crée une ligne ou en met une à jour.

## Options
**A.** Une entrée par couple (utilisateur, abaque), dont la date est remise à l'heure courante à chaque calcul. C'est un historique « récemment consultés ». Conséquences : contrainte d'unicité, migration qui fusionne les doublons, aucun changement du format de l'API.
**B.** Une entrée par calcul, avec ses paramètres, son résultat et un bouton pour le rejouer. Conséquences : nouveaux champs (JSON), contrat d'API étendu, écran à refaire.

## Recommandation
A : c'est ce que promettent la DTS (« Abaques récemment consultés ») et l'US-06 du PRD. B relève d'une fonctionnalité nouvelle.

## Décision
Option A, retenue par Orlando le 2026-12-17.

Précisions d'implémentation :
- La contrainte porte aussi sur les entrées supprimées logiquement. Une entrée retirée par l'utilisateur reste en base (`est_actif = False`) ; un nouveau calcul sur le même abaque la réactive et remet sa date à jour, sans en créer une seconde.
- La migration garde, par couple, l'entrée visible la plus récente, ou à défaut la plus récente des entrées supprimées. Les autres sont effacées.
- Déploiement (D-1, option A retenue par Orlando le 2026-12-17) : la `release_command` de Fly pose la contrainte avant le remplacement des machines. Pendant cette bascule (quelques secondes à une minute), l'ancien code fait encore `objects.create` : un utilisateur connecté qui relance un abaque déjà dans son historique peut recevoir une erreur 500 sur `POST /calculer/`. La fenêtre est acceptée, plutôt qu'un déploiement en deux temps.
- `id` d'une entrée reste stable d'un calcul à l'autre : un `DELETE /historique/{id}/` vise toujours la bonne ligne.

## Propagation
- [x] Code fait : `backend/historique/models.py` (contrainte `historique_unique_utilisateur_abaque`, `consulte_le` modifiable), `backend/historique/signals.py` (`update_or_create`), `backend/historique/migrations/0002_unique_utilisateur_abaque.py`
- [x] Documentation portée : ligne n° 10 de `ECARTS_A_REPORTER.md` (DTS § 5.2)
- [x] Test qui fige la décision : `backend/historique/tests.py::CalculerViewIntegrationTests`, `::MigrationFusionDoublonsTests`
- [x] CONTEXT.md : N/A
- [x] ADR : N/A
- [x] docs/API.md : N/A, le fichier n'existe pas encore ; le format de réponse ne change pas
- [x] Fiche miroir dans l'autre dépôt : N/A, dépôt unique
- [x] Commentaire sur le ticket : N/A, rattaché à #33 via la PR
- [x] Ligne dans le registre projet : N/A (N2)
