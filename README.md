# Abaques BTP *(nom provisoire)*

Outil de consultation d'abaques et de calcul pour le BTP (béton, bois, profilés, flambement EC3, Terzaghi).

Projet interne, solo dev (Orlando). Voir la documentation de cadrage dans [`docs/Abaques-BTP-docs/`](docs/Abaques-BTP-docs/) :

- [PRD](docs/Abaques-BTP-docs/PRD_Abaques-BTP.md)
- [DTS](docs/Abaques-BTP-docs/DTS_Abaques-BTP_2026-09-10.md)
- [Architecture & découpage](docs/Abaques-BTP-docs/Architecture_Decoupage_Abaques-BTP_2026-09-10.md)
- [Planning & budget](docs/Abaques-BTP-docs/Planning_Budget_Abaques-BTP_2026-09-10.md)
- [Registre des écarts](docs/Abaques-BTP-docs/Registre_Ecarts_Abaques-BTP.md)
- [Sources des abaques (MVP)](docs/Abaques-BTP-docs/Sources-Abaques-MVP.md)

## Stack

Django + DRF (backend), Vue.js (frontend), PostgreSQL, déploiement Fly.io.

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

Fly.io, un `fly.toml` par service (`backend/fly.toml`, `frontend/fly.toml`) — voir DTS section 10. Secrets via `fly secrets set`, jamais commités.

## Statut

En cours de développement — MVP visé pour le 30/09/2026. Voir le [planning](docs/Abaques-BTP-docs/Planning_Budget_Abaques-BTP_2026-09-10.md) pour le détail des lots et jalons.
