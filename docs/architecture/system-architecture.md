# BookSync — System Architecture

**Version:** 0.1.0 (foundation)
**Status:** Architecture and infrastructure implemented; business modules planned.
**Team:** exactly five students — one Team Leader (Student 1) and four Team Members
(Students 2–5).

---

## 1. Goals and constraints

### Product goals

BookSync is a multi-tenant SaaS for appointment-based businesses: salons, clinics,
consultants, beauty businesses and other professional service providers.

Core capabilities:

- Business registration and tenant management
- Employee, availability, service and pricing management
- Customer profiles and booking history
- Appointment creation, rescheduling and cancellation
- Double-booking prevention under concurrent requests
- Timezone-safe scheduling
- Automated email reminders
- Analytics and revenue reporting

### Engineering constraints

| Constraint | Architectural response |
| --- | --- |
| Five students must work independently | Modular monolith, one branch per module, pre-wired shared registries |
| University project / limited operations budget | Single API deployment, managed MongoDB/Redis, Railway compatibility |
| Concurrent booking requests | Transactional booking flow + slot guard + partial unique index (designed, not implemented) |
| Time zones | Store UTC instants; capture business/customer IANA timezone for display |
| Multi-tenancy | `business_id` on every tenant document and every tenant query |
| Future scaling | Stateless API, Redis cache, Celery workers, modular boundaries that can later split into services |

### Non-goals of the foundation

This version deliberately does **not** implement registration, login, scheduling,
reminders, analytics logic or full CRUD. Routes for those modules are mounted but empty.
Their owners implement them against the documented contracts.

---

## 2. Architecture style: modular monolith

BookSync is a **modular monolith**. One FastAPI process contains feature modules with
explicit boundaries:

```text
┌────────────────────────────────────────────────────────────────────┐
│                         BookSync API process                       │
│                                                                    │
│  HTTP layer        app/api/v1/<module>/router.py                    │
│       │            health | auth | businesses | employees |         │
│       │            services | appointments | customers | analytics  │
│       ▼                                                            │
│  Validation        app/schemas/<module>.py  (Pydantic v2)           │
│       ▼                                                            │
│  Business rules    app/services/<module>_service.py                 │
│       ▼                                                            │
│  Persistence       app/repositories/<module>_repository.py         │
│       ▼                                                            │
│  Documents         app/models/<module>.py  (Beanie + MongoDB)      │
│                                                                    │
│  Shared core: config, security, errors, logging, request context,  │
│  database lifecycle, Redis, Celery, shared schemas/utilities        │
└────────────────────────────────────────────────────────────────────┘
          │                                  │
          ▼                                  ▼
     MongoDB (Beanie)                    Redis (cache/broker)
                                             │
                                             ▼
                                    Celery worker (reminders)
```

### Why not microservices?

- One deployment is simpler for a student team and Railway's free/low tiers.
- Cross-module transactions (booking, customer, employee validation) stay local.
- Fewer network failure modes and no distributed tracing requirement.
- Module directories preserve boundaries, so a future split is possible.

### Why not a single unstructured app?

Five parallel branches require ownership boundaries. Each module has a fixed folder
footprint, and shared registries are pre-wired to remove routine conflict points.

---

## 3. Context and container views

### System context

```mermaid
flowchart LR
    Owner[Business owner / staff] -->|HTTPS| Web[BookSync React SPA]
    Customer[End customer] -->|Future public booking page| Web
    Web -->|JSON /api/v1| API[FastAPI modular monolith]
    API -->|Beanie / Motor| Mongo[(MongoDB)]
    API -->|cache, broker| Redis[(Redis)]
    Worker[Celery worker] -->|jobs| Redis
    Worker -->|documents| Mongo
    Worker -->|SMTP| Mail[Email provider]
    Admin[Team Leader] -->|deploy| Railway[Railway]
    Railway --> API
    Railway --> Worker
    Railway --> Mongo
    Railway --> Redis
```

### Containers

| Container | Responsibility | Scaling |
| --- | --- | --- |
| React SPA | UI, routing, server-state cache, API input validation | Static/CDN |
| FastAPI API | Auth, tenant isolation, domain rules, REST contracts | Stateless, horizontal |
| Celery worker | Reminders, deferred jobs, retries | Horizontal by queue |
| MongoDB | Durable tenant data, indexes | Managed replica set |
| Redis | Broker, result backend, cache, rate limits | Managed instance |

---

## 4. Backend module layout

```text
backend/app/
├── api/v1/
│   ├── router.py              # pre-wired aggregator (Student 1)
│   ├── health/                # implemented foundation route
│   ├── auth/
│   ├── businesses/
│   ├── employees/
│   ├── services/
│   ├── appointments/
│   ├── customers/
│   └── analytics/
├── core/                      # settings, security, errors, logging, context
├── database/                  # MongoDB, Beanie registry, Redis
├── middleware/                # request ID, access logging
├── models/                    # Beanie documents + shared base/enums
├── schemas/                   # Pydantic contracts + shared common schemas
├── repositories/              # tenant-scoped persistence queries
├── services/                  # business logic
├── utils/                     # time and generic helpers
├── workers/                   # Celery app and task modules
└── main.py                    # app factory + lifespan
```

### Ownership boundary

| Layer | Owner |
| --- | --- |
| `core`, `database`, `middleware`, `main.py`, `api/v1/router.py`, `models/base.py`, `models/enums.py`, `schemas/common.py` | Student 1 |
| auth/business router, models, schemas, services, repositories | Student 2 |
| employee/service router, models, schemas, services, repositories | Student 3 |
| appointment/customer router, models, schemas, services, repositories | Student 4 |
| `api/v1/analytics/**` read models | Student 5 (coordinate with Student 4) |
| `frontend/**` | Student 5 |
| Docker, compose, environment, CI, integration | Student 1 |

Routers are mounted once in `api/v1/router.py`. Adding an endpoint is a change inside the
owner's router file, not the shared aggregator.

---

## 5. Request lifecycle

```mermaid
sequenceDiagram
    participant B as Browser
    participant M as RequestContextMiddleware
    participant C as CORSMiddleware
    participant R as Module router
    participant S as Service
    participant P as Repository
    participant D as MongoDB

    B->>M: HTTP request + optional Bearer JWT
    M->>M: generate/propagate X-Request-ID, start timer
    M->>C: request
    C->>C: enforce allowed origin
    C->>R: routed request
    R->>R: Pydantic validation + auth dependency
    R->>S: command/query
    S->>P: tenant-scoped query
    P->>D: MongoDB operation
    D-->>P: documents
    P-->>S: domain data
    S-->>R: schema/domain result
    R-->>C: JSON response
    C-->>M: response
    M->>M: log status/duration, add X-Request-ID + X-Process-Time-Ms
    M-->>B: response
```

### Cross-cutting behavior

- **Error envelope** — all expected errors return
  `{"error": {"code", "message", "details", "request_id"}}` via centralized handlers.
- **Request ID** — accepted from `X-Request-ID` or generated; returned in response headers
  and included in logs and error payloads.
- **Logging** — one line per request with method, path, status, duration and request id.
- **Validation** — FastAPI/Pydantic returns 422 details using the same envelope.
- **CORS** — configured from `CORS_ORIGINS`; credentials allowed for the SPA origin.

### Health endpoint

`GET /api/v1/health` is implemented. It performs an async MongoDB ping:

| State | HTTP | Body |
| --- | --- | --- |
| MongoDB reachable | 200 | `{"status":"healthy","service":"BookSync API","database":"connected"}` |
| MongoDB unreachable | 503 | `{"status":"degraded","service":"BookSync API","database":"disconnected"}` |

The Docker health check depends on the 200 response.

---

## 6. Data and multi-tenancy

### Tenant model

MongoDB is used with Beanie ODM. There is one database (`MONGODB_DB`, default
`booksync`) and collection-per-document-type. Tenants share collections and are isolated
by `business_id`.

```text
Business (tenant root)
  ├── Users           (owners/managers/staff accounts)
  ├── Employees       (staff profiles + availability)
  ├── Services        (catalogue)
  ├── Customers       (end clients)
  └── Appointments    (bookings)
```

Rules:

1. Every tenant document inherits `TenantDocument` and has an indexed `business_id`.
2. `business_id` comes from the authenticated principal — never from the request body or
   an arbitrary query parameter.
3. Every repository query includes `business_id`, including update/delete filters.
4. Cross-tenant references (employee, service, customer on an appointment) must be
   verified against the same `business_id`.
5. Unique constraints are scoped by tenant, e.g. employee email unique per business.

Details: [database design](../database/database-design.md).

### Money and time

- Money: integer minor units (`price_cents`) + ISO-4217 `currency`.
- Instants: timezone-aware UTC (`start_at`, `end_at`, `created_at`, `updated_at`).
- Display/scheduling context: IANA `timezone` on business, customer and appointment.
- Working hours: local `time` values plus weekday, interpreted in the business timezone.

---

## 7. Authentication and authorization (designed, not implemented)

Student 2 implements the flow using the shared security utilities.

```mermaid
sequenceDiagram
    participant U as User
    participant API as Auth module
    participant DB as users/businesses
    participant SPA as Frontend

    U->>API: POST /auth/login (email, password)
    API->>DB: find user by email
    API->>API: verify bcrypt hash
    API-->>U: access token (30m) + refresh token (7d)
    U->>SPA: store tokens (agreed strategy)
    SPA->>API: Authorization: Bearer <access>
    API->>API: decode JWT, load principal, resolve business_id
    API-->>SPA: tenant-scoped response
```

Foundation utilities already exist in `app/core/security.py`:

- `hash_password`, `verify_password`
- `create_access_token`, `create_refresh_token`, `decode_token`
- validated `TokenPayload`

Not implemented: endpoints, refresh rotation/revocation, password reset tokens, email
verification, RBAC dependency injection.

**RBAC plan:** roles `owner`, `manager`, `staff` from `app/models/enums.py`. Owner manages
business settings and team; manager operates appointments/services; staff sees their own
schedule. Authorization is enforced in module dependencies, not only in the UI.

---

## 8. Booking concurrency strategy (designed, not implemented)

Double-booking prevention is Student 4's responsibility. The foundation provides model
fields and one partial unique index as defense in depth:

```text
Index: (employee_id, start_at) unique
Partial filter: status in ["pending", "confirmed"]
```

This blocks two active appointments starting at exactly the same instant for the same
employee. It does **not** prevent partially overlapping intervals with different start
times. The complete approach:

1. **Slot alignment** — appointments start on the service duration grid (or a fixed
   5/10/15-minute grid) to make overlap checks deterministic.
2. **Availability query** — check working hours, leave, existing active appointments and
   service/employee assignment, all inside the tenant.
3. **Transaction** — use a MongoDB transaction (replica set required) to:
   - validate the employee/service/customer belong to `business_id`;
   - insert a short-lived slot lock keyed by `(employee_id, start_at)` or a hashed
     interval;
   - insert the appointment;
   - commit.
4. **Unique index as a second guard** — duplicate key (`E11000`) maps to HTTP 409
   `conflict` with a stable code such as `appointment_slot_taken`.
5. **Cancellation** — status changes to `cancelled` remove the booking from the partial
   index, freeing the slot. Rescheduling is an atomic update that revalidates the target.
6. **Idempotency** — optional per-tenant booking key to make retries safe.

MongoDB transactions require a replica set. Local `mongo:7` standalone in Compose does not
support transactions; Student 4 must either run a single-node replica set or use the
slot-lock + unique-index approach without multi-document transactions for the local demo.
This decision must be documented before implementation.

---

## 9. Timezone strategy

- API accepts/returns RFC 3339 timestamps with offsets.
- Backend normalizes to UTC before persistence (`ensure_aware_utc`).
- Naive datetimes are rejected at the model boundary.
- Each tenant has an IANA timezone (`Business.timezone`), validated with `zoneinfo`.
- Appointments capture the customer-facing timezone at booking time.
- Availability is computed by converting UTC instants to the business timezone, applying
  weekly working hours, then converting candidate slots back to UTC.
- DST gaps/overlaps must be handled explicitly by Student 4's scheduling algorithm
  (e.g. `zoneinfo` arithmetic, not fixed offsets).
- Repeatable reminder jobs must use UTC and include timezone context in the email.

---

## 10. Background jobs

Celery uses Redis as broker and result backend.

```text
FastAPI ──enqueue──▶ Redis ──consume──▶ Celery worker ──▶ MongoDB / SMTP
```

Foundation:

- `app/workers/celery_app.py` — JSON serialization, UTC, retry on startup, task limits.
- `app/workers/tasks/reminders.py` — placeholder task only.
- Compose worker is behind the `workers` profile so the default stack stays light.

Planned reminder design (Student 4 + Student 2 templates):

1. A periodic job scans confirmed appointments due for a reminder window.
2. Enqueue one idempotent task per appointment (`appointment id + reminder type`).
3. Task checks current status and reminder log before sending.
4. SMTP failure retries with exponential backoff; exhausted retries are logged.
5. A reminder record prevents duplicates after worker restarts.

No reminder logic is implemented in this foundation.

---

## 11. Frontend architecture

```text
frontend/src/
├── app/            providers (TanStack Query) + router
├── components/
│   ├── ui/         shadcn-style primitives (button, card, input, badge...)
│   └── shared/     logo, page header, stat card, module placeholder
├── features/       auth, businesses, employees, services,
│                   appointments, customers, analytics
├── hooks/          cross-feature hooks (health)
├── layouts/        public, auth, dashboard shells
├── lib/            env, Axios error model, token seam, formatters, cn
├── pages/          landing, not-found
├── services/       Axios client + domain service modules
├── styles/         Tailwind + design tokens
└── types/          shared API types
```

### Data flow

- One Axios instance (`services/api-client.ts`) with base URL from `VITE_API_BASE_URL`,
  Bearer token interceptor and normalized `ApiError`.
- TanStack Query owns server state; feature modules define their own query/mutation hooks.
- React Router owns URL state and route-level code splitting (student enhancement).
- UI state is local unless shared; no global state library is required yet.
- Feature slices own their components, hooks, API calls and pages. Cross-feature code goes
  to `components/shared`, `lib` or `services`.

### Foundation UI

- Marketing landing page.
- Login/register interfaces (UI only; no auth API calls).
- Dashboard shell with module navigation and API health indicator.
- Placeholder pages for each module, labelled with owner and branch.

### Shared frontend files

`app/router.tsx`, `app/providers.tsx`, `components/ui/**`, `lib/**`,
`services/api-client.ts`, `package.json`, lockfile, Tailwind/Vite config. Student 5 is the
owner; other students do not edit them.

---

## 12. Deployment topology

### Local

Docker Compose runs MongoDB, Redis, FastAPI (reload), Vite dev server, and an optional
Celery worker. Only ports 5173, 8000, 27017 and 6379 are exposed.

### Railway

```text
Railway project
├── MongoDB plugin       → MONGODB_URL
├── Redis plugin         → REDIS_URL
├── backend service      → FastAPI image (PORT env, /api/v1/health)
├── worker service       → same image, Celery command
└── frontend service     → static build or nginx production target
```

Requirements:

- `ENVIRONMENT=production`, `DEBUG=false`.
- Strong `JWT_SECRET_KEY` (≥32 chars, not the development default).
- `CORS_ORIGINS` includes the deployed frontend origin.
- Frontend `VITE_API_BASE_URL` points at the backend public URL (or nginx proxies `/api`).
- MongoDB must use the managed connection string with authentication.

### Statelessness

The API stores no session state in process memory. JWTs, MongoDB and Redis hold all
durable/shared state, so multiple API replicas can run behind Railway's proxy. The slot
locking and reminder idempotency mechanisms must also be shared-state based.

---

## 13. Security architecture

| Control | Foundation |
| --- | --- |
| Password hashing | bcrypt via passlib helper (cost configurable) |
| JWT | PyJWT helpers, HS256, access/refresh type separation |
| Transport | HTTPS terminated by Railway/reverse proxy |
| CORS | Explicit origin allow-list from environment |
| Tenant isolation | `business_id` on tenant documents; repository rule |
| Input validation | Pydantic v2 request schemas |
| Error leakage | Generic 500 message; details only when `DEBUG=true` |
| Request correlation | `X-Request-ID` on every response |
| Secrets | `.env` ignored; production validator rejects default JWT secret |
| Rate limiting | Redis available; implementation planned |
| Audit trail | `created_at`, `updated_at`, status/cancellation fields |

Not yet implemented: refresh-token revocation, email verification, password reset
tokens, login rate limiting, audit log collection, security headers at the app layer,
field encryption for sensitive notes.

---

## 14. Observability and operations

- Structured single-line logs with request id, level, logger and timing.
- `GET /api/v1/health` for liveness/readiness (MongoDB-aware).
- Docker Compose health checks for Mongo, Redis, API and frontend.
- Redis ping helper for future cache/worker readiness.
- OpenAPI at `/api/v1/openapi.json`, Swagger at `/docs`, ReDoc at `/redoc`.
- Tests and lint configured (`pytest`, `ruff`); frontend typecheck/build.

Future: metrics (Prometheus), tracing (OpenTelemetry), alerting, log aggregation, uptime
monitoring and Sentry-style error reporting.

---

## 15. Architecture decisions

| # | Decision | Rationale | Consequence |
| --- | --- | --- | --- |
| ADR-001 | Modular monolith | Fits five students and one deployment; keeps module boundaries | Future split requires explicit service extraction |
| ADR-002 | MongoDB + Beanie | Flexible documents for availability/settings; async with FastAPI | Referential integrity is application-enforced |
| ADR-003 | Shared collections with `business_id` | Simple tenancy for a university MVP | Every query must enforce tenant scoping |
| ADR-004 | Pre-wired routers + model auto-discovery | Removes shared registry conflicts across five branches | New models must follow naming/inheritance conventions |
| ADR-005 | UTC storage | Correct comparisons, reminders and reporting | UI must convert to local timezones |
| ADR-006 | Integer money | Avoids float drift in revenue reports | Frontend formats minor units |
| ADR-007 | Redis + Celery | Necessary for reminders and deferred work | Extra worker deployment; at-least-once delivery needs idempotency |
| ADR-008 | Feature-sliced frontend | Matches backend module ownership and Student 5's scope | Shared UI primitives need coordination |
| ADR-009 | Partial unique index for active starts | Defense in depth against concurrent identical slots | Full overlap logic still belongs in the booking service |

---

## 16. Known risks and integration hotspots

| Risk | Mitigation |
| --- | --- |
| Shared-file merge conflicts | Ownership table, pre-wired routers, shared-change protocol |
| Tenant data leak | Repository guideline, tests, code review focused on `business_id` |
| Timezone bugs | UTC persistence, aware datetime validators, explicit conversion tests |
| Double bookings | Slot alignment, transaction/lock design, partial unique index |
| Contract drift between API and UI | `docs/api/api-contracts.md` updated in the same PR |
| Duplicate employee/service logic | Student 3 owns both; appointments depend on their service APIs |
| Analytics reading raw fields | Student 5 coordinates read model with Student 4's appointment schema |
| Local Mongo lacks transactions | Decide replica-set or non-transactional slot lock before Student 4 implements |
| Dependency conflicts | Only Team Leader approves requirement/package changes |

---

## 17. Foundation acceptance criteria

The foundation is accepted when:

- The API starts and `GET /api/v1/health` reports `database: connected`.
- MongoDB startup creates the six model collections/indexes via Beanie.
- The React app builds and serves the landing page, auth UI and dashboard shell.
- Docker Compose configuration validates and the stack becomes healthy.
- Documentation defines five students, five branches, ownership, contracts and workflow.
- No business module is falsely claimed as implemented.
