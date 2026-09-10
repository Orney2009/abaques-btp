# Document Technique de Spécifications (DTS)
**Projet :** Abaques BTP *(nom provisoire — à remplacer avant lancement)*
**Version :** MVP
**Date :** 10/09/2026
**Auteur :** Orlando
**Statut :** Brouillon

---

## Table des matières

1. Contexte et périmètre
2. Architecture globale
3. Stack technique
4. Authentification et sécurité
5. Modèle de données
6. API — Liste des endpoints
7. Interfaces utilisateur
8. Intégrations et services externes
9. Performance et fiabilité
10. Déploiement et environnements
11. Décisions différées

---

## 1. Contexte et périmètre

### 1.1 Rappel du produit

Abaques BTP est une bibliothèque interactive d'abaques et de tableaux normalisés du génie civil, destinée aux étudiants francophones d'Afrique de l'Ouest (persona principal), avec les professionnels en activité comme persona secondaire non prioritaire. Elle remplace la consultation PDF par une consultation interactive avec dimension calcul (interpolation automatique, valeurs dérivées normatives, optimiseur de choix pratique). Projet gratuit et communautaire, servant aussi de projet-test pour valider le workflow de production d'Orlando.

### 1.2 Périmètre de cette DTS

Cette DTS couvre le socle Must Have du MVP tel que défini dans le PRD v1.0 : bibliothèque cherchable, affichage interactif, interpolation automatique, valeurs dérivées. Le cas d'usage Should Have de l'optimiseur (combinaison pratique de barres HA) est explicitement reporté après le partage informel du ~07/10/2026 (décision du 10/09/2026, round `grilling`) — voir section 1.3.

### 1.3 Hors périmètre

Repris du PRD (section 12), avec une clarification technique :

- Rôle enseignant/administrateur **pédagogique** : toujours exclu, comme prévu au PRD. Le rôle `admin` introduit dans cette DTS (section 4) est un rôle **technique de gestion de plateforme** (contenu des abaques + comptes utilisateurs), distinct du rôle enseignant/pédagogique écarté par le PRD — voir décision différée #3 pour la clarification de formulation à reporter dans le PRD.
- Version anglaise ou autre langue
- Application mobile native
- Modèle payant ou premium
- Dimensionnement réglementaire complet (type EC5 de bout en bout, périmètre AssemBois)
- Mode vérification rapide multi-abaques (Could Have, repoussé)
- Récupération de mot de passe oublié (pas d'envoi d'email pour ce MVP — l'étudiant recrée un compte si besoin)
- Combinaison de barres HA (US-05, Should Have) : reportée après le partage informel du ~07/10/2026 — hors développement du MVP du 30/09 (décision du 10/09/2026, round `grilling`)

### 1.4 Contraintes identifiées

- Délai cible : MVP prêt vers le 30/09/2026 (repris du PRD)
- Projet solo (Orlando)
- Aucun système existant à intégrer ou migrer
- Référentiel béton armé retenu : **Eurocode 2** (décision du 10/09/2026, remplace BAEL91 initialement envisagé)

---

## 2. Architecture globale

### 2.1 Vue d'ensemble

Architecture monolithique modulaire : un backend Django DRF unique exposant une API REST, consommé par une SPA Vue.js découplée. Pas de microservices, pas de traitement asynchrone — cohérent avec le périmètre restreint et des calculs déterministes rapides (aucun LLM).

### 2.2 Schéma d'architecture

```
[Frontend Vue.js — SPA]
        ↕ HTTP/REST (JSON, JWT)
[Backend Django DRF — monolithe modulaire]
        ↕
[PostgreSQL — Fly Postgres]

[Sentry] ← capture des erreurs (frontend + backend)
```

Backend, frontend et base de données sont déployés en conteneurs Docker sur Fly.io.

### 2.3 Flux de données principal

1. L'étudiant recherche ou navigue vers un abaque (`GET /abaques/`, `GET /abaques/{slug}/`)
2. Le frontend récupère les valeurs de référence (`GET /abaques/{slug}/donnees/`) et rend l'abaque interactif (zoom, repères) entièrement côté Vue
3. L'étudiant saisit une valeur/paramètre et déclenche le calcul (`POST /abaques/{slug}/calculer/`)
4. Le backend calcule (interpolation, valeur dérivée ou optimiseur selon le `type_interaction` de l'abaque), enregistre l'historique si l'utilisateur est authentifié, et renvoie le résultat
5. Le frontend affiche le résultat et le positionne sur le graphique

### 2.4 Traitements asynchrones

Aucun traitement asynchrone prévu pour cette version — pas de queue, pas de cron, pas de tâche de fond.

---

## 3. Stack technique

### 3.1 Technologies retenues

| Composant | Technologie | Version | Justification |
|---|---|---|---|
| Backend | Django + DRF | dernières stables | Stack par défaut d'Orlando |
| Frontend | Vue.js (SPA) | dernières stables | Stack par défaut d'Orlando |
| Base de données | PostgreSQL | dernières stables | Stack par défaut, gérée en managé via Fly Postgres |
| Authentification | JWT (djangorestframework-simplejwt) | — | Standard DRF, stateless, adapté à une SPA découplée |
| Hébergement | Fly.io (conteneurs Docker) | — | Choix d'Orlando ; backend, frontend et BDD co-hébergés |
| Interface admin | Django Admin + django-jsonform | — | Gain de temps solo/MVP : CRUD natif pour la gestion de contenu, édition propre des champs JSONB |
| Monitoring | Sentry | — | Déjà utilisé sur BETAE-GC ; capture les erreurs frontend et backend |
| LLM | Aucun | — | Toutes les fonctions de calcul retenues sont déterministes (PRD 8.4) |

### 3.2 Dépendances principales

**Backend**
- `djangorestframework` — API REST
- `djangorestframework-simplejwt` — authentification JWT
- `django-cors-headers` — autoriser les appels cross-origin depuis la SPA Vue
- `django-filter` — filtres de recherche sur `/abaques/`
- `django-jsonform` — édition des champs JSONB (`AbaqueDonnee.valeurs`) dans Django Admin
- `psycopg` — driver PostgreSQL
- `sentry-sdk` — monitoring d'erreurs
- `gunicorn` — serveur applicatif en production
- Mécanisme de suppression logique — manager Django custom ou `django-safedelete` (à trancher en phase de développement)

**Frontend**
- `vue-router` — routage SPA
- Gestion d'état (Pinia recommandé, cohérent avec l'écosystème Vue actuel)
- `axios` — appels API
- `chart.js` + `vue-chartjs` + `chartjs-plugin-annotation` — rendu graphique (courbe + repère) pour les 2 abaques de type `interpolation` uniquement (flambement EC3, Terzaghi) ; décision du 10/09/2026, round `grilling`
- `@sentry/vue` — monitoring d'erreurs frontend

---

## 4. Authentification et sécurité

### 4.1 Mécanisme d'authentification

JWT via `djangorestframework-simplejwt` (access + refresh token). Choix cohérent avec une architecture SPA + API REST découplée, stateless, standard pour DRF.

### 4.2 Rôles et permissions

| Rôle | Description | Accès |
|---|---|---|
| Étudiant (visiteur anonyme ou compte optionnel) | Utilisateur principal de l'outil | Consultation libre de tous les abaques, calculs ; avec compte : historique de consultation |
| Admin | Rôle technique de gestion de plateforme | Gestion du contenu (catégories, abaques, valeurs de référence, signalements) et des comptes utilisateurs, via Django Admin natif |

### 4.3 Ressources publiques vs protégées

**Publiques (sans auth) :**
- `GET /categories/`, `GET /abaques/`, `GET /abaques/{slug}/`, `GET /abaques/{slug}/donnees/`
- `POST /abaques/{slug}/calculer/`
- `POST /signalements/`
- `POST /auth/register/`, `POST /auth/token/`, `POST /auth/token/refresh/`

**Protégées (auth requise) :**
- `GET /historique/`, `DELETE /historique/{id}/` — utilisateur connecté
- Toutes les routes d'écriture sur `categories`, `abaques`, `abaques/{slug}/donnees/{id}/`, `signalements` (lecture + statut), `utilisateurs` — rôle admin, via Django Admin

### 4.4 Gestion des secrets

`.env` local en développement, `fly secrets set` en production — cohérent avec le déploiement Fly.io.

### 4.5 Conformité

Aucune exigence de conformité spécifique identifiée pour cette version (pas de données sensibles, consultation libre, compte optionnel limité à email + mot de passe).

---

## 5. Modèle de données

### 5.1 Entités principales

`Categorie` (1) → (N) `Abaque` (1) → (N) `AbaqueDonnee`. `Utilisateur` (1) → (N) `HistoriqueConsultation` (N) → (1) `Abaque`. `Utilisateur` (1, optionnel) → (N) `SignalementAbaque`.

**Point d'architecture retenu :** les tableaux de référence purs (classes de béton EC2, classes de bois EN 338, profilés IPE/HEA/HEB, coefficients discrets comme les facteurs α des courbes de flambement) sont stockés en base dans `AbaqueDonnee` (JSONB), éditables par l'admin sans redéploiement. Les abaques à formule/interpolation (flexion simple ELU, flambement EC3, Terzaghi) gardent leur logique de calcul codée en Python côté backend (fonction dédiée référencée par `Abaque.slug_calcul`) — non éditable en base, pour éviter qu'une modification admin ne corrompe une formule normative.

Toutes les entités portent un champ de suppression logique `est_actif` (décision du 10/09/2026, étendue à l'ensemble du modèle).

### 5.2 Schéma détaillé

#### Entité : Utilisateur

| Champ | Type | Contraintes | Description |
|---|---|---|---|
| id | UUID | PK, auto | Identifiant unique |
| email | CharField | NOT NULL, UNIQUE | Identifiant de connexion |
| password | — | NOT NULL | Géré par le système d'auth Django |
| role | CharField (choices: etudiant, admin) | NOT NULL, défaut etudiant | Rôle applicatif |
| est_actif | Boolean | NOT NULL, défaut True | Suppression logique |
| created_at | TIMESTAMPTZ | NOT NULL, default now() | Date de création |
| updated_at | TIMESTAMPTZ | NOT NULL | Date de mise à jour |

---

#### Entité : Categorie

| Champ | Type | Contraintes | Description |
|---|---|---|---|
| id | UUID | PK, auto | Identifiant unique |
| nom | CharField | NOT NULL, UNIQUE | Béton armé, Acier, Bois, Sols |
| slug | SlugField | NOT NULL, UNIQUE, INDEX | Utilisé en URL |
| ordre_affichage | Integer | NOT NULL, défaut 0 | Ordre de présentation |
| est_actif | Boolean | NOT NULL, défaut True | Suppression logique |
| created_at | TIMESTAMPTZ | NOT NULL, default now() | Date de création |
| updated_at | TIMESTAMPTZ | NOT NULL | Date de mise à jour |

---

#### Entité : Abaque

| Champ | Type | Contraintes | Description |
|---|---|---|---|
| id | UUID | PK, auto | Identifiant unique |
| categorie_id | UUID | FK → Categorie.id, NOT NULL | Catégorie de rattachement |
| nom | CharField | NOT NULL, INDEX | Nom affiché, utilisé pour la recherche (`icontains`) |
| slug | SlugField | NOT NULL, UNIQUE, INDEX | Utilisé en URL |
| description | TextField | | |
| type_interaction | CharField (choices: interpolation, valeur_derivee, optimiseur, consultation) | NOT NULL | Détermine le comportement du frontend et du calcul |
| reference_normative | CharField | | Ex : "NF EN 1992-1-1 Table 3.1" |
| slug_calcul | CharField | nullable | Référence la fonction Python de calcul (nul si `consultation` pure) |
| est_actif | Boolean | NOT NULL, défaut True | Suppression logique |
| created_at | TIMESTAMPTZ | NOT NULL, default now() | Date de création |
| updated_at | TIMESTAMPTZ | NOT NULL | Date de mise à jour |

**Relations :**
- `categorie_id` → FK vers `Categorie.id` (ON DELETE RESTRICT)

---

#### Entité : AbaqueDonnee

| Champ | Type | Contraintes | Description |
|---|---|---|---|
| id | UUID | PK, auto | Identifiant unique |
| abaque_id | UUID | FK → Abaque.id, NOT NULL | Abaque de rattachement |
| cle | CharField | NOT NULL | Ex : "C24", "IPE200", "courbe_b" |
| valeurs | JSONB | NOT NULL | Structure libre selon l'abaque |
| ordre | Integer | NOT NULL, défaut 0 | Ordre d'affichage/lecture |
| est_actif | Boolean | NOT NULL, défaut True | Suppression logique |
| created_at | TIMESTAMPTZ | NOT NULL, default now() | Date de création |
| updated_at | TIMESTAMPTZ | NOT NULL | Date de mise à jour |

**Relations :**
- `abaque_id` → FK vers `Abaque.id` (ON DELETE CASCADE)

---

#### Entité : HistoriqueConsultation

| Champ | Type | Contraintes | Description |
|---|---|---|---|
| id | UUID | PK, auto | Identifiant unique |
| utilisateur_id | UUID | FK → Utilisateur.id, NOT NULL | Utilisateur connecté |
| abaque_id | UUID | FK → Abaque.id, NOT NULL | Abaque consulté |
| consulte_le | TIMESTAMPTZ | NOT NULL, default now() | Horodatage de consultation |
| est_actif | Boolean | NOT NULL, défaut True | Suppression logique |

**Relations :**
- `utilisateur_id` → FK vers `Utilisateur.id` (ON DELETE CASCADE)
- `abaque_id` → FK vers `Abaque.id` (ON DELETE CASCADE)

---

#### Entité : SignalementAbaque

| Champ | Type | Contraintes | Description |
|---|---|---|---|
| id | UUID | PK, auto | Identifiant unique |
| utilisateur_id | UUID | FK → Utilisateur.id, nullable | Signalement possible sans compte |
| message | TextField | NOT NULL | Contenu du signalement |
| statut | CharField (choices: nouveau, traite) | NOT NULL, défaut nouveau | Suivi de traitement par l'admin |
| est_actif | Boolean | NOT NULL, défaut True | Suppression logique |
| created_at | TIMESTAMPTZ | NOT NULL, default now() | Date de création |

**Relations :**
- `utilisateur_id` → FK vers `Utilisateur.id` (ON DELETE SET NULL)

---

### 5.3 Suppressions logiques

Toutes les entités portent un champ `est_actif` (booléen, défaut `True`), filtré par défaut via un manager Django custom (ou `django-safedelete`, décision d'implémentation différée — voir section 3.2).

### 5.4 Audit trail

Aucun audit trail prévu pour cette version — le volume et l'enjeu ne le justifient pas.

### 5.5 Stockage des fichiers

Aucun fichier stocké. L'affichage des abaques est entièrement rendu côté Vue à partir des données structurées de `AbaqueDonnee` — pas d'image ni de schéma statique à héberger. Seuls les 2 abaques de type `interpolation` (flambement EC3, Terzaghi) ont un rendu graphique (Chart.js) ; les abaques `valeur_derivee`/`consultation` (classes de béton EC2, classes de bois EN 338, profilés IPE/HEA/HEB) sont présentés comme des tableaux structurés consultables (recherche/tri/filtre), pas comme des graphiques — décision du 10/09/2026, round `grilling`.

---

## 6. API — Liste des endpoints

### 6.1 Conventions générales

- Base URL : `https://api.[domaine].com/api/v1/`
- Format : JSON
- Auth : `Authorization: Bearer <token>` sur les routes protégées (JWT)
- Pagination : uniquement sur `/historique/` (`?page=1&page_size=20`, réponse `{ count, next, previous, results }`) — les autres listes (catégories, abaques) restent non paginées, catalogue trop restreint pour le justifier
- Erreurs : `{ "error": { "code": "...", "message": "...", "details": {} } }`
- Rate limiting : pas de throttling général (faible trafic attendu), throttling DRF standard sur `/auth/token/` uniquement (anti brute-force)
- API consommée exclusivement par le frontend Vue pour cette version — pas d'usage tiers prévu

### 6.2 Endpoints par ressource

#### Ressource : Categorie

| Méthode | Route | Auth | Rôle requis | Description |
|---|---|---|---|---|
| GET | `/categories/` | Non | — | Lister les catégories |
| POST | `/categories/` | Oui | admin | Créer une catégorie |
| PATCH | `/categories/{slug}/` | Oui | admin | Modifier |
| DELETE | `/categories/{slug}/` | Oui | admin | Suppression logique |

#### Ressource : Abaque

| Méthode | Route | Auth | Rôle requis | Description |
|---|---|---|---|---|
| GET | `/abaques/` | Non | — | Lister/rechercher les abaques (`?q=`, `?categorie=`) |
| GET | `/abaques/{slug}/` | Non | — | Détail d'un abaque (métadonnées) |
| GET | `/abaques/{slug}/donnees/` | Non | — | Valeurs de référence — consommées par un rendu graphique Chart.js (abaques `interpolation`) ou par un tableau structuré (autres types) |
| POST | `/abaques/` | Oui | admin | Créer un abaque |
| PATCH | `/abaques/{slug}/` | Oui | admin | Modifier métadonnées |
| DELETE | `/abaques/{slug}/` | Oui | admin | Suppression logique |
| POST / PATCH / DELETE | `/abaques/{slug}/donnees/{id}/` | Oui | admin | Gérer les valeurs de référence |

**Endpoints non-CRUD :**

| Méthode | Route | Auth | Description |
|---|---|---|---|
| POST | `/abaques/{slug}/calculer/` | Non | Exécute l'interpolation/valeur dérivée/optimiseur selon `type_interaction` ; payload = paramètres d'entrée, réponse = résultat + position sur graphe ; historique auto-enregistré si utilisateur authentifié |

#### Ressource : Historique

| Méthode | Route | Auth | Description |
|---|---|---|---|
| GET | `/historique/` | Oui | Lister l'historique de l'utilisateur connecté (paginé) |
| DELETE | `/historique/{id}/` | Oui | Retirer une entrée |

#### Ressource : Signalement

| Méthode | Route | Auth | Rôle requis | Description |
|---|---|---|---|---|
| POST | `/signalements/` | Non | — | Signaler un abaque manquant |
| GET | `/signalements/` | Oui | admin | Lister les signalements |
| PATCH | `/signalements/{id}/` | Oui | admin | Changer le statut |

#### Ressource : Utilisateur (gestion admin)

| Méthode | Route | Auth | Rôle requis | Description |
|---|---|---|---|---|
| GET | `/utilisateurs/` | Oui | admin | Lister les comptes |
| PATCH | `/utilisateurs/{id}/` | Oui | admin | Modifier rôle / désactiver |

### 6.3 Endpoints publics (authentification)

| Méthode | Route | Description |
|---|---|---|
| POST | `/auth/register/` | Créer un compte (email + mot de passe) |
| POST | `/auth/token/` | Connexion — retourne access + refresh JWT |
| POST | `/auth/token/refresh/` | Rafraîchir le token |

---

## 7. Interfaces utilisateur

### 7.1 Liste des vues

| Vue | Route frontend | Auth requise | Description |
|---|---|---|---|
| Accueil | `/` | Non | Catégories + recherche rapide |
| Liste abaques | `/abaques?categorie=&q=` | Non | Résultats filtrés/recherchés |
| Détail abaque | `/abaques/{slug}` | Non | Rendu graphique Chart.js (abaques `interpolation`) ou tableau structuré (autres types) + formulaire de calcul + résultat |
| Connexion | `/connexion` | Non | Compte optionnel |
| Inscription | `/inscription` | Non | Compte optionnel |
| Historique | `/historique` | Oui | Abaques récemment consultés |
| Administration | `/admin` (Django Admin natif, hors SPA Vue) | Oui (admin) | Gestion du contenu et des comptes — pas de vue Vue dédiée |

### 7.2 Flux utilisateurs principaux

**Flux consultation + calcul :**
1. L'étudiant arrive sur `/abaques/{slug}`
2. Le système charge les métadonnées et les `AbaqueDonnee` de l'abaque, puis les affiche soit en graphique Chart.js (abaques `interpolation`), soit en tableau structuré (autres types)
3. L'étudiant saisit sa valeur/paramètre dans le formulaire de calcul
4. Le système appelle `POST .../calculer/`, affiche le résultat (avec repère positionné sur le graphique pour les abaques `interpolation`) ; l'historique est mis à jour automatiquement si l'utilisateur est connecté
5. L'étudiant copie le résultat en un clic (Should Have)

### 7.3 États d'interface à gérer

Pour la vue Détail abaque (la plus critique) :
- **Chargement** : squelette/spinner pendant le fetch des données de l'abaque
- **Vide** : abaque sans `AbaqueDonnee` renseignée (contenu pas encore rempli par l'admin) → message clair
- **Erreur** : paramètre hors plage de la table (ex : angle de frottement hors plage Terzaghi) → message explicite, pas de crash
- **Succès** : résultat affiché, position sur le graphique, bouton copier

### 7.4 Responsive

Mobile et desktop, conformément au PRD (7.3) — aucune contrainte d'accessibilité spécifique identifiée.

---

## 8. Intégrations et services externes

### 8.1 Sentry

- **Type d'intégration :** appel sortant (SDK backend Django + SDK frontend Vue)
- **Flux :** capture automatique des exceptions non gérées et erreurs applicatives, envoyées au projet Sentry d'Orlando
- **Gestion des erreurs :** best effort — une indisponibilité de Sentry ne doit pas bloquer l'application (SDK non bloquant par défaut)
- **Quotas / coûts à surveiller :** quota gratuit du plan Sentry, largement suffisant au volume de trafic attendu (objectif 100 utilisateurs actifs/jour à 18 mois)
- **Clé API :** à provisionner (DSN Sentry par environnement)

Aucune autre intégration externe pour ce MVP (pas de LLM, pas de paiement, pas d'envoi d'email — cf. PRD 8.3 et décisions ci-dessus).

---

## 9. Performance et fiabilité

### 9.1 Temps de réponse cibles

| Type d'opération | Cible |
|---|---|
| Endpoints CRUD simples (listes, détails) | < 300 ms |
| Calcul (`/calculer/`) | < 500 ms |

### 9.2 Opérations asynchrones

Aucune — tous les calculs sont synchrones et déterministes (PRD 8.4).

### 9.3 Cache

Aucune stratégie de cache prévue pour ce MVP — catalogue restreint et trafic trop faible pour le justifier.

### 9.4 Disponibilité cible

Best effort, aucun SLA — cohérent avec le PRD (8.1).

### 9.5 Monitoring et logs

Sentry pour la capture d'erreurs backend et frontend ; logs applicatifs de base fournis par Fly.io.

---

## 10. Déploiement et environnements

### 10.1 Environnements

| Environnement | URL | Usage |
|---|---|---|
| dev | localhost | Développement local |
| prod | [url à définir] | Production, hébergée sur Fly.io |

Pas d'environnement `staging` séparé pour cette version — solo dev, périmètre restreint.

### 10.2 Processus de déploiement

Manuel via `fly deploy` — pas de pipeline CI/CD pour ce MVP, cohérent avec le délai serré et le caractère de projet-test.

### 10.3 Migrations BDD

Automatiques : `python manage.py migrate` exécuté via le `release_command` de `fly.toml`, à chaque déploiement.

### 10.4 Backup

Géré par Fly Postgres (snapshots automatiques) — fréquence et rétention par défaut de la plateforme, pas de politique spécifique pour ce MVP.

### 10.5 Variables d'environnement

`.env` en local, `fly secrets set` par environnement en production.

---

## 11. Décisions différées

Deux décisions ont été tranchées le 10/09/2026 via un round du skill `grilling` (voir aussi `Architecture-Decoupage.md`) : le rendu graphique est limité aux 2 abaques `interpolation` via Chart.js/vue-chartjs/chartjs-plugin-annotation, et la combinaison de barres HA est reportée après le partage informel. Il reste :

| # | Décision | Impact | Échéance suggérée |
|---|---|---|---|
| 1 | Reformulation du PRD (section 12, Won't Have) pour distinguer explicitement le rôle admin technique (gestion plateforme, introduit dans cette DTS) du rôle enseignant/pédagogique exclu | Documentation (PRD) | Prochaine itération du PRD |
| 2 | Choix définitif entre manager Django custom et `django-safedelete` pour la suppression logique généralisée | Backend | Avant le démarrage du développement du modèle de données |
| 3 | Récupération de mot de passe oublié — explicitement absente du MVP ; à revisiter si les premiers retours utilisateurs le demandent | Backend, Frontend | Après le partage informel (~07/10/2026) |
| 4 | Sources normatives des abaques encore à recouper avec les textes officiels avant digitalisation (risque R2 du PRD) | Backend (Moteur de calcul) | Avant mise en ligne de chaque abaque — voir `Sources-Abaques-MVP.md` |

---

*Document généré le 10/09/2026 — à réviser à chaque itération majeure du produit.*
