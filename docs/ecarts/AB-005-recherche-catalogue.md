# AB-005 : recherche du catalogue insensible aux accents, étendue à la norme

- Date : 2026-12-17
- Ticket : #40
- Branche : fix/search-accents
- Réf. DTS : § 5 (entité Abaque, champ `nom` « utilisé pour la recherche (`icontains`) »), § 6.2 (`GET /abaques/?q=`)
- Type : Écart
- Niveau : N2
- Statut : Clos
- Déclencheur : aucun

## Contexte
`?q=` fait un `icontains` sur `nom` seulement (`backend/catalogue/filters.py`), comme le dit la DTS. Résultat : « beton » et « BÉTON » ne trouvent pas « Classes de béton EC2 » (sur SQLite, `icontains` ne replie pas la casse hors ASCII ; ni SQLite ni PostgreSQL n'ignorent les accents), et « 1992 » ou « EN 338 » ne trouvent rien alors que le champ du frontend annonce « Rechercher par nom, norme, profilé… ». `unaccent` n'existe que sous PostgreSQL, or les tests tournent sur SQLite.

## Options
Périmètre :
**P1.** `nom` seul, comme la DTS. Conséquences : le texte du champ (frontend) doit devenir « Rechercher par nom… ».
**P2.** `nom` + `reference_normative`. Conséquences : « EN 1992 », « EC2 », « 338 » trouvent l'abaque ; le texte du champ peut rester (« profilé » ne correspond encore à aucun abaque, à retirer ou garder selon la suite).

Mécanisme :
**M1.** Champ `recherche` (texte normalisé : minuscules, sans accents) ajouté au modèle `Abaque`, non exposé par l'API, recalculé à chaque `save()`, rempli pour les lignes existantes par une migration de données. `q` est normalisé de la même façon puis cherché par `contains`. Conséquences : une migration de schéma, une donnée dérivée à tenir à jour (aucun `update()`/`bulk_*` sur `Abaque` dans le code aujourd'hui) ; même code et même comportement sur SQLite et PostgreSQL, donc les tests prouvent le comportement de prod.
**M2.** Expression SQL calculée à la requête : `unaccent(lower(...))` sous PostgreSQL (migration `CREATE EXTENSION unaccent`), fonction Python enregistrée sur chaque connexion SQLite. Conséquences : pas de champ ni de donnée dupliquée, mais deux implémentations par base, et les tests (SQLite) ne couvrent pas la variante PostgreSQL de prod.

## Recommandation
P2 + M1 : la norme est ce que l'étudiant a sous les yeux dans son énoncé, et un seul chemin de code testé vaut mieux qu'une variante prod jamais exécutée en test. Volume négligeable (quelques dizaines d'abaques), pas de besoin d'index.

## Décision
P2 + M1, retenue par Orlando le 2026-12-17 : la norme est ce que l'étudiant a sous les yeux, et un seul chemin de code testé sur les deux bases.

Piège à retenir : `queryset.update()`, `bulk_create`/`bulk_update` et les migrations de données (modèles historiques) contournent `Abaque.save()`. Une future migration de seed qui crée un abaque doit remplir `recherche` elle-même, comme `catalogue/0002_abaque_recherche`.

## Propagation
- [x] Code fait : `backend/catalogue/recherche.py` (`normaliser`), `backend/catalogue/models.py` (champ `recherche`, `Abaque.save`), `backend/catalogue/filters.py` (`filtrer_recherche`), migration `catalogue/0002_abaque_recherche` (champ + remplissage des abaques existants)
- [x] Documentation portée : ligne n° 2 de `docs/ecarts/ECARTS_A_REPORTER.md`
- [x] Test qui fige la décision : `backend/catalogue/tests.py::AbaqueRechercheTests`
- [x] CONTEXT.md : N/A
- [x] ADR : N/A
- [x] docs/API.md : N/A, le fichier n'existe pas encore
- [x] Fiche miroir dans l'autre dépôt : N/A, dépôt unique ; le texte du champ (« nom, norme, profilé… ») reste juste pour nom et norme, « profilé » ne correspond encore à aucun abaque (signalé dans la PR)
- [x] Commentaire sur le ticket : N/A, rattaché à #40 via la PR
- [x] Ligne dans le registre projet : N/A (N2)
