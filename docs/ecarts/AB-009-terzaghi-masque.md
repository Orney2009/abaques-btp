# AB-009 : abaque Terzaghi masqué tant que la table Nγ manque

- Date : 2026-12-17
- Ticket : #43
- Branche : fix/abaques-data
- Réf. DTS : § 5.2 (catalogue, `est_actif`), § 5.5 (abaques `interpolation`)
- Type : Écart
- Niveau : N2
- Statut : Tranché
- Déclencheur : #43 (saisie de la table Nγ, l'issue reste ouverte)

## Contexte
La migration `calcul/0003` crée l'abaque `terzaghi` sans aucune `AbaqueDonnee` : Nγ n'a pas de forme fermée admise pour la convention retenue (Sources-Abaques-MVP.md § 6). La fiche était publiée mais vide : `/abaques/terzaghi` affichait « pas encore de données de référence » et `POST /abaques/terzaghi/calculer/` renvoyait `calcul_impossible`. La DTS prévoit Terzaghi parmi les abaques du MVP.

## Options
**A.** Choisir la source de Nγ et saisir la table. Conséquences : décision normative, travail de saisie et de vérification, abaque utilisable.
**B.** Masquer l'abaque du catalogue tant que la table manque, par un mécanisme réversible. Conséquences : 4 abaques visibles au lieu de 5, aucun contenu vide montré aux étudiants.

## Recommandation
B, puis A dans #43 : une fiche vide nuit à la confiance dans l'outil, et la saisie de Nγ demande une décision de source.

## Décision
Option B, retenue par Orlando le 2026-12-17.

Mécanisme : la suppression logique `est_actif` que la DTS (§ 5.2) prévoit sur toutes les entités. La migration `calcul/0004_masquer_terzaghi` passe `est_actif` à `False` sur l'abaque `terzaghi`, et sur la catégorie `sols` tant qu'elle n'a aucun autre abaque visible (sinon elle apparaîtrait vide à l'accueil). Rien n'est supprimé : la fiche garde son `slug_calcul` et sa formule Nq/Nc.

Effets : absent de `/abaques/` (liste, filtre par catégorie, recherche `?q=`) et de `/categories/` ; `/abaques/terzaghi/`, `/abaques/terzaghi/donnees/` et `/abaques/terzaghi/calculer/` renvoient 404 `not_found`, que le frontend affiche comme « Cet abaque n'existe pas ou n'est plus disponible ».

Réactivation, une fois la table Nγ saisie : dans l'admin Django, cocher `est_actif` sur la catégorie « Sols » puis sur l'abaque « Capacité portante Terzaghi ». Les données Nγ se saisissent avant, via l'admin `AbaqueDonnee` ou `POST /abaques/terzaghi/donnees/` (refusé tant que l'abaque est masqué, d'où l'admin).

## Propagation
- [x] Code fait : `backend/calcul/migrations/0004_masquer_terzaghi.py`, `backend/calcul/views.py` (`AbaqueVisibleMixin` : 404 sur `/donnees/` et `/donnees/{id}/` d'un abaque masqué), `backend/calcul/admin.py` (le formulaire `AbaqueDonnee` propose les abaques masqués)
- [x] Documentation portée : lignes n° 6 et 8 du registre des écarts à reporter
- [x] Test qui fige la décision : `backend/calcul/tests.py::TerzaghiMasqueTests`
- [x] CONTEXT.md : N/A
- [x] ADR : N/A, réversible depuis l'admin
- [x] docs/API.md : N/A, le fichier n'existe pas
- [x] Fiche miroir dans l'autre dépôt : N/A, monorepo
- [x] Commentaire sur le ticket avec l'ID : fait (PR #51)
- [x] Ligne dans le registre projet : N/A (N2)
