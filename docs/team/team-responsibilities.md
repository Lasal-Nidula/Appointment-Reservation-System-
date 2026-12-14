# BookSync — Team Responsibilities

**Team size:** exactly five students
**Composition:** one Team Leader (Student 1) + four Team Members (Students 2–5)
**Integration branch:** `main` (protected)
**Current phase:** foundation delivered; feature modules implemented on owned branches

This document defines who owns what, what each branch must deliver, which files are shared,
and how work is handed over for integration. Replace “Student N” with the real names and
university email addresses in the team's private channel, not in a public commit if that is
against course policy.

---

## 1. Team roster

| Student | Role | Branch | Primary responsibility |
| --- | --- | --- | --- |
| Student 1 | **Team Leader** | `feature/backend-core` | Backend core, database/infrastructure, shared API contracts, integration, reviews, deployment |
| Student 2 | Team Member | `feature/auth-business` | Authentication, users, business profile and tenant management |
| Student 3 | Team Member | `feature/employee-services` | Employees, working hours, leave, services, pricing and assignments |
| Student 4 | Team Member | `feature/appointments` | Customers, appointments, availability, scheduling, cancellation and concurrency |
| Student 5 | Team Member | `feature/frontend-dashboard` | React/TypeScript application, dashboard, calendar UI, analytics dashboard and read models |

No other long-lived branches exist. The Team Leader creates the five feature branches from
the initial `main` commit. The foundation does **not** create or switch branches.

---

## 2. Student 1 — Team Leader and Backend Core

### Mission

Keep the platform runnable, secure at the shared layer, and integrable across five
independent branches. Student 1 is the final reviewer and integration owner.

### Owned areas

- Application factory and lifespan (`backend/app/main.py`)
- Settings, logging, shared security helpers, error envelope and request context
- MongoDB/Beanie lifecycle, model discovery and index coordination
- Redis client and Celery application foundation
- API versioning and the single pre-wired aggregator (`backend/app/api/v1/router.py`)
- Health endpoint and Docker health checks
- Dockerfiles, `docker-compose.yml`, root environment template, `.gitignore`
- CI, deployment configuration, release notes and documentation structure
- Branch creation, pull request review, merge strategy, conflict escalation
- Shared schema/base conventions: `models/base.py`, `models/enums.py`,
  `schemas/common.py`

### Required deliverables

1. Foundation starts locally and in Docker; `/api/v1/health` reports database state.
2. MongoDB indexes for the six foundation models are created at startup.
3. Shared error envelope, request IDs, CORS and logging behave consistently.
4. Database, API and architecture documentation stay current.
5. Review every PR for tenant scoping, timezone handling, contract consistency and tests.
6. Verify integrated `main` after each merge: tests, lint, frontend build, live health.
7. Coordinate and document any production deployment (Railway or equivalent).

### Explicitly not owned

- Writing registration, login, booking or analytics business rules
- Taking over another student's module without an agreed handover

### Acceptance criteria for the leader's branch

- `pytest` and `ruff check app tests` pass.
- `docker compose config --quiet` passes.
- Compose brings up API, MongoDB, Redis and frontend with healthy status.
- Shared registries require no edits from feature owners.

---

## 3. Student 2 — Authentication and Business

### Mission

Make identity and tenancy real: users can register, log in, receive and refresh tokens, and
operate inside exactly one business tenant.

### Owned areas

- `backend/app/api/v1/auth/**`
- `backend/app/api/v1/businesses/**`
- `backend/app/models/user.py`, `backend/app/models/business.py`
- Auth/business schemas, services, repositories and tests
- Authentication dependencies, RBAC checks, password reset and verification flows
- Business profile, settings and tenant lifecycle

### Required deliverables

1. `POST /auth/register`, `POST /auth/login`, `POST /auth/refresh`,
   `POST /auth/logout` (revocation strategy if implemented), `GET /auth/me`.
2. Password hashing with the shared security helpers; no plaintext passwords or tokens in
   logs.
3. Access/refresh token separation and expiry handling.
4. Business creation and onboarding at `POST /businesses`; owner can read/update
   `GET/PUT /businesses/me` and `PUT /businesses/me/settings`.
5. Role enforcement (`owner`, `manager`, `staff`) at dependency level.
6. `business_id` resolution from the authenticated principal. It is never accepted from a
   request body or arbitrary query parameter.
7. Tests for duplicate email/slug, bad credentials, expired/wrong-type tokens, inactive
   users and cross-tenant access attempts.

### Interfaces consumed

- Shared security helpers in `backend/app/core/security.py`
- Shared error classes and `Page[T]`
- `Business` and `User` foundation models

### Interfaces provided to the team

- Authenticated principal dependency / current-user dependency
- Tenant context (`business_id`) resolution
- Role guards used by Students 3 and 4 and the frontend

Publish the final dependency names and token response shape in
`docs/api/api-contracts.md` before the other modules merge.

### Acceptance criteria

- A new owner can register, log in and call a protected endpoint.
- Tokens are validated by signature, expiry and type.
- RBAC is enforced server-side and covered by tests.
- No tenant identifier is trusted from client input.
- API contract documentation matches the implementation.

---

## 4. Student 3 — Employees and Services

### Mission

Model the supply side of the business: who works, when they are available, what services are
sold, and how much they cost.

### Owned areas

- `backend/app/api/v1/employees/**`
- `backend/app/api/v1/services/**`
- `backend/app/models/employee.py`, `backend/app/models/service.py`
- Employee/service schemas, services, repositories and tests
- Working hours, time off/leave, active status, service assignment

### Required deliverables

1. Employee CRUD with soft deactivation.
2. Weekly working hours per employee, validated by weekday and start/end order.
3. Time-off/leave records and queries (new collection allowed with Student 1 approval).
4. Service CRUD with `duration_minutes`, `buffer_minutes`, `price_cents` and currency.
5. Employee ↔ service assignment, validated in both directions and within the tenant.
6. Unique employee email per business; unique service name per business.
7. Pagination, search and filtering on collection endpoints.
8. Tests for working-hours validation, assignment integrity, duplicate constraints and
   tenant isolation.
9. Availability rules exposed to Student 4 as a service/repository interface, not duplicated
   in the appointment module.

### Interfaces consumed

- Current-user and tenant dependencies from Student 2
- Shared `TenantDocument`, `Page[T]`, error classes and enums

### Interfaces provided to the team

- Employee lookup/validation API used when creating appointments
- Service duration, buffer, price snapshot data
- Availability/working-hours query used by Student 4 and the frontend

Document exact response shapes in `docs/api/api-contracts.md` before integration.

### Acceptance criteria

- An owner can create employees and services in their own tenant only.
- Invalid working hours, prices or durations are rejected with the shared error envelope.
- Assignment changes keep both Employee and Service consistent.
- Soft-deactivation preserves historical appointment references.
- Tests cover cross-tenant access attempts.

---

## 5. Student 4 — Customers and Appointments

### Mission

Own the booking heart of BookSync: customer records, appointment lifecycle, availability and
the concurrency guard that prevents double booking.

### Owned areas

- `backend/app/api/v1/customers/**`
- `backend/app/api/v1/appointments/**`
- `backend/app/models/customer.py`, `backend/app/models/appointment.py`
- Customer/appointment schemas, services, repositories and tests
- Availability calculation, rescheduling, cancellation, status transitions
- Slot-lock or transactional booking strategy and unique-index enforcement

### Required deliverables

1. Customer CRUD with at least one of email/phone, duplicate email prevention per business,
   pagination and search.
2. Appointment creation from `employee_id`, `service_id`, `customer_id` and `start_at`.
3. Server-side snapshot of duration, price and currency; never trust client-calculated
   values.
4. Working-hours, leave, buffer and active-appointment validation.
5. A documented concurrency strategy:
   - preferred: MongoDB transaction on a replica set, or
   - slot-lock document with TTL plus the partial unique index.
6. `409 appointment_slot_taken` for conflicts, with no partial writes.
7. Reschedule and cancel endpoints; cancellation preserves history.
8. Bounded-range listing and calendar queries; reject unbounded requests.
9. Tenant-scoped cross-reference validation for employee, service and customer.
10. Timezone-safe conversion using the business timezone and UTC persistence.
11. Tests for overlaps, exact duplicate slots, cancellation re-opening a slot, invalid status
    transitions and cross-tenant IDs.

### Interfaces consumed

- Auth/tenant dependencies from Student 2
- Employee/service duration, price and availability rules from Student 3
- Shared models and `Page[T]`

### Interfaces provided to the team

- Appointment data and statuses used by Student 5's analytics read models
- Availability endpoint used by the frontend booking UI
- Slot-conflict behavior consumed by the frontend error handling

### Acceptance criteria

- Two concurrent identical booking requests cannot both return `201`.
- Cancelling an appointment allows the slot to be reused.
- Rescheduling revalidates the destination and is atomic enough for the chosen strategy.
- Customer PII is only returned to authorized staff in the tenant.
- Tests prove the booking guard and tenant isolation.

---

## 6. Student 5 — Frontend and Analytics

### Mission

Deliver the user-facing product and tenant-safe reporting. Student 5 is the sole owner of
`frontend/**` and the read-only analytics API module.

### Owned areas

- All of `frontend/src/**`, frontend configuration, styles and static assets
- `frontend/Dockerfile`, `frontend/nginx.conf`, frontend environment template
- `backend/app/api/v1/analytics/**` (read models only)
- API integration, TanStack Query hooks, loading/empty/error states
- Dashboard, calendar UI, charts and accessibility/responsiveness

### Required deliverables

1. Replace placeholders for auth, dashboard, appointments, customers, employees, services,
   settings and analytics with real API integration.
2. Auth screens connected to Student 2's endpoints; token storage and Axios interceptor
   aligned with the agreed strategy.
3. Dashboard health indicator remains functional, with graceful API-unavailable state.
4. Appointment calendar/list views using bounded date ranges and Student 4's contracts.
5. Analytics endpoints (`/analytics/overview` and agreed additions) reading only
   `business_id`-scoped appointment data. Coordinate exact aggregations and currency rules
   with Student 4.
6. Loading, empty, validation and conflict states for every feature.
7. Responsive layouts, keyboard focus states and semantic labels.
8. Frontend tests or documented manual verification for critical flows.
9. `npm run typecheck` and `npm run build` pass.

### Interfaces consumed

- Every backend module's documented API contracts
- Shared error envelope (`error.code`, `error.message`, `error.request_id`)
- Shared `Page[T]` and money/time formatting conventions

### Interfaces provided to the team

- User feedback on contract usability and missing fields
- The only supported frontend integration path for the demo

### Shared frontend files

`src/app/router.tsx`, `src/app/providers.tsx`, `src/components/ui/**`, `src/lib/**`,
`src/services/api-client.ts`, `package.json`, lockfile and build configuration. Student 5
owns these; other students request changes rather than editing them.

### Acceptance criteria

- The app builds and serves all documented routes.
- Every list handles loading, empty, error and pagination states.
- Money is formatted from integer cents; times convert from UTC to the business timezone.
- Analytics is read-only, tenant-scoped and contains no customer PII.
- No secrets are placed in `VITE_*` variables.

---

## 7. Cross-team dependency map

```text
Student 2 (auth/tenant) ── principal + business_id ──▶ Students 3, 4, 5
Student 3 (employee/service) ── availability + price ──▶ Student 4
Student 4 (appointment) ── booking data ──▶ Student 5 analytics/UI
Student 1 (core/infra) ── config, DB, errors, routing ──▶ everyone
Student 5 (frontend) ── UI needs ──▶ all backend owners
```

Rules:

- Dependencies are delivered through documented API/service interfaces, not by editing the
  other owner's files.
- A blocked dependency is raised in the team channel and to the Team Leader the same day.
- Student 4 should not silently duplicate Student 3's availability logic.
- Student 5 should not derive analytics by reaching into raw database documents; use
  documented read endpoints or agreed read models.

---

## 8. Shared files and approval matrix

| File/area | Owner | Who must approve changes |
| --- | --- | --- |
| `backend/app/main.py` | Student 1 | Student 1 |
| `backend/app/api/v1/router.py` | Student 1 | Student 1 (pre-wired; normally no edits) |
| `backend/app/core/**` | Student 1 | Student 1 |
| `backend/app/database/**` | Student 1 | Student 1 |
| `backend/app/models/base.py`, `models/enums.py`, `schemas/common.py` | Student 1 | Student 1 + affected module owner |
| `backend/requirements*.txt` | Student 1 | Student 1 + any consumer |
| `docker-compose.yml`, `.env.example`, Dockerfiles | Student 1 | Student 1 |
| `frontend/package.json`, lockfile, build config | Student 5 | Student 5 + Student 1 |
| `frontend/src/app/**`, `components/ui/**`, `lib/**`, `services/api-client.ts` | Student 5 | Student 5 |
| `docs/**`, `README.md`, `CONTRIBUTING.md` | Student 1 | Student 1 + affected owner |
| Individual module directories/models/schemas/services/repositories/tests | Assigned student | Assigned student; Team Leader review |

Protocol for changing a shared file:

1. Announce the exact file and reason.
2. Obtain approval from the owner and Team Leader.
3. Prefer a small standalone PR to `main`.
4. After merge, every student rebases before continuing.
5. Never mix unrelated refactoring into a shared change.

---

## 9. Communication and review cadence

| Ritual | Frequency | Owner | Output |
| --- | --- | --- | --- |
| Stand-up | 2–3 times per week | Team Leader | Blockers, contract needs |
| Branch sync/rebase | At least twice weekly and before each PR | Each student | Conflict-free branch |
| PR review | Within 1 working day | Team Leader + owner | Approval or concrete changes |
| Integration check | After every merge to `main` | Team Leader | Health, tests, build evidence |
| Demo prep | Weekly from mid-project | Student 5 + Team Leader | Working end-to-end flow |

A PR is not reviewed until it states what was tested and includes screenshots for UI changes.
No one marks work complete based on “should work” or untested assumptions.

---

## 10. Definition of done (all students)

- [ ] Only owned files changed, or shared changes approved.
- [ ] Tenant scoping enforced and tested.
- [ ] UTC persistence and explicit timezone conversion.
- [ ] Money stored and returned as integer minor units.
- [ ] Request/response schemas and error cases match `docs/api/api-contracts.md`.
- [ ] Backend tests and lint pass; frontend typecheck/build pass for affected work.
- [ ] Loading, empty, error and conflict states handled in the UI.
- [ ] Documentation updated in the same PR.
- [ ] No secrets, `.env`, local database dumps or generated artifacts committed.
- [ ] Branch rebased, pushed and PR approved by the Team Leader.
- [ ] Integration verified on `main` after merge.

---

## 11. Escalation and prohibited actions

Escalate immediately to Student 1 when:

- A shared file or database index contract must change.
- A rebase conflict touches `main.py`, `router.py`, `core/**`, `database/**`,
  `models/base.py`, `models/enums.py`, frontend shared files, dependencies or Compose.
- A dependency owner is unavailable and a deadline is at risk.
- A merge could discard another student's work.

Prohibited:

- Direct commits or force pushes to `main`
- Committing on another student's branch
- Deleting or force-replacing another student's work to “fix” a conflict
- Implementing another module's business logic without a documented handover
- Adding dependencies, indexes or breaking API changes without Team Leader approval
- Sharing credentials, production data or secrets in the repository or chat
