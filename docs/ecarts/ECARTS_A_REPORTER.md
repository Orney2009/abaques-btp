# Registre des écarts à reporter — Abaques BTP

Changements à reporter dans les documents de référence (DTS, PRD…) à leur prochaine réédition. Une ligne ne se supprime jamais : son statut passe de « à reporter » à « reporté » avec la version du document réédité.

| N° | Date | Document et section | Ce qui change | Proposition de texte | Statut |
|---|---|---|---|---|---|
| 1 | 2026-12-17 | DTS § 6.1 (Rate limiting) et § 5.2 (SignalementAbaque) | Throttling ajouté sur le POST public de `/signalements/`, longueur du `message` plafonnée (AB-003) | § 6.1 : « Rate limiting : pas de throttling général (faible trafic attendu) ; throttling DRF par scope sur `/auth/token/` (anti brute-force, 5/min) et sur `POST /signalements/` (anti-spam, 5/heure par client). » § 5.2, `message` : « TextField, NOT NULL, 2000 caractères au plus (validé par l'API) ». | à reporter |
| 5 | 2026-12-17 | DTS § 9.3 (Cache) | Un cache en base sert aux compteurs de throttling (AB-004) | « Pas de cache applicatif pour ce MVP. Seule exception : les compteurs de throttling (§ 6.1) sont stockés dans un `DatabaseCache` (table `cache_compteurs`, créée par migration), afin d'être partagés entre les workers et de survivre aux redémarrages. » | à reporter |
