# Contributing to BookSync

This repository is developed by **exactly five students**: **one Team Leader**
(Student 1) and **four Team Members** (Students 2–5). Each student owns one Git
branch and one feature area. This guide is mandatory for everyone.

If a rule here conflicts with a decision made in a team meeting, document the
decision in `docs/team/team-responsibilities.md` and open a Pull Request.

---

## 1. Team and branch allocation

| Student | Role | Branch | Owned area |
| --- | --- | --- | --- |
| Student 1 | **Team Leader** | `feature/backend-core` | Backend/FastAPI core, MongoDB/Beanie, Redis, Docker, shared backend infrastructure, API versioning, error handling, logging, CORS, integration, reviews, deployment |
| Student 2 | Team Member | `feature/auth-business` | Registration/login/JWT/password reset/RBAC, users, business registration, business profile, business settings, tenant management |
| Student 3 | Team Member | `feature/employee-services` | Employees, employee roles, working hours, availability, leave, services, pricing, duration, employee-service assignment |
| Student 4 | Team Member | `feature/appointments` | Customers, appointments, cancellation, rescheduling, status, availability, scheduling algorithm, double-booking prevention, time zones, booking history |
| Student 5 | Team Member | `feature/frontend-dashboard` | React architecture, TypeScript, UI components, all frontend interfaces, dashboard, calendar UI, analytics dashboard/revenue charts, API integration, analytics read models |

`main` is the protected integration branch. The five `feature/*` branches are the only
development branches.

**The Team Leader creates the branches.** This foundation does **not** create, switch or
delete any branch automatically. Do not create alternative long-lived branches such as
`dev`, `student1`, or `feature/student-work`.

---

## 2. Branch naming rules

- Format: `feature/<lowercase-hyphenated-scope>`
- Only these names are approved:
  - `feature/backend-core`
  - `feature/auth-business`
  - `feature/employee-services`
  - `feature/appointments`
  - `feature/frontend-dashboard`
- Short-lived hotfix branches may be used for emergencies **only after approval** from the
  Team Leader, e.g. `hotfix/health-check-timeout`. They must be merged via PR and deleted.
- Never commit directly to `main`.

---

## 3. One-time Team Leader setup (no automatic branch creation)

After reviewing the foundation files, the Team Leader initializes Git:

```bash
# From the repository root
git status
git add .
git commit -m "chore: initialize BookSync foundation"

# Connect GitHub (replace with the real repository URL)
git remote add origin https://github.com/<org>/<repo>.git
git branch -M main
git push -u origin main
```

Create the five student branches from `main`:

```bash
for branch in \
  feature/backend-core \
  feature/auth-business \
  feature/employee-services \
  feature/appointments \
  feature/frontend-dashboard
do
  git branch "$branch" main
  git push -u origin "$branch"
done

git branch -a
```

> The loops above are run manually by the Team Leader. The AI foundation does not
> execute them.

Then configure GitHub:

1. **Settings → Branches → Add branch protection rule** for `main`.
2. Require a pull request before merging.
3. Require at least **1 approval** (Team Leader reviews every PR).
4. Require status checks to pass (if CI is enabled).
5. Dismiss stale approvals when new commits are pushed.
6. Disallow force pushes and deletions on `main`.
7. Optionally add a CODEOWNERS file using the team's real GitHub usernames, for example:

```gitignore
# .github/CODEOWNERS (template — replace usernames)
/backend/app/api/v1/auth/        @student2
/backend/app/api/v1/businesses/  @student2
/backend/app/api/v1/employees/   @student3
/backend/app/api/v1/services/    @student3
/backend/app/api/v1/appointments/ @student4
/backend/app/api/v1/customers/   @student4
/backend/app/api/v1/analytics/   @student5
/frontend/                        @student5
/backend/app/core/                @student1
/backend/app/database/            @student1
/docker-compose.yml               @student1
```

Only add CODEOWNERS once the usernames are final; invalid usernames break review
requests.

---

## 4. Student clone and branch setup

### Clone

```bash
git clone https://github.com/<org>/<repo>.git
cd <repo>
git fetch origin
git branch -a
```

### Switch to your assigned branch

```bash
# First time: create a local tracking branch from origin
git switch --create feature/auth-business origin/feature/auth-business

# Later visits
git switch feature/auth-business
```

Verify:

```bash
git branch --show-current
git status
```

Never work on `main`. Never switch another student's branch and commit there.

---

## 5. Daily workflow

```bash
# 1. Fetch latest work and rebase your branch onto main
git fetch origin
git rebase origin/main

# 2. Work only in your owned module
#    backend: app/api/v1/<module>/, app/models/<module>.py,
#              app/schemas/<module>.py, app/services/<module>*.py,
#              app/repositories/<module>*.py, tests for your module
#    frontend: src/features/<module>/

# 3. Review your own diff
git status
git diff

# 4. Stage only your files
git add path/to/file1 path/to/file2

# 5. Commit using Conventional Commits
git commit -m "feat(employees): add weekly working-hours validation"

# 6. Push your branch
git push origin feature/employee-services
```

If the branch was already pushed and you rebased, use `git push --force-with-lease`
**only on your own feature branch**. Never force-push `main` or another student's branch.

### Keeping your branch current

```bash
git fetch origin
git rebase origin/main
# resolve conflicts, then
git add <resolved-files>
git rebase --continue
git push --force-with-lease origin feature/<your-branch>
```

Rebase at least twice a week and before opening a Pull Request. Small, frequent syncs
prevent large conflicts.

---

## 6. Commit message convention

Use **Conventional Commits**:

```
<type>(<scope>): <short imperative summary>
```

Approved types: `feat`, `fix`, `refactor`, `test`, `docs`, `chore`, `style`, `perf`.

Approved scopes: `core`, `db`, `auth`, `business`, `employees`, `services`,
`appointments`, `customers`, `analytics`, `frontend`, `infra`, `docs`, `tests`.

Examples:

```
feat(auth): add access and refresh token issuance
fix(appointments): reject overlapping active bookings for an employee
refactor(employees): move availability query into repository
test(services): cover duration and price validation
docs(api): document appointment cancellation contract
chore(infra): add Redis health check to compose
```

Rules:

- One logical change per commit.
- Do not mix formatting-only changes with behavior changes.
- Never commit secrets, `.env`, tokens, database dumps or personal data.
- Reference issues where applicable: `feat(auth): add login (closes #12)`.

---

## 7. Pull Request workflow

Every module reaches `main` through a Pull Request.

### Before opening a PR

- [ ] Your branch is rebased on the latest `origin/main`.
- [ ] Only your module's files are changed (or shared changes are agreed).
- [ ] Backend tests pass: `cd backend && pytest`
- [ ] Lint/format pass: `ruff check app tests && ruff format --check app tests`
- [ ] Frontend typecheck/build pass: `cd frontend && npm run typecheck && npm run build`
- [ ] API changes are reflected in `docs/api/api-contracts.md`.
- [ ] Database changes follow `docs/database/database-design.md`.
- [ ] No secrets, debug prints, commented-out code or unrelated formatting.
- [ ] Screenshots included for UI changes.

### Open the PR

```bash
git push origin feature/<your-branch>
```

On GitHub:

- Base branch: `main`
- Compare branch: `feature/<your-branch>`
- Title: same style as commits, e.g. `feat(appointments): booking engine foundation`
- Description: use `.github/pull_request_template.md`
- Reviewers: **Student 1 (Team Leader) is mandatory**; add the relevant API/data
  owner when your change depends on their contract.
- Link the issue/checklist and describe how the change was tested.

### Review and merge

- The Team Leader reviews architecture, tenant safety, API contract consistency,
  tests and documentation.
- Address review comments with new commits on the same branch (do not open a new PR
  for fixes).
- Rebase again if `main` moved.
- Once approved and checks pass, the Team Leader merges using **Squash and merge**.
- Delete the temporary hotfix branch after merging. Do not delete the five permanent
  feature branches unless the team changes the branch strategy intentionally.

---

## 8. Resolving merge conflicts

Conflicts usually happen in shared files or when two modules touch the same contract.

```bash
git fetch origin
git rebase origin/main
# Git stops on conflicts: "CONFLICT (content): ..."
git status
```

For each conflicted file:

1. Open the file and read **both** sides (`<<<<<<<`, `=======`, `>>>>>>>`).
2. Decide the correct combined result. Never blindly accept "ours" or "theirs".
3. Remove all conflict markers.
4. Test the affected area.
5. Continue:

```bash
git add <resolved-file>
git rebase --continue
```

If the rebase becomes unsafe or confusing:

```bash
git rebase --abort
```

Then ask the Team Leader and the other file owner to resolve it together. Do not force
push or discard another student's work.

**Escalate to the Team Leader immediately if the conflict involves:**

- `backend/app/api/v1/router.py`
- `backend/app/main.py`, `backend/app/core/**`, `backend/app/database/**`
- `backend/app/models/base.py`, `backend/app/models/enums.py`
- `frontend/src/app/router.tsx`, `frontend/src/app/providers.tsx`
- `docker-compose.yml`, `.env.example`
- `requirements*.txt`, `package.json`, `package-lock.json`
- Shared API contracts or index definitions

---

## 9. Shared files and module boundaries

### Golden rule

> Each student changes only their assigned module unless a shared-file change is agreed
> by the team and reviewed by the owner.

### Module boundaries

| Owner | May change without extra approval | Shared with review |
| --- | --- | --- |
| Student 1 | `backend/app/core/**`, `database/**`, `middleware/**`, `main.py`, `api/v1/router.py`, `models/base.py`, `models/enums.py`, `schemas/common.py`, both Dockerfiles, `docker-compose.yml`, `.env.example` | `README.md`, `CONTRIBUTING.md`, `docs/**`, requirements files |
| Student 2 | `api/v1/auth/**`, `api/v1/businesses/**`, `models/user.py`, `models/business.py`, `schemas/auth.py`, `schemas/businesses.py`, auth/business services/repositories/tests | `models/enums.py` (roles), shared auth utilities, docs |
| Student 3 | `api/v1/employees/**`, `api/v1/services/**`, `models/employee.py`, `models/service.py`, employee/service schemas, services, repositories, tests | `models/enums.py`, employee-service relationships, docs |
| Student 4 | `api/v1/appointments/**`, `api/v1/customers/**`, `models/appointment.py`, `models/customer.py`, appointment/customer schemas, services, repositories, tests | slot-lock collection, index contracts, analytics read model, docs |
| Student 5 | `frontend/src/features/**`, `frontend/src/pages/**`, `frontend/src/layouts/**`, frontend components/hooks/services | `frontend/src/app/router.tsx`, `providers.tsx`, `components/ui/**`, `lib/**`, `services/api-client.ts`, `package.json`, `tailwind.config.ts`, `docs/**`, analytics API module (`api/v1/analytics/**`) |

### Shared-file change protocol

1. Announce the need in the team channel and name the exact file and reason.
2. Get approval from the file owner **and** the Team Leader.
3. Prefer a small standalone PR to `main` for the shared change.
4. Tell all students to rebase immediately after it merges.
5. Never include unrelated refactors in a shared-file change.

The backend API aggregator is already wired and Beanie models are auto-discovered.
Students should not need to edit either registry to add a normal feature.

---

## 10. Data and API rules

- Every tenant-owned document inherits `TenantDocument` and has `business_id`.
- Resolve `business_id` from the authenticated user, not from client input.
- Every query, update and delete must filter by `business_id`.
- Store instants as timezone-aware UTC; store display timezones separately.
- Store money as integer minor units (`price_cents`), never floats.
- Use Pydantic schemas for all request/response bodies; return documented error shapes.
- Do not change an existing API contract without updating `docs/api/api-contracts.md`
  and notifying consumers (especially Student 5).
- Use the shared `AppError` subclasses for expected domain errors.
- Never log passwords, tokens or full PII payloads.

Full rules: [docs/database/database-design.md](docs/database/database-design.md) and
[docs/api/api-contracts.md](docs/api/api-contracts.md).

---

## 11. Definition of done

A module is done only when:

- Endpoints/UI match the documented contract.
- Tenant isolation is enforced and tested.
- Validation and error cases are handled with the shared error envelope.
- Unit tests cover normal and failure paths.
- No secrets or hardcoded environment values.
- API/database docs are updated if contracts changed.
- Frontend is responsive and handles loading/empty/error states.
- The branch is rebased, tests/build pass, PR approved, and merged.
- The Team Leader verifies integration on `main` (health endpoint, DB, frontend build).

---

## 12. Prohibited actions

- Direct commits or force pushes to `main`.
- Committing to another student's branch.
- Deleting another student's work to resolve a conflict.
- Adding dependencies without team approval.
- Committing `.env`, secrets, `node_modules`, `.venv`, `dist` or local databases.
- Implementing another module's business logic without explicit ownership transfer.
- Breaking API contracts without documentation and consumer notification.
- Running destructive database commands (`dropDatabase`, deleting volumes) on shared
  environments.

---

## 13. Quick reference

```bash
# Setup
git clone <repo> && cd <repo>
git fetch origin
git switch -c feature/<scope> origin/feature/<scope>

# Sync
git fetch origin && git rebase origin/main

# Work / commit / push
git status && git diff
git add <files>
git commit -m "feat(scope): summary"
git push origin feature/<scope>

# Backend checks
cd backend
pytest
ruff check app tests
ruff format --check app tests

# Frontend checks
cd frontend
npm run typecheck
npm run build

# Stack
docker compose up --build
docker compose ps
docker compose logs -f backend
```

Need help? Ask the Team Leader before risking another student's work.
