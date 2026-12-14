# BookSync

**Appointment & Reservation Management System** — a multi-tenant SaaS foundation for
salons, medical clinics, consultants, beauty businesses and other appointment-based
service providers.

Built as a university team project by **exactly five students**: one Team Leader and
four Team Members, each working on an independent Git branch.

> **Status: foundation build v0.1.0.** The architecture, health endpoint, database
> conventions, shared security utilities, frontend shell and Docker infrastructure are
> implemented. Business modules (auth, employees, services, appointments, customers,
> analytics) are intentionally left for their assigned owners.

---

## Table of contents

- [What is implemented](#what-is-implemented)
- [Technology stack](#technology-stack)
- [Architecture at a glance](#architecture-at-a-glance)
- [Repository structure](#repository-structure)
- [Quick start with Docker](#quick-start-with-docker)
- [Local development](#local-development)
- [Environment configuration](#environment-configuration)
- [Verification commands](#verification-commands)
- [Team and branch ownership](#team-and-branch-ownership)
- [Shared files (coordination required)](#shared-files-coordination-required)
- [Documentation](#documentation)
- [Railway deployment notes](#railway-deployment-notes)
- [Troubleshooting](#troubleshooting)

---

## What is implemented

| Area | Status |
| --- | --- |
| FastAPI app factory, config, CORS, logging, error envelope, request IDs | ✅ Implemented |
| MongoDB + Beanie lifecycle with automatic document discovery | ✅ Implemented |
| Redis client foundation and optional Celery worker | ✅ Implemented |
| `GET /api/v1/health` with database readiness | ✅ Implemented |
| Six Beanie documents + tenant/index conventions | ✅ Foundation models |
| JWT/password utilities for the auth owner | ✅ Foundation utilities |
| Module routers for auth, businesses, employees, services, appointments, customers, analytics | ✅ Mounted, intentionally empty |
| React + TypeScript + Vite + Tailwind + shadcn-style UI shell | ✅ Implemented |
| Landing page, login/register UI, dashboard shell and module placeholders | ✅ Implemented |
| Axios client, TanStack Query provider, health status integration | ✅ Implemented |
| Dockerfiles, Compose stack, persistent Mongo/Redis volumes, health checks | ✅ Implemented |
| Registration, login, scheduling, analytics business logic | ⛔ Not implemented (owned by modules) |
| Reminder emails, double-booking algorithm, revenue reports | ⛔ Not implemented (design documented) |

---

## Technology stack

| Layer | Technology |
| --- | --- |
| Backend | Python 3.12+, FastAPI, Pydantic v2, Beanie ODM, Motor |
| Data | MongoDB 7, Redis 7 |
| Security | JWT (PyJWT), bcrypt/passlib helpers |
| Background jobs | Celery + Redis |
| Frontend | React 18, TypeScript, Vite, Tailwind CSS, shadcn/ui conventions |
| Frontend data | React Router, TanStack Query, Axios |
| Infrastructure | Docker, Docker Compose, Railway-compatible images |

---

## Architecture at a glance

BookSync uses a **modular monolith**: one deployable FastAPI service containing
independently owned feature modules. This keeps local development and deployment simple
while preserving strong module boundaries for parallel student work.

```text
React SPA (feature-sliced)
        │  JSON over /api/v1, Bearer JWT
        ▼
FastAPI modular monolith
  ├── api/v1/<module>/router.py     HTTP contracts
  ├── services/<module>_service.py Business rules
  ├── repositories/                 Tenant-scoped persistence
  ├── models/<module>.py            Beanie documents
  └── schemas/<module>.py           Pydantic schemas
        │
        ├── MongoDB (Beanie)  ← tenant data, business_id scoped
        └── Redis             ← cache, rate limits, Celery broker
                │
        Celery worker (reminders / deferred jobs)
```

Detailed design: [docs/architecture/system-architecture.md](docs/architecture/system-architecture.md).

---

## Repository structure

```text
.
├── backend/
│   ├── app/
│   │   ├── api/v1/
│   │   │   ├── auth/ businesses/ employees/ services/
│   │   │   ├── appointments/ customers/ analytics/ health/
│   │   │   └── router.py              # pre-wired; shared
│   │   ├── core/                      # config, security, errors, logging
│   │   ├── database/                  # Mongo/Beanie/Redis lifecycle
│   │   ├── middleware/                # request id + access logging
│   │   ├── models/                    # Beanie documents
│   │   ├── schemas/                   # Pydantic schemas
│   │   ├── repositories/              # persistence layer
│   │   ├── services/                  # business logic layer
│   │   ├── utils/                     # shared helpers
│   │   ├── workers/                   # Celery app + placeholder task
│   │   └── main.py
│   ├── tests/
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   ├── pyproject.toml
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── app/                       # providers + router
│   │   ├── components/ui/             # shadcn-style primitives
│   │   ├── components/shared/
│   │   ├── features/                  # seven feature slices
│   │   ├── hooks/
│   │   ├── layouts/
│   │   ├── lib/                       # env, api errors, formatting
│   │   ├── pages/
│   │   ├── services/                  # Axios client + domain services
│   │   └── types/
│   ├── Dockerfile
│   ├── nginx.conf                     # production target
│   └── package.json
├── infrastructure/docker/             # Docker documentation/assets
├── docs/
│   ├── architecture/
│   ├── api/
│   ├── database/
│   ├── development/
│   └── team/
├── docker-compose.yml
├── .env.example
└── CONTRIBUTING.md
```

---

## Quick start with Docker

### Prerequisites

- Docker Desktop (or Docker Engine + Compose v2)
- ~4 GB free RAM recommended
- Ports `5173`, `8000`, `27017`, `6379` available

### Start the full stack

```bash
cp .env.example .env
docker compose up --build
```

Services:

| Service | URL | Notes |
| --- | --- | --- |
| Frontend | http://localhost:5173 | Vite dev server |
| API | http://localhost:8000 | FastAPI |
| API docs | http://localhost:8000/docs | Swagger UI |
| Health | http://localhost:8000/api/v1/health | Docker health probe |
| MongoDB | `mongodb://localhost:27017` | Persistent `mongo_data` volume |
| Redis | `redis://localhost:6379/0` | Persistent `redis_data` volume |

Expected health response:

```json
{
  "status": "healthy",
  "service": "BookSync API",
  "database": "connected"
}
```

Optional Celery worker:

```bash
docker compose --profile workers up -d worker
docker compose logs -f worker
```

Stop the stack:

```bash
docker compose down        # keep database volumes
docker compose down -v     # delete local data
```

---

## Local development

### 1. Start infrastructure only

```bash
cp .env.example .env
docker compose up -d mongo redis
```

### 2. Backend

```bash
cd backend
python3.12 -m venv .venv          # Python 3.13 also works
source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload --port 8000
```

The backend reads `backend/.env` first, then the repository-root `.env`.
With the root `.env` present, `mongodb://localhost:27017` and Redis work.

### 3. Frontend

```bash
cd frontend
npm ci
cp .env.example .env.local
npm run dev
```

Open http://localhost:5173.

### 4. Verify integration

- http://localhost:5173 — landing page
- http://localhost:5173/app — dashboard shell; the “API health” card calls the backend
- curl http://localhost:8000/api/v1/health

---

## Environment configuration

Copy [`.env.example`](.env.example) to `.env`. Never commit the real `.env`.

| Variable | Default | Owner / consumer | Purpose |
| --- | --- | --- | --- |
| `ENVIRONMENT` | `local` | backend | `local`, `development`, `staging`, `production`, `test` |
| `DEBUG` | `true` | backend | Must be `false` in production |
| `LOG_LEVEL` | `INFO` | backend | Root logging level |
| `DEFAULT_TIMEZONE` | `UTC` | backend | Fallback IANA timezone |
| `MONGODB_URL` | `mongodb://localhost:27017` | backend | MongoDB connection string |
| `MONGODB_DB` | `booksync` | backend | Database name |
| `MONGODB_CONNECT_RETRIES` | `10` | backend | Startup retry count |
| `MONGODB_CONNECT_RETRY_DELAY` | `2` | backend | Seconds between retries |
| `REDIS_URL` | `redis://localhost:6379/0` | backend/worker | Cache + Celery broker |
| `JWT_SECRET_KEY` | dev-only value | backend | **Must change**; ≥32 chars |
| `JWT_ALGORITHM` | `HS256` | backend | Token signing algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `30` | backend | Access token TTL |
| `REFRESH_TOKEN_EXPIRE_DAYS` | `7` | backend | Refresh token TTL |
| `PASSWORD_HASH_ROUNDS` | `12` | backend | bcrypt cost |
| `CORS_ORIGINS` | `http://localhost:5173,...` | backend | Comma-separated allowed origins |
| `VITE_API_BASE_URL` | `http://localhost:8000/api/v1` | frontend | Browser-visible API base URL |

Frontend variables must start with `VITE_` to be exposed to the browser. They are
**public**; never put secrets in them.

Generate a production secret:

```bash
openssl rand -hex 32
```

---

## Verification commands

### Backend

```bash
cd backend
source .venv/bin/activate

pytest                                  # unit/foundation tests
ruff check app tests                    # lint
ruff format --check app tests           # formatting
uvicorn app.main:app --reload --port 8000
curl -s http://localhost:8000/api/v1/health | python -m json.tool
```

### Frontend

```bash
cd frontend
npm ci
npm run typecheck
npm run build
npm run dev
```

### Docker and database

```bash
docker compose config --quiet
docker compose up -d mongo redis
docker compose ps
docker compose exec mongo mongosh --quiet --eval "db.adminCommand('ping')"
docker compose exec redis redis-cli ping
```

---

## Team and branch ownership

Exactly **five students**: Student 1 is the **Team Leader**; Students 2–5 are Team Members.

| Student | Role | Branch | Module ownership |
| --- | --- | --- | --- |
| Student 1 | Team Leader | `feature/backend-core` | Backend core, DB/Beanie, Redis, Docker, API versioning, errors, logging, integration, reviews |
| Student 2 | Team Member | `feature/auth-business` | Auth, JWT, RBAC, users, business profile/settings, tenant management |
| Student 3 | Team Member | `feature/employee-services` | Employees, roles, working hours, leave, services, pricing, assignments |
| Student 4 | Team Member | `feature/appointments` | Customers, appointments, scheduling, cancellation, concurrency, time zones |
| Student 5 | Team Member | `feature/frontend-dashboard` | React architecture, UI, pages, dashboard, calendar, analytics UI + read models, API integration |

The Team Leader creates these branches; the repository does **not** create or switch
branches automatically. Direct commits to `main` are prohibited. See
[CONTRIBUTING.md](CONTRIBUTING.md) and
[docs/team/team-responsibilities.md](docs/team/team-responsibilities.md).

---

## Shared files (coordination required)

These files may be touched by multiple branches and require team agreement before
merging:

- `backend/app/main.py`, `backend/app/api/v1/router.py`
- `backend/app/core/**`, `backend/app/database/**`, `backend/app/middleware/**`
- `backend/app/models/base.py`, `backend/app/models/enums.py`, `backend/app/schemas/common.py`
- `backend/requirements.txt`, `backend/requirements-dev.txt`, `backend/Dockerfile`
- `frontend/package.json`, `frontend/package-lock.json`, `frontend/vite.config.ts`
- `frontend/src/app/router.tsx`, `frontend/src/app/providers.tsx`
- `frontend/src/components/ui/**`, `frontend/src/lib/**`, `frontend/src/services/api-client.ts`
- `docker-compose.yml`, `.env.example`
- `docs/**`, `README.md`, `CONTRIBUTING.md`

The API aggregator is pre-wired and Beanie models are auto-discovered specifically to
avoid routine edits to shared registries.

---

## Documentation

- [System architecture](docs/architecture/system-architecture.md)
- [Database design](docs/database/database-design.md)
- [API contracts](docs/api/api-contracts.md)
- [Team responsibilities](docs/team/team-responsibilities.md)
- [Development workflow](docs/development/development-workflow.md)
- [Contributing guide](CONTRIBUTING.md)
- [Docker notes](infrastructure/docker/README.md)

---

## Railway deployment notes

The backend image is Railway-compatible: it honours `$PORT` and is stateless.

1. **MongoDB** — add Railway MongoDB; copy its `MONGO_URL` into the backend service as
   `MONGODB_URL`.
2. **Redis** — add Railway Redis; set `REDIS_URL`.
3. **Backend** — deploy with root directory `backend`. Set `ENVIRONMENT=production`,
   `DEBUG=false`, a strong `JWT_SECRET_KEY`, and `CORS_ORIGINS` containing the frontend
   origin. Railway injects `PORT`.
4. **Worker** — optional service using the same image; start command:
   `celery -A app.workers.celery_app.celery_app worker --loglevel=info`.
5. **Frontend** — build with `VITE_API_BASE_URL=https://<backend-domain>/api/v1`.
   Either deploy `frontend` with the Docker `production` target (nginx + `/api` proxy)
   or as a static build. If proxy and API are separate Railway services, update
   `frontend/nginx.conf` `proxy_pass` to the backend private URL.

MongoDB is unauthenticated in local Compose by design; use managed credentials in
production.

---

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| Backend exits: “Could not connect to MongoDB” | Start Mongo first: `docker compose up -d mongo`; check `MONGODB_URL` |
| Health returns 503 / `database: disconnected` | Mongo is down or credentials are wrong |
| Frontend shows API unavailable | Backend not running on port 8000, or `VITE_API_BASE_URL` wrong |
| CORS error in browser | Add the frontend origin to `CORS_ORIGINS` and restart backend |
| Port already in use | Set `API_PORT`, `WEB_PORT`, `MONGO_PORT`, `REDIS_PORT` in `.env` |
| `npm ci` fails | Run `npm install` once to regenerate the lockfile, then commit it |
| Beanie model not registered | Ensure the class inherits `BaseDocument`/`TenantDocument` and lives in `app/models/*.py` |

---

## Project constraints

- Do not implement business logic outside the owning module.
- Do not commit directly to `main`.
- Do not create or switch branches automatically; the Team Leader owns branch setup.
- Do not commit secrets, `.env` files, `node_modules` or `.venv`.
- All API changes follow [docs/api/api-contracts.md](docs/api/api-contracts.md).

BookSync is a university project foundation. It is not production-ready until the five
feature modules are implemented, reviewed and integrated.
