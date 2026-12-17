# Registre des écarts à reporter — Abaques BTP

Changements à reporter dans les documents de référence (DTS, PRD…) à leur prochaine réédition. Une ligne ne se supprime jamais : son statut passe de « à reporter » à « reporté » avec la version du document réédité.

| N° | Date | Document et section | Ce qui change | Proposition de texte | Statut |
|---|---|---|---|---|---|
| 5 | 2026-12-17 | DTS § 5.2 (HistoriqueConsultation) et § 6.2 (`POST /abaques/{slug}/calculer/`) | Une seule entrée d'historique par couple (utilisateur, abaque), dont la date est mise à jour à chaque calcul (AB-007) | § 5.2, `consulte_le` : « Horodatage de la dernière consultation, mis à jour à chaque calcul ». Ajouter sous la table : « Contrainte : UNIQUE (utilisateur_id, abaque_id), entrées supprimées logiquement comprises ; un nouveau calcul réactive l'entrée retirée. » § 6.2, `calculer/` : « historique auto-enregistré si utilisateur authentifié (une entrée par abaque, date remise à jour) ». | à reporter |
