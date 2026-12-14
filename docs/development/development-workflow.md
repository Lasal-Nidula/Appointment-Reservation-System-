# BookSync — Development Workflow

**Audience:** the five BookSync students
**Branch model:** protected `main` + five permanent `feature/*` branches
**Goal:** integrate five parallel workstreams without overwriting each other

Read [CONTRIBUTING.md](../../CONTRIBUTING.md) and
[team-responsibilities.md](../team/team-responsibilities.md) before making changes.

---

## 1. Branch model

| Branch | Owner | Purpose |
| --- | --- | --- |
| `main` | Team Leader | Protected integration branch; always runnable |
| `feature/backend-core` | Student 1 | Core, database, infrastructure, integration |
| `feature/auth-business` | Student 2 | Auth, users, business/tenant |
| `feature/employee-services` | Student 3 | Employees, availability, services |
| `feature/appointments` | Student 4 | Customers, appointments, scheduling |
| `feature/frontend-dashboard` | Student 5 | Frontend and analytics |

The Team Leader creates the branches once. Do not create alternative long-lived branches.
Short-lived hotfix branches require Team Leader approval, use `hotfix/<scope>`, and are
deleted after merging.

`main` is protected: pull request required, at least one Team Leader approval, stale
approvals dismissed, force pushes and deletion disabled.

---

## 2. Prerequisites

| Tool | Version | Check |
| --- | --- | --- |
| Git | 2.40+ | `git --version` |
| Docker Desktop / Engine + Compose v2 | Current | `docker compose version` |
| Python | 3.12 or 3.13 | `python3 --version` |
| Node.js | 20+ (22/24 tested) | `node --version` |
| npm | 10+ | `npm --version` |

Optional: `mongosh` and `redis-cli` locally, though Compose-execed versions are enough.

Ports used locally: `5173` (frontend), `8000` (API), `27017` (MongoDB), `6379` (Redis).
Override them in the root `.env` with `WEB_PORT`, `API_PORT`, `MONGO_PORT`, `REDIS_PORT`.

---

## 3. First-time setup

### 3.1 Clone and enter the repository

```bash
git clone <repository-url>
cd Appointment-Reservation-System-
git fetch origin
git branch -a
```

### 3.2 Switch to your own branch

```bash
git switch --create feature/auth-business origin/feature/auth-business
git branch --show-current
```

Never work directly on `main` or on another student's branch.

### 3.3 Create local environment files

```bash
cp .env.example .env
cp frontend/.env.example frontend/.env.local
```

- Root `.env` feeds Docker Compose and the backend.
- `frontend/.env.local` feeds Vite during local frontend development.
- Both files are ignored by Git. Never commit real credentials.

Generate a strong JWT secret for any shared or deployed environment:

```bash
openssl rand -hex 32
```

### 3.4 Install dependencies

Backend:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
cd ..
```

Frontend:

```bash
cd frontend
npm ci
cd ..
```

Use `npm install` only when intentionally changing dependencies, then commit the updated
`package-lock.json`.

---

## 4. Running the stack

### Option A — Full Docker Compose stack (recommended for integration)

```bash
docker compose config --quiet
docker compose up --build
```

| Service | URL |
| --- | --- |
| Frontend | http://localhost:5173 |
| API | http://localhost:8000 |
| Swagger UI | http://localhost:8000/docs |
| Health | http://localhost:8000/api/v1/health |

The frontend container uses Vite's dev server and mounts the local `frontend/` directory.
The API container mounts `backend/` and runs Uvicorn with reload. MongoDB and Redis use
persistent named volumes.

Stop without deleting data:

```bash
docker compose down
```

Delete local volumes only when the team agrees:

```bash
docker compose down -v
```

### Option B — Infrastructure in Docker, apps locally

```bash
docker compose up -d mongo redis
```

Backend:

```bash
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

Frontend, in a second terminal:

```bash
cd frontend
npm run dev
```

This is the usual loop for backend/frontend development with fast reloads.

### Optional Celery worker

```bash
docker compose --profile workers up -d worker
docker compose logs -f worker
```

No reminder task is implemented in the foundation; the worker only establishes readiness.

---

## 5. Environment variables

Root `.env` keys (see `.env.example` for all defaults):

| Variable | Consumer | Notes |
| --- | --- | --- |
| `ENVIRONMENT` | backend | `local`, `development`, `staging`, `production`, `test` |
| `DEBUG` | backend | Must be `false` in production |
| `LOG_LEVEL` | backend | `CRITICAL` … `DEBUG` |
| `MONGODB_URL` | backend | Compose overrides with `mongodb://mongo:27017` |
| `MONGODB_DB` | backend | Default `booksync` |
| `REDIS_URL` | backend/worker | Compose overrides with `redis://redis:6379/0` |
| `JWT_SECRET_KEY` | backend | Minimum 32 characters |
| `CORS_ORIGINS` | backend | Comma-separated browser origins |
| `SMTP_*` | worker | Reminder foundation only |
| `VITE_API_BASE_URL` | frontend Container | e.g. `http://localhost:8000/api/v1` |

Rules:

- `VITE_*` values are public and embedded in the browser bundle. Never put secrets there.
- Production settings reject the default JWT secret and `DEBUG=true`.
- Do not add a new environment variable without updating `.env.example` and this table.
- Docker Compose interpolates the root `.env`; Vite reads `frontend/.env.local` locally.

---

## 6. Daily development loop

Start from your own branch:

```bash
git fetch origin
git switch feature/<your-branch>
git rebase origin/main
git status
```

### 6.1 Backend module work

A typical endpoint addition stays inside the owner's files:

```text
backend/app/api/v1/<module>/router.py     # route + dependencies
backend/app/schemas/<module>.py           # request/response Pydantic models
backend/app/services/<module>_service.py  # business rules
backend/app/repositories/<module>_repository.py  # tenant-scoped persistence
backend/app/models/<module>.py            # Beanie document (if needed)
backend/tests/test_<module>.py            # your tests
```

The aggregator `backend/app/api/v1/router.py` is already wired. Add routes to your module
router; **do not edit the aggregator** to mount a normal endpoint.

Beanie models are auto-discovered from `backend/app/models/`. A new concrete document must:

- inherit `BaseDocument` or `TenantDocument`;
- set an explicit `Settings.name` collection name;
- use `__abstract__ = True` only on abstract bases;
- stay inside `backend/app/models/`.

No shared model registry edit is required.

### 6.2 Frontend feature work

Work inside your feature slice:

```text
frontend/src/features/<feature>/
  components/
  hooks/
  pages/
  index.ts
```

Use the shared Axios instance (`src/services/api-client.ts`), the shared error shape
(`src/lib/api-error.ts`) and TanStack Query for server state. Feature slices may import
shared UI primitives and `lib` helpers; they must not modify them without Student 5's
approval.

Route additions go through Student 5 in `src/app/router.tsx` — it is a shared file.

### 6.3 Before every commit

```bash
git status
git diff
```

Stage only intended files:

```bash
git add path/to/file1 path/to/file2
git commit -m "feat(employees): validate weekly working hours"
```

Commit format: `<type>(<scope>): <imperative summary>`.
Approved types: `feat`, `fix`, `refactor`, `test`, `docs`, `chore`, `style`, `perf`.

---

## 7. Verification commands

Run the checks that cover your change. The Team Leader will also run them on integration.

### Backend

```bash
cd backend
source .venv/bin/activate
pytest
ruff check app tests
ruff format --check app tests
```

Live check while Uvicorn is running:

```bash
curl -s http://localhost:8000/api/v1/health | python -m json.tool
```

Expected when MongoDB is reachable:

```json
{
  "status": "healthy",
  "service": "BookSync API",
  "database": "connected"
}
```

### Frontend

```bash
cd frontend
npm run typecheck
npm run build
npm run dev
```

Open http://localhost:5173 and check:

- landing page renders without console errors;
- `/login` and `/register` render;
- `/app` loads and the API health card reports the backend state;
- navigation placeholders resolve to real screens as modules land.

### Docker and data services

```bash
docker compose config --quiet
docker compose up -d mongo redis
docker compose ps
docker compose exec mongo mongosh --quiet --eval "db.adminCommand('ping').ok"
docker compose exec redis redis-cli ping
```

Expected: Compose config OK, both services healthy, Mongo returns `1`, Redis returns
`PONG`.

### Frontend production image

```bash
docker compose build frontend
docker build --target production -t booksync-frontend:prod frontend
```

The production target uses nginx and proxies `/api` to the backend (see
`frontend/nginx.conf`). Adjust the proxy target if the deployed API is a separate host.

---

## 8. Keeping your branch current

Rebase at least twice a week and immediately before opening a PR:

```bash
git fetch origin
git switch feature/<your-branch>
git rebase origin/main
```

Resolve conflicts, test, then:

```bash
git add <resolved-files>
git rebase --continue
git push --force-with-lease origin feature/<your-branch>
```

Use `--force-with-lease` only on your own feature branch. Never force-push `main` or a
teammate's branch.

If a rebase is unsafe or you cannot determine the correct combined result:

```bash
git rebase --abort
```

Then ask the Team Leader and the other owner to resolve it together.

---

## 9. Pull request workflow

### 9.1 PR checklist

- [ ] Branch rebased on latest `origin/main`.
- [ ] Only owned files changed, or shared changes approved.
- [ ] Backend tests/lint pass (if backend changed).
- [ ] Frontend typecheck/build pass (if frontend changed).
- [ ] API contract updated for request/response changes.
- [ ] Database design updated for model/index changes.
- [ ] No secrets, `.env`, local data or generated artifacts.
- [ ] UI changes include screenshots and notes on states.
- [ ] The description states what was actually run and what remains untested.

### 9.2 Open the PR

```bash
git push origin feature/<your-branch>
```

On GitHub:

- base: `main`
- compare: your feature branch
- title: same conventional format as commits
- description: use `.github/pull_request_template.md`
- reviewers: Student 1 mandatory; add the contract owner when relevant

### 9.3 Review and merge

1. Address review comments with additional commits on the same branch.
2. Rebase again if `main` moved.
3. Team Leader merges with **Squash and merge** after approval and checks.
4. Team Leader verifies integrated `main` and announces it so everyone rebases.
5. Delete temporary hotfix branches only; keep the five feature branches.

---

## 10. Handling conflicts in shared files

Shared files include:

- `backend/app/main.py`, `backend/app/api/v1/router.py`
- `backend/app/core/**`, `database/**`, `middleware/**`
- `backend/app/models/base.py`, `models/enums.py`, `schemas/common.py`
- `backend/requirements*.txt`, Dockerfiles, `docker-compose.yml`, `.env.example`
- `frontend/src/app/**`, `components/ui/**`, `lib/**`, `services/api-client.ts`
- `frontend/package.json`, `package-lock.json`, build configuration
- `docs/**`, `README.md`, `CONTRIBUTING.md`

When a conflict appears:

1. Stop and read both sides; never blindly accept “ours” or “theirs”.
2. Determine the combined correct behavior with the file owner.
3. Remove conflict markers and run the affected tests/build.
4. Continue the rebase.
5. If the conflict touches a contract or data index, escalate to the Team Leader.

Team rule: **the owner of the file leads the resolution; never discard another student's
work.**

---

## 11. Contract, schema and database changes

### API contract changes

1. Discuss with affected consumers (especially Student 5) and Student 1.
2. Update Pydantic schemas and `docs/api/api-contracts.md` in the same PR.
3. Prefer additive changes—new optional fields/endpoints—within v1.
4. Renaming/removing fields or changing semantics requires coordinated migration or v2.
5. Update frontend types/services in the same integration window.
6. Verify OpenAPI after merge: `GET /api/v1/openapi.json`.

### Database and index changes

1. Coordinate with Student 1 (index lifecycle) and the document owner.
2. Add new indexes with new names; do not silently change an existing index's meaning.
3. Test against a fresh database and an existing one.
4. Keep documents backward-compatible: add optional fields, backfill, then enforce in code.
5. Dropping an index or collection requires explicit Team Leader approval.
6. Remember: local `mongo:7` standalone does not support multi-document transactions.
   Decide and document the booking-concurrency approach before implementing Student 4's
   transaction logic.

### Dependency changes

Adding a Python or npm dependency requires Team Leader approval. Update the requirements
file or `package.json` plus the lockfile in a dedicated commit. Never hand-edit
`package-lock.json`.

---

## 12. Testing expectations

| Area | Minimum |
| --- | --- |
| Shared backend core | Unit tests for config, security, health and models |
| Auth/business | Registration/login/token/RBAC/tenant tests |
| Employees/services | Validation, uniqueness, assignment and tenant tests |
| Appointments/customers | Overlap/concurrency, status transitions, cancellation, tenant tests |
| Analytics | Aggregation correctness, currency separation and tenant tests |
| Frontend | Critical-flow manual checks plus typecheck/build; add tests where practical |

Test against a local database only. Never point tests at a shared or production database.
Do not mark a feature complete without running the relevant commands and stating the result.

---

## 13. Working with database state

Start/stop local data services:

```bash
docker compose up -d mongo redis
docker compose ps
docker compose logs -f mongo
```

Inspect the database:

```bash
docker compose exec mongo mongosh booksync --quiet --eval "db.getCollectionNames()"
docker compose exec mongo mongosh booksync --quiet --eval "db.appointments.getIndexes()"
```

Reset local data only with team agreement:

```bash
docker compose down -v
```

Never run `dropDatabase`, delete volumes or truncate collections on a shared environment.

---

## 14. Deployment handoff

The Team Leader owns deployment. The expected topology is:

- backend image with `ENVIRONMENT=production`, `DEBUG=false`, strong `JWT_SECRET_KEY`,
  managed `MONGODB_URL`, managed `REDIS_URL`, correct `CORS_ORIGINS`;
- optional worker service using the same image and a Celery start command;
- frontend production image (nginx) or static build with `VITE_API_BASE_URL` pointing at the
  public API base;
- MongoDB authentication enabled (unlike local Compose).

Before deployment:

```bash
cd backend && pytest && ruff check app tests
cd ../frontend && npm run typecheck && npm run build
cd .. && docker compose config --quiet
```

After deployment:

```bash
curl -fsS https://<api-host>/api/v1/health
```

Do not deploy from an unmerged or unverified branch.

---

## 15. Troubleshooting

| Symptom | Fix |
| --- | --- |
| Backend exits with MongoDB connection errors | Start MongoDB first (`docker compose up -d mongo`), verify `MONGODB_URL`, check container logs |
| Health returns 503 / `database: disconnected` | MongoDB is unavailable or misconfigured |
| Frontend says API unavailable | Start backend on port 8000; check `VITE_API_BASE_URL` |
| CORS error | Add the browser origin to `CORS_ORIGINS`, restart backend |
| Port already allocated | Change `API_PORT`, `WEB_PORT`, `MONGO_PORT` or `REDIS_PORT` in root `.env` |
| `npm ci` fails | Ensure `package-lock.json` is committed; run `npm install` to regenerate |
| Docker daemon connection error | Start Docker Desktop and wait for it to become ready |
| Model not registered | Confirm it inherits a base document, is concrete, and lives in `app/models/` |
| Route missing | Add it to your module router; the aggregator is already wired |
| Rebase conflicts in shared files | Stop, involve the file owner and Team Leader, test resolution |

If a command fails, capture the exact error and the command used. Do not guess or report an
untested result as passing.
