# Abaques BTP

> **EN** · Interactive library of civil-engineering charts (abaques) and standard tables, with built-in calculation, for engineering students in French-speaking West Africa.
> **FR** · Bibliothèque interactive d'abaques et de tableaux normalisés du génie civil, avec calcul intégré, pour les étudiants d'Afrique de l'Ouest francophone.

![Django](https://img.shields.io/badge/Django-DRF-092E20?logo=django) ![Vue](https://img.shields.io/badge/Vue_3-TypeScript-4FC08D?logo=vuedotjs) ![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white) ![Fly.io](https://img.shields.io/badge/deploy-Fly.io-8b5cf6) ![Status](https://img.shields.io/badge/status-MVP_in_progress-orange)

## Preview / Aperçu

| Chart with calculation · Abaque et calcul | Home · Accueil |
| :---: | :---: |
| ![Chart detail with interpolation](docs/screenshots/chart-detail.jpg) | ![Home page with categories](docs/screenshots/home.jpg) |

*Validated design mockups from [`design/`](design/). The MVP is being built from them. · Maquettes validées du dossier [`design/`](design/), base du MVP en cours.*

## English

### The problem
Civil-engineering students look up values in charts and tables (steel sections, concrete classes, soil properties, steel profiles) that only exist as scanned PDFs or paper. They read curves by eye and interpolate mentally: slow and error-prone.

### What it does
- **Searchable catalogue** of charts and standard tables, filterable by domain (concrete, timber, steel, geotechnics)
- **Interactive charts**: read a value precisely instead of by eye, with automatic interpolation
- **Calculation modules** next to the charts: EC3 steel buckling, Terzaghi bearing capacity, concrete and timber checks
- **User accounts and history** (JWT auth), plus error reporting on any chart

### How it is built
- **Backend**: Django + Django REST Framework, PostgreSQL, JWT (SimpleJWT), 6 domain apps (`catalogue`, `calcul`, `comptes`, `historique`, `signalements`, `core`), ~70 automated tests
- **Frontend**: Vue 3 + TypeScript, Pinia, Vue Router, Chart.js
- **Delivery**: Docker, one Fly.io app per service, secrets never committed
- **Engineering process**: the project was run end to end with a written spec chain (PRD → architecture → technical spec → planning → deviation log), all available in [`docs/`](docs/Abaques-BTP-docs/)

## Français

**Le problème :** les étudiants consultent des abaques en PDF scannés et lisent les courbes à l'œil, avec une interpolation mentale lente et source d'erreurs.

**La solution :** un catalogue d'abaques consultable, des graphiques interactifs avec interpolation automatique, et des modules de calcul (flambement EC3, Terzaghi, béton, bois) à côté des abaques. Comptes utilisateurs, historique et signalement d'erreurs.

**Méthode :** projet mené avec une chaîne documentaire complète (PRD, architecture, DTS, planning, registre des écarts), consultable dans [`docs/`](docs/Abaques-BTP-docs/).

---

## Développement local

**Backend**

```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py runserver
```

Ou via Docker (backend + PostgreSQL) : `docker compose up --build` depuis la racine.

**Frontend**

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

## Déploiement

Fly.io, un `fly.toml` par service (`backend/fly.toml`, `frontend/fly.toml`), voir DTS section 10. Secrets via `fly secrets set`, jamais commités.

## Statut

MVP en cours de développement. Voir le [planning](docs/Abaques-BTP-docs/Planning_Budget_Abaques-BTP_2026-09-10.md) pour le détail des lots et jalons.

## Author / Auteur

**Orlando DODAHO**, civil engineer and fullstack / AI developer (Cotonou, Bénin).
Ingénieur génie civil et développeur fullstack / IA. [Profil GitHub](https://github.com/Orney2009)
