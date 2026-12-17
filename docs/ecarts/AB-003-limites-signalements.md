# AB-003 : limites d'envoi et de longueur sur les signalements

- Date : 2026-12-17
- Ticket : #31
- Branche : fix/signalement-limits
- Réf. DTS : § 6.1 (rate limiting), § 5.2 (SignalementAbaque.message)
- Type : Écart
- Niveau : N2
- Statut : Tranché
- Déclencheur : aucun

## Contexte
`POST /api/v1/signalements/` est public (DTS § 6.2). L'écart porte sur le throttling ; la longueur du message est une lacune traitée dans la même fiche. Le test manuel de l'issue #31 a accepté 30 envois d'affilée et un `message` de 20 000 caractères : risque de spam et de remplissage de la base. La DTS § 6.1 réserve le throttling à `/auth/token/` (« faible trafic attendu ») et la § 5.2 ne fixe pas de longueur au `message` (TextField).

## Options
**A.** Garder la DTS telle quelle. Conséquences : la base peut être remplie par un seul client, sans compte.
**B.** Scope nommé `signalement-creation` à 5 envois par heure et par client (IP pour un anonyme, compte sinon), appliqué au seul POST (un envoi refusé en 400 compte aussi, le throttle passant avant la validation), et `message` plafonné à 2000 caractères dans le serializer de création, repris en `maxlength` dans le formulaire. Conséquences : pas de migration (le modèle reste en TextField), 429 et 400 dans l'enveloppe § 6.1.
**C.** B, avec en plus `max_length` sur le modèle. Conséquences : une migration, sans gain tant que seule l'API écrit des signalements (l'admin ne modifie pas le message).

## Recommandation
B : couvre le risque relevé par #31 sans toucher au schéma. 5 par heure laisse plusieurs signalements à un étudiant de bonne foi ; 2000 caractères suffisent largement à décrire un abaque.

## Décision
Option B. Principe demandé par Orlando dans l'issue #31 (throttling dédié, longueur maximale, `maxlength` côté formulaire). Les valeurs (5/heure, 2000 caractères) ont été proposées par Claude sur délégation de la session de correction et sont soumises à Orlando dans la PR. S'il les change, il suffit de modifier `DEFAULT_THROTTLE_RATES`, `LONGUEUR_MAX_MESSAGE` et le `maxlength`. L'efficacité réelle du quota en production dépend d'AB-004. `NUM_PROXIES = 1` suppose un seul proxy (fly-proxy) devant l'API : un CDN placé devant Fly ferait partager un même compteur à tous les clients, `/auth/token/` compris, et imposerait de revoir ce réglage.

## Propagation
- [x] Code fait : `backend/config/settings.py` (`DEFAULT_THROTTLE_RATES["signalement-creation"]`), `backend/signalements/views.py` (`throttle_classes`, `get_throttles`), `REST_FRAMEWORK["NUM_PROXIES"] = 1` (client identifié par l'IP qu'ajoute fly-proxy), `backend/signalements/serializers.py` (`LONGUEUR_MAX_MESSAGE`), `frontend/src/components/signalements/SignalementForm.vue` (`maxlength`)
- [x] Documentation portée : ligne n° 1 de `docs/ecarts/ECARTS_A_REPORTER.md`
- [x] Test qui fige la décision : `backend/signalements/tests.py::SignalementThrottlingTests`, `backend/signalements/tests.py::SignalementCreationTests::test_message_trop_long_refuse_dans_l_enveloppe`
- [x] CONTEXT.md : N/A
- [x] ADR : N/A
- [x] docs/API.md : N/A, le fichier n'existe pas encore
- [x] Fiche miroir dans l'autre dépôt : N/A, dépôt unique
- [x] Commentaire sur le ticket : N/A, rattaché à #31 via la PR
- [x] Ligne dans le registre projet : N/A (N2)
