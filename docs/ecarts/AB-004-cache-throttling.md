# AB-004 : cache des compteurs de throttling en production

- Date : 2026-12-17
- Ticket : #31
- Branche : fix/signalement-limits
- Réf. DTS : § 9.3 (cache), § 6.1 (rate limiting)
- Type : Contradiction
- Niveau : N2
- Statut : Ouvert
- Déclencheur : aucun

## Contexte
DRF compte les requêtes dans le cache Django. `settings.py` ne définit pas `CACHES` : le cache est donc un `LocMemCache`, propre à chaque processus. En production, gunicorn lance 2 workers (`backend/Dockerfile`) et Fly arrête la machine au repos (`fly.toml`, `auto_stop_machines`, `min_machines_running = 0`). Le quota réel est d'environ 2 × 5 envois par heure et par machine, et les compteurs repartent de zéro à chaque redémarrage. Ce problème existe aussi pour `/auth/token/` (5/min). La DTS § 9.3 exclut toute stratégie de cache, alors que le throttling de la § 6.1 et d'AB-003 en a besoin pour tenir sa limite. Relevé par la revue de la branche (constat R-08).

## Options
**A.** Garder `LocMemCache` et consigner que la limite est approximative. Conséquences : aucun code ni aucune infrastructure. Le spam reste freiné (environ 10 envois par heure et par machine au lieu de 30 d'affilée sans limite), mais il n'est pas plafonné de façon stricte.
**B.** `DatabaseCache` sur la base PostgreSQL de Fly : `CACHES` dans `settings.py`, puis `createcachetable` ajouté au `release_command` de `fly.toml`. Conséquences : aucune dépendance ni aucun service nouveau. Une écriture en base par requête limitée, négligeable vu le trafic. Le quota devient exact et survit aux redémarrages, pour les signalements comme pour `/auth/token/`.
**C.** Redis (Upstash sur Fly). Conséquences : un service et une dépendance de plus, et un coût éventuel. Démesuré pour le trafic du MVP.

## Recommandation
B : quota exact sans nouveau service. Il remplace l'exclusion de la § 9.3 par un cache restreint au throttling.

## Décision
En attente d'Orlando.

## Propagation
- [ ] Code fait
- [ ] Documentation portée : ligne à ajouter au registre des écarts à reporter (DTS § 9.3) si l'option B est retenue
- [ ] Test qui fige la décision
- [x] CONTEXT.md : N/A
- [x] ADR : N/A
- [x] docs/API.md : N/A
- [x] Fiche miroir dans l'autre dépôt : N/A, dépôt unique
- [ ] Commentaire sur le ticket
- [x] Ligne dans le registre projet : N/A (N2)
