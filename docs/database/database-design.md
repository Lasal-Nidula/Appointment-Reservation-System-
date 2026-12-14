# BookSync — Database Design

**Database:** MongoDB 7
**ODM:** Beanie 1.27 on Motor
**Status:** Foundation models implemented; business rules and advanced indexes belong to
module owners.

---

## 1. Ownership

| Student | Role | Documents | Branch |
| --- | --- | --- | --- |
| Student 1 | Team Leader | Database connection, Beanie initialization, base document conventions, index lifecycle, shared utilities | `feature/backend-core` |
| Student 2 | Team Member | `User`, `Business` | `feature/auth-business` |
| Student 3 | Team Member | `Employee`, `Service` | `feature/employee-services` |
| Student 4 | Team Member | `Appointment`, `Customer` | `feature/appointments` |
| Student 5 | Team Member | Analytics read models over `Appointment`; no new core collections without agreement | `feature/frontend-dashboard` |

Student 1 owns **how** collections are initialized and indexed; the listed owner owns the
**fields and business rules** for each document.

---

## 2. Conventions

### Naming

- Database: `MONGODB_DB` (default `booksync`).
- Collections: plural snake_case, explicitly set in each model's `Settings.name`:
  `users`, `businesses`, `employees`, `services`, `customers`, `appointments`.
- Python classes: PascalCase (`Appointment`).
- Fields: snake_case (`business_id`, `start_at`, `price_cents`).
- Index names: descriptive snake_case, e.g. `uniq_employee_email_per_business`.

### Identity

- MongoDB `ObjectId` primary keys, exposed to the API as 24-character hex strings.
- Beanie type: `PydanticObjectId`.
- No user-supplied IDs. Clients never choose `_id` or `business_id`.
- Public business lookup may use `Business.slug` (unique).

### Shared base documents

`app/models/base.py`:

```python
class BaseDocument(Document):
    __abstract__ = True
    created_at: datetime
    updated_at: datetime
    def touch(self) -> None: ...

class TenantDocument(BaseDocument):
    __abstract__ = True
    business_id: Indexed(PydanticObjectId)
```

Every tenant-owned document inherits `TenantDocument`. `business_id` is always indexed.

### Time

- All instants are timezone-aware UTC datetimes.
- Naive datetimes are rejected by model validators.
- `created_at` / `updated_at` are set in UTC.
- Business/customer/appointment `timezone` fields store IANA names (`Europe/London`).
- `WorkingHours.start_time` / `end_time` are local `time` values interpreted in the
  business timezone.

### Money

- Stored as integer minor units: `price_cents: int`.
- Currency is an ISO-4217 code (`USD`, `EUR`, `LKR`), uppercase, 3 characters.
- No floats anywhere in financial data or aggregation output.
- API returns `price_cents`; the frontend formats with `Intl.NumberFormat`.

### Deletion and lifecycle

- No hard deletes for business history.
- Employees, services and customers use `is_active`.
- Appointments use `status` (`pending`, `confirmed`, `completed`, `cancelled`, `no_show`).
- Cancellation writes `cancelled_at` and `cancellation_reason`, preserving history.

### Embedded vs referenced

| Data | Strategy | Reason |
| --- | --- | --- |
| Business settings | Embedded `BusinessSettings` | One-to-one, read with tenant profile |
| Employee working hours | Embedded list | Small, always fetched with employee |
| Service → employees | `employee_ids` array | Fast assignment reads; validate tenant ownership |
| Employee → services | `service_ids` array | Denormalized convenience; keep both sides consistent |
| Appointments → employee/service/customer | References | Independently mutable, queried separately |
| Revenue | Derived from appointments | No duplicated ledger in the foundation |

Denormalized arrays must be updated in the service layer when assignments change. Never
trust an ID from another tenant.

---

## 3. Relationship model

```mermaid
erDiagram
    BUSINESS ||--o{ USER : "employs / owns"
    BUSINESS ||--o{ EMPLOYEE : "has staff"
    BUSINESS ||--o{ SERVICE : "offers"
    BUSINESS ||--o{ CUSTOMER : "serves"
    EMPLOYEE }o--o{ SERVICE : "assigned via arrays"
    CUSTOMER ||--o{ APPOINTMENT : "books"
    EMPLOYEE ||--o{ APPOINTMENT : "fulfils"
    SERVICE ||--o{ APPOINTMENT : "defines"
    USER ||--o{ APPOINTMENT : "creates (created_by)"
```

MongoDB does not enforce these as foreign keys. Application services must validate that
referenced documents share the appointment's `business_id`.

---

## 4. Document reference

### 4.1 `User` — collection `users`

Owner: Student 2.

| Field | Type | Rules | Notes |
| --- | --- | --- | --- |
| `_id` | ObjectId | PK | |
| `email` | EmailStr | **unique globally** | Login identifier, normalized lowercase by Student 2 |
| `hashed_password` | str | required | bcrypt hash; never returned by API |
| `full_name` | str | 1–120 chars | |
| `role` | enum | `owner`, `manager`, `staff` | Default `owner` |
| `business_id` | ObjectId? | tenant | Nullable before business setup |
| `is_active` | bool | default true | Soft disable |
| `is_email_verified` | bool | default false | Email flow planned |
| `last_login_at` | datetime? | UTC | |
| `created_at`, `updated_at` | datetime | UTC | Shared base |

Indexes:

- `email` unique.
- `business_id`.
- `role` (foundation Settings lists both; Student 2 may add `(business_id, role)`).

`User` is not a `TenantDocument` because an owner may exist before a business is created.

### 4.2 `Business` — collection `businesses`

Owner: Student 2. This is the tenant root; it intentionally has no `business_id`.

| Field | Type | Rules | Notes |
| --- | --- | --- | --- |
| `_id` | ObjectId | PK | Tenant identifier |
| `name` | str | 1–160 | |
| `slug` | str | **unique**, lowercase alphanumeric + hyphen | Public booking URL |
| `owner_id` | ObjectId | required, references `users` | |
| `email` | EmailStr | required | |
| `phone` | str? | ≤32 | |
| `timezone` | str | valid IANA | Default `UTC` |
| `currency` | str | ISO-4217, 3 chars | Default `USD` |
| `address` | str? | ≤300 | |
| `logo_url` | str? | ≤500 | |
| `is_active` | bool | default true | Tenant suspension |
| `settings` | `BusinessSettings` | embedded | |
| `created_at`, `updated_at` | datetime | UTC | |

Embedded `BusinessSettings`:

| Field | Default | Purpose |
| --- | --- | --- |
| `currency` | `USD` | Booking display |
| `booking_lead_time_minutes` | `0` | Minimum advance booking |
| `cancellation_policy_hours` | `24` | Cancellation window |
| `reminder_lead_time_minutes` | `1440` | Reminder timing (not implemented) |

Indexes: `slug` unique, `owner_id`.

### 4.3 `Employee` — collection `employees`

Owner: Student 3. Inherits `business_id`.

| Field | Type | Rules |
| --- | --- | --- |
| `business_id` | ObjectId | required, indexed |
| `user_id` | ObjectId? | optional login account |
| `full_name` | str | 1–120 |
| `email` | EmailStr | unique per business |
| `phone` | str? | ≤32 |
| `job_title` | str | default `Staff`, ≤80 |
| `bio` | str? | ≤1000 |
| `color` | str | hex `#RRGGBB`, default `#6366f1` |
| `is_active` | bool | default true |
| `working_hours` | `WorkingHours[]` | one window per weekday |
| `service_ids` | ObjectId[] | assigned services |
| `created_at`, `updated_at` | datetime | UTC |

Embedded `WorkingHours`:

| Field | Rule |
| --- | --- |
| `day_of_week` | 0 = Monday … 6 = Sunday |
| `start_time`, `end_time` | local `time`; start < end |
| `is_active` | default true |

Indexes:

- `(business_id, email)` unique.
- `(business_id, is_active)`.

Concrete leave/time-off overrides are planned by Student 3 (likely a separate collection
with business scoping). Weekly hours are the baseline.

### 4.4 `Service` — collection `services`

Owner: Student 3. Inherits `business_id`.

| Field | Type | Rules |
| --- | --- | --- |
| `business_id` | ObjectId | required, indexed |
| `name` | str | 1–120, unique per business |
| `description` | str? | ≤1000 |
| `duration_minutes` | int | 1–1440 |
| `buffer_minutes` | int | 0–240, post-service cleanup |
| `price_cents` | int | ≥0 |
| `currency` | str | ISO-4217 |
| `is_active` | bool | default true |
| `employee_ids` | ObjectId[] | assignable staff |
| `created_at`, `updated_at` | datetime | UTC |

Indexes:

- `(business_id, name)` unique.
- `(business_id, is_active)`.

### 4.5 `Customer` — collection `customers`

Owner: Student 4. Inherits `business_id`.

| Field | Type | Rules |
| --- | --- | --- |
| `business_id` | ObjectId | required, indexed |
| `full_name` | str | 1–160 |
| `email` | EmailStr? | unique per business when present |
| `phone` | str? | ≤32 |
| `timezone` | str | valid IANA, default `UTC` |
| `notes` | str? | ≤2000, avoid sensitive data |
| `tags` | str[] | segmentation |
| `marketing_opt_in` | bool | default false |
| `is_active` | bool | default true |
| `created_at`, `updated_at` | datetime | UTC |

Validation: at least one of `email` or `phone` is required.

Indexes:

- `(business_id, email)` unique, partial `{email: {$type: "string"}}` so customers
  without email do not collide on null.
- `(business_id, phone)` (lookup).
- `(business_id, full_name)` (search).

### 4.6 `Appointment` — collection `appointments`

Owner: Student 4. Inherits `business_id`.

| Field | Type | Rules |
| --- | --- | --- |
| `business_id` | ObjectId | required |
| `employee_id` | ObjectId | required, same tenant |
| `service_id` | ObjectId | required, same tenant |
| `customer_id` | ObjectId | required, same tenant |
| `start_at`, `end_at` | datetime | aware UTC, end > start |
| `timezone` | str | customer-facing IANA timezone at booking |
| `status` | enum | `pending`, `confirmed`, `completed`, `cancelled`, `no_show` |
| `source` | enum | `dashboard`, `public_booking`, `phone`, `walk_in` |
| `duration_minutes` | int | 1–1440, snapshot |
| `price_cents` | int | ≥0, snapshot |
| `currency` | str | ISO-4217 |
| `notes` | str? | customer-visible note |
| `internal_notes` | str? | staff-only note |
| `created_by` | ObjectId? | user who created it |
| `cancelled_at` | datetime? | set for cancelled |
| `cancellation_reason` | str? | ≤500 |
| `created_at`, `updated_at` | datetime | UTC |

Indexes (implemented):

1. `(business_id, start_at)` — tenant calendar/reporting.
2. `(employee_id, start_at)` — employee schedule.
3. `(customer_id, start_at)` — booking history.
4. `(business_id, status, start_at)` — upcoming/cancelled/filtered queries.
5. `(employee_id, start_at)` **unique, partial** where
   `status in ["pending","confirmed"]` — concurrent same-slot guard.

Important: index 2 and index 5 share keys but differ in uniqueness. MongoDB permits
non-unique and unique indexes on the same key pattern with different options/names.
Student 4 should verify index creation in the target environment.

---

## 5. Query and index rules

- Every tenant query starts with `business_id`.
- Use indexes for the fields that appear in equality filters and date ranges; avoid
  unbounded collection scans in list endpoints.
- Pagination is required for customer, appointment and employee lists.
- Sort appointments by `start_at` and constrain date ranges.
- Use projections (`.project(...)`) for list views to avoid loading notes/history.
- Analytics uses `(business_id, status, start_at)`; add a compound index only if a real
  query requires it.
- Do not create overlapping indexed field sets without measuring need; every index adds
  write cost.
- Index changes are shared contract changes: coordinate with Student 1, who owns index
  lifecycle.

### Example tenant-safe overlap query

```python
conflict = await Appointment.find(
    Appointment.business_id == business_id,
    Appointment.employee_id == employee_id,
    Appointment.status.in_(
        [AppointmentStatus.PENDING, AppointmentStatus.CONFIRMED]
    ),
    Appointment.start_at < requested_end,
    Appointment.end_at > requested_start,
).first()
```

This query is a design reference; it is not implemented yet.

---

## 6. Double-booking and concurrency design

### The problem

Two requests can validate availability simultaneously, both see a free slot, and both
insert. The second insert must fail deterministically.

### Layered defense (to be implemented by Student 4)

1. **Deterministic slots** — align `start_at` to a service/slot grid.
2. **Availability read** — working hours, leave, active appointments, employee-service
   assignment.
3. **Atomic write** — either:
   - **MongoDB transaction** (replica set): validate references, acquire slot lock,
     insert appointment, commit; or
   - **Slot-lock document + unique index**: atomically insert a lock keyed by
     `(business_id, employee_id, start_at)` with a short TTL, then insert the
     appointment. Release/expire the lock after the booking.
4. **Partial unique index** on `(employee_id, start_at)` for active statuses as the final
   guard.
5. **Map duplicate key errors** (`pymongo.errors.DuplicateKeyError`, code 11000) to
   HTTP 409 with a documented code.
6. **Cancellation** removes the appointment from the partial index by changing status;
   the slot becomes available again.
7. **Rescheduling** is an update that revalidates the destination and is subject to the
   same guards. Never delete-and-recreate without an audit trail.

### Transaction caveat

MongoDB transactions require a replica set. The local Compose service is a standalone
`mongo:7`, which does not support multi-document transactions. Before implementing
Student 4 must choose and document:

- convert local Mongo to a single-node replica set, or
- implement the slot-lock/unique-index approach without multi-document transactions for
  the local demo, while keeping the code compatible with a managed replica set.

The current partial unique index alone is **not** a complete double-booking solution.

---

## 7. Beanie initialization and model discovery

`app/database/registry.py` imports every module under `app/models/` (except `base` and
`enums`) and walks `Document` subclasses. Concrete classes are passed to
`init_beanie()` at startup. This means:

- Adding a model requires no shared registry edit.
- Models must live in `app/models/<file>.py` and inherit `BaseDocument`/`TenantDocument`.
- Abstract bases must set `__abstract__ = True`.
- The `app/models/__init__.py` stays import-free.
- Duplicate class names or models outside `app.models` are ignored.

Beanie creates collections lazily and indexes declared via `Indexed(...)` and
`Settings.indexes`. Index creation happens during application startup.

### Index change protocol

1. Announce the change (shared database contract).
2. Add a new index name; never silently change the meaning of an existing name.
3. Test against a fresh local database and an existing database.
4. For production, plan index builds during low traffic and monitor size.
5. Dropping an index requires Student 1 approval.

No migration framework is included in the foundation. Because MongoDB is schemaless,
schema evolution should be backward-compatible: add optional fields, backfill, then
enforce in code. Concrete migration scripts are a future Student 1/4 responsibility.

---

## 8. Tenant isolation checklist

Before merging any data access code, verify:

- [ ] The model inherits `TenantDocument`.
- [ ] `business_id` is present and indexed.
- [ ] `business_id` is resolved from the authenticated principal.
- [ ] Read filters include `business_id`.
- [ ] Update/delete filters include `business_id`.
- [ ] Referenced documents are loaded with the same `business_id`.
- [ ] Aggregations group/filter by `business_id`.
- [ ] Tests prove tenant A cannot read tenant B data.
- [ ] No endpoint accepts an arbitrary `business_id` from the client.

---

## 9. Analytics read model (Student 5)

Analytics must be read-only and tenant-scoped. Recommended source fields:

| Metric | Source |
| --- | --- |
| Total appointments | `appointments` filtered by `business_id`, date range |
| Completed appointments | `status = completed` |
| Revenue | sum `price_cents` of completed appointments, grouped by currency |
| Cancellation rate | cancelled / total in range |
| No-show rate | no_show / total |
| Utilisation | booked minutes / employee available minutes |
| Top services/employees | group by `service_id` / `employee_id` |

Rules:

- Group by a single currency or return separate totals per currency.
- Convert UTC `start_at` to the business timezone for calendar-day grouping, or use
  MongoDB `$dateTrunc` with a `timezone`.
- Use `(business_id, status, start_at)` and date bounds.
- Do not expose customer PII in aggregate responses.
- Cache expensive reports in Redis only with tenant-specific keys and short TTLs.
- Analytics implementation is not part of the foundation.

---

## 10. PII, retention and security

- Customer email/phone and appointment notes are personal data.
- Do not log request bodies containing PII or credentials.
- `internal_notes` is staff-only; never return it to customer-facing endpoints.
- Return only the fields required by the UI; avoid whole-document dumps.
- Hash passwords with bcrypt; never store reversible passwords.
- Consider tenant deletion/export workflows before production.
- Database backups and retention depend on the managed MongoDB provider; document the
  chosen policy before launch.
- Local Compose Mongo has no authentication and must never be exposed publicly.

---

## 11. Foundation data verification

When MongoDB is running, startup logs the connected database and discovered models:

```text
MongoDB connected: db=booksync documents=Appointment, Business, Customer, Employee, Service, User
```

Useful checks:

```bash
docker compose exec mongo mongosh booksync --quiet --eval "db.getCollectionNames()"
docker compose exec mongo mongosh booksync --quiet --eval "db.appointments.getIndexes()"
```

Collections are created when Beanie initializes indexes and when the first document is
written. Index creation is the reliable proof that models were registered.
