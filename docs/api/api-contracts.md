# BookSync — API Contracts (v1)

**Base path:** `/api/v1`
**Status:** Initial contracts. Only `GET /health` is implemented in the foundation.
Every other endpoint is owned by the assigned module and is **not** implemented yet.

This document is the shared agreement between backend owners (Students 1–4) and the
frontend/analytics owner (Student 5). Update it in the same Pull Request as any contract
change and notify the consumer.

---

## 1. General conventions

| Topic | Convention |
| --- | --- |
| Transport | HTTPS in deployed environments; HTTP locally |
| Content type | `application/json; charset=utf-8` |
| Naming | `snake_case` JSON fields |
| IDs | MongoDB ObjectId as a 24-character hex string |
| Timestamps | RFC 3339, timezone-aware, normalized to UTC (`2026-01-15T09:00:00Z`) |
| Money | integer minor units + ISO-4217 `currency` (`price_cents`) |
| Timezones | IANA names (`Europe/London`) in `timezone` fields |
| Pagination | `page` (1-based, default 1) and `page_size` (default 20, max 100) |
| Request tracing | `X-Request-ID` request header is accepted; every response returns one |
| Versioning | Additive changes within v1; breaking changes require `/api/v2` |
| OpenAPI | `GET /api/v1/openapi.json`; Swagger UI at `/docs`, ReDoc at `/redoc` |

### Authentication

Protected endpoints require a Bearer token:

```http
Authorization: Bearer <access_token>
```

Access tokens are short-lived (default 30 minutes). Refresh tokens are exchanged at
`POST /auth/refresh`. Authentication endpoints themselves are implemented by Student 2;
the token utilities exist in the foundation.

### Tenant scoping

- The active tenant (`business_id`) is derived from the authenticated principal.
- **Never** accept `business_id` in a create/update body or as a query parameter from the
  client.
- All list/detail responses are implicitly limited to the caller's business.
- Cross-tenant IDs must return `404 not_found`, not `403`, to avoid leaking existence.

### Idempotency and concurrency

- Booking conflicts return HTTP `409` with a stable code such as
  `appointment_slot_taken`.
- Clients must not retry `POST /appointments` blindly; refresh availability first.
- A future `Idempotency-Key` header may be added additively.

---

## 2. Response shapes

### Success

Single resource:

```json
{
  "id": "64b7f0c2a1b2c3d4e5f60718",
  "created_at": "2026-01-10T08:00:00Z",
  "updated_at": "2026-01-10T08:00:00Z"
}
```

Paginated collection:

```json
{
  "items": [],
  "total": 0,
  "page": 1,
  "page_size": 20
}
```

This maps to the shared `Page[T]` schema.

### Error envelope

Every error uses this shape:

```json
{
  "error": {
    "code": "not_found",
    "message": "Appointment not found",
    "details": null,
    "request_id": "0f8c2e9d4a7b4e0c9a1f..."
  }
}
```

Validation errors include field details:

```json
{
  "error": {
    "code": "validation_error",
    "message": "Request validation failed",
    "details": [
      {
        "type": "datetime_from_date_parsing",
        "loc": ["body", "start_at"],
        "msg": "Input should be a valid datetime",
        "input": "not-a-date"
      }
    ],
    "request_id": "..."
  }
}
```

### Status and error codes

| HTTP | `error.code` | Meaning |
| --- | --- | --- |
| 400 | `bad_request` | Malformed or unusable request |
| 401 | `authentication_required` | Missing/invalid/expired token |
| 403 | `permission_denied` | Authenticated but not allowed |
| 404 | `not_found` | Resource does not exist in this tenant |
| 409 | `conflict` | Duplicate/state conflict |
| 409 | `appointment_slot_taken` | Booking overlap or concurrent lock |
| 422 | `validation_error` | Schema/field validation failed |
| 429 | `rate_limited` | Too many requests |
| 500 | `internal_error` | Unexpected server failure (generic message) |
| 503 | — | Health check only: database unavailable |

The request id is echoed in `X-Request-ID` and should be quoted in support reports.

---

## 3. Implemented endpoint

### `GET /api/v1/health`

Public. Checks MongoDB readiness. Owned by Student 1.

**200 OK**

```json
{
  "status": "healthy",
  "service": "BookSync API",
  "database": "connected"
}
```

**503 Service Unavailable**

```json
{
  "status": "degraded",
  "service": "BookSync API",
  "database": "disconnected"
}
```

Response headers include `X-Request-ID` and `X-Process-Time-Ms`.

---

## 4. Authentication contracts

Owner: **Student 2** (`feature/auth-business`). Not implemented.

### `POST /api/v1/auth/register`

Creates an owner account and, optionally, the first business.

Request:

```json
{
  "email": "owner@acme.example",
  "password": "a-strong-password",
  "full_name": "Jordan Lee",
  "business": {
    "name": "Acme Studio",
    "slug": "acme-studio",
    "timezone": "Europe/London",
    "currency": "GBP"
  }
}
```

Rules:

- Email normalized and globally unique.
- Password minimum 8 characters (Student 2 may strengthen).
- `business` optional; omit to create an account before onboarding.
- Slug is unique and lowercase.

Response `201 Created`:

```json
{
  "user": {
    "id": "64b7f0c2a1b2c3d4e5f60718",
    "email": "owner@acme.example",
    "full_name": "Jordan Lee",
    "role": "owner",
    "business_id": "64b7f0c2a1b2c3d4e5f60719",
    "is_active": true,
    "is_email_verified": false
  },
  "business": {
    "id": "64b7f0c2a1b2c3d4e5f60719",
    "name": "Acme Studio",
    "slug": "acme-studio",
    "timezone": "Europe/London",
    "currency": "GBP"
  },
  "access_token": "<jwt>",
  "refresh_token": "<jwt>",
  "token_type": "bearer",
  "expires_in": 1800
}
```

Errors: `409 conflict` (email/slug taken), `422 validation_error`.

### `POST /api/v1/auth/login`

Request:

```json
{
  "email": "owner@acme.example",
  "password": "a-strong-password"
}
```

Response `200 OK`: same token/user shape as registration (without creating a business).

Errors: `401 authentication_required` for bad credentials (do not reveal which field).

### `POST /api/v1/auth/refresh`

```json
{ "refresh_token": "<jwt>" }
```

Response `200 OK`: new access token and rotated refresh token.

Errors: `401` for expired/revoked/wrong-type tokens.

### `POST /api/v1/auth/forgot-password`

```json
{ "email": "owner@acme.example" }
```

Always returns `202 Accepted` with a generic message, whether or not the email exists.
The reset token is delivered by email.

### `POST /api/v1/auth/reset-password`

```json
{ "token": "<reset-token>", "new_password": "new-strong-password" }
```

Response `200 OK`: `{"message": "Password updated"}`. Tokens are single-use and expire.

### `GET /api/v1/auth/me`

Requires Bearer token. Returns the authenticated user:

```json
{
  "id": "64b7f0c2a1b2c3d4e5f60718",
  "email": "owner@acme.example",
  "full_name": "Jordan Lee",
  "role": "owner",
  "business_id": "64b7f0c2a1b2c3d4e5f60719",
  "is_active": true,
  "is_email_verified": false,
  "last_login_at": "2026-01-10T08:00:00Z"
}
```

### `PATCH /api/v1/auth/me` *(optional phase)*

Allows `full_name` and password change with current-password verification. Email changes
require verification. Role and `business_id` cannot be self-modified.

### RBAC

| Role | Intended permissions |
| --- | --- |
| `owner` | Full tenant access, business settings, team management |
| `manager` | Manage appointments, customers, employees/services (no billing/ownership transfer) |
| `staff` | View own schedule and assigned appointments; limited customer fields |

Authorization must be enforced server-side with dependencies, not by hiding UI.

---

## 5. Business contracts

Owner: **Student 2**. Not implemented. All routes require authentication.

### `POST /api/v1/businesses`

Creates the tenant for an authenticated owner without an existing business.

```json
{
  "name": "Acme Studio",
  "slug": "acme-studio",
  "email": "hello@acme.example",
  "phone": "+44 20 0000 0000",
  "timezone": "Europe/London",
  "currency": "GBP",
  "address": "1 Example Street, London"
}
```

Response `201 Created`:

```json
{
  "id": "64b7f0c2a1b2c3d4e5f60719",
  "name": "Acme Studio",
  "slug": "acme-studio",
  "owner_id": "64b7f0c2a1b2c3d4e5f60718",
  "email": "hello@acme.example",
  "phone": "+44 20 0000 0000",
  "timezone": "Europe/London",
  "currency": "GBP",
  "address": "1 Example Street, London",
  "logo_url": null,
  "is_active": true,
  "settings": {
    "currency": "GBP",
    "booking_lead_time_minutes": 0,
    "cancellation_policy_hours": 24,
    "reminder_lead_time_minutes": 1440
  },
  "created_at": "2026-01-10T08:00:00Z",
  "updated_at": "2026-01-10T08:00:00Z"
}
```

A user may own at most one active business in this phase.

### `GET /api/v1/businesses/me`

Returns the caller's business (same resource shape). `404` if not onboarded.

### `PUT /api/v1/businesses/me`

Partial or full update of editable fields: `name`, `email`, `phone`, `timezone`,
`currency`, `address`, `logo_url`. `slug` changes require a uniqueness check and are
owner-only. `owner_id` is immutable.

### `PUT /api/v1/businesses/me/settings`

```json
{
  "currency": "GBP",
  "booking_lead_time_minutes": 60,
  "cancellation_policy_hours": 48,
  "reminder_lead_time_minutes": 1440
}
```

Response `200 OK`: updated `BusinessSettings`.

Future public route (not in this phase): `GET /api/v1/public/businesses/{slug}` for a
booking page.

---

## 6. Employee contracts

Owner: **Student 3**. Not implemented. All routes require authentication and tenant scope.

### `GET /api/v1/employees`

Query: `page`, `page_size`, `is_active` (bool), `search` (name/email), optional
`service_id`.

Response `200 OK`:

```json
{
  "items": [
    {
      "id": "64b7f0c2a1b2c3d4e5f60720",
      "business_id": "64b7f0c2a1b2c3d4e5f60719",
      "user_id": null,
      "full_name": "Mia Chen",
      "email": "mia@acme.example",
      "phone": "+44 20 0000 0001",
      "job_title": "Senior Stylist",
      "bio": null,
      "color": "#6366f1",
      "is_active": true,
      "working_hours": [
        {
          "day_of_week": 0,
          "start_time": "09:00:00",
          "end_time": "17:00:00",
          "is_active": true
        }
      ],
      "service_ids": ["64b7f0c2a1b2c3d4e5f60721"]
    }
  ],
  "total": 1,
  "page": 1,
  "page_size": 20
}
```

### `POST /api/v1/employees`

```json
{
  "full_name": "Mia Chen",
  "email": "mia@acme.example",
  "phone": "+44 20 0000 0001",
  "job_title": "Senior Stylist",
  "color": "#6366f1",
  "working_hours": [
    { "day_of_week": 0, "start_time": "09:00", "end_time": "17:00" }
  ],
  "service_ids": []
}
```

Response `201 Created` with the employee. Errors: `409` duplicate email within the
business, `422` invalid window or weekday.

### `PUT /api/v1/employees/{employee_id}`

Updates profile, `is_active`, working hours and service assignment. Omitted fields remain
unchanged (choose PATCH semantics or require full replacement; document the chosen
behavior in the implementation).

### `DELETE /api/v1/employees/{employee_id}`

Soft deactivation (`is_active = false`). Returns `200 OK` with a message, not a hard
delete, so historical appointments remain valid. If the employee has future confirmed
appointments, return `409 conflict` with details.

### Availability and leave *(Student 3, planned)*

- `PUT /api/v1/employees/{employee_id}/working-hours`
- `POST /api/v1/employees/{employee_id}/time-off`
- `GET /api/v1/employees/{employee_id}/time-off`
- `DELETE /api/v1/employees/{employee_id}/time-off/{id}`

Booking-time availability (`GET /appointments/availability`) belongs to Student 4 and
consumes these rules.

---

## 7. Service contracts

Owner: **Student 3**. Not implemented.

### `GET /api/v1/services`

Query: `page`, `page_size`, `is_active`, `search`, optional `employee_id`.

Response `200 OK`:

```json
{
  "items": [
    {
      "id": "64b7f0c2a1b2c3d4e5f60721",
      "business_id": "64b7f0c2a1b2c3d4e5f60719",
      "name": "Haircut & style",
      "description": "Cut, wash and finish",
      "duration_minutes": 45,
      "buffer_minutes": 10,
      "price_cents": 4500,
      "currency": "GBP",
      "is_active": true,
      "employee_ids": ["64b7f0c2a1b2c3d4e5f60720"]
    }
  ],
  "total": 1,
  "page": 1,
  "page_size": 20
}
```

### `POST /api/v1/services`

```json
{
  "name": "Haircut & style",
  "description": "Cut, wash and finish",
  "duration_minutes": 45,
  "buffer_minutes": 10,
  "price_cents": 4500,
  "currency": "GBP",
  "employee_ids": ["64b7f0c2a1b2c3d4e5f60720"]
}
```

Response `201 Created`. Errors: `409` duplicate name per business, `422` invalid
duration/price, `404` an employee ID is not in this tenant.

### `PUT /api/v1/services/{service_id}` and `DELETE /api/v1/services/{service_id}`

Update fields or soft-deactivate. A service referenced by future confirmed appointments
must not be hard-deleted; return `409` if deactivation would break them.

---

## 8. Customer contracts

Owner: **Student 4**. Not implemented.

### `GET /api/v1/customers`

Query: `page`, `page_size`, `search` (name/email/phone), `is_active`.

```json
{
  "items": [
    {
      "id": "64b7f0c2a1b2c3d4e5f60722",
      "business_id": "64b7f0c2a1b2c3d4e5f60719",
      "full_name": "Alex Morgan",
      "email": "alex@example.com",
      "phone": "+44 7700 900000",
      "timezone": "Europe/London",
      "notes": null,
      "tags": ["regular"],
      "marketing_opt_in": false,
      "is_active": true
    }
  ],
  "total": 1,
  "page": 1,
  "page_size": 20
}
```

### `POST /api/v1/customers`

```json
{
  "full_name": "Alex Morgan",
  "email": "alex@example.com",
  "phone": "+44 7700 900000",
  "timezone": "Europe/London",
  "tags": ["regular"],
  "marketing_opt_in": false
}
```

Rules: at least one of `email`/`phone`; email unique per business when present.

Response `201 Created` with the customer. Errors: `409` duplicate email in the tenant.

### `GET /api/v1/customers/{customer_id}` and `PUT /api/v1/customers/{customer_id}`

Detail and update. Include recent booking history in a sub-resource
(`GET /api/v1/customers/{customer_id}/appointments`) rather than embedding unbounded
history in the customer document.

---

## 9. Appointment contracts

Owner: **Student 4**. Not implemented. Timezone and concurrency rules are critical.

### `POST /api/v1/appointments`

```json
{
  "employee_id": "64b7f0c2a1b2c3d4e5f60720",
  "service_id": "64b7f0c2a1b2c3d4e5f60721",
  "customer_id": "64b7f0c2a1b2c3d4e5f60722",
  "start_at": "2026-02-02T10:00:00Z",
  "timezone": "Europe/London",
  "source": "dashboard",
  "notes": "First visit"
}
```

Server responsibilities:

- Validate all references belong to the caller's `business_id`.
- Load service duration/buffer/price; compute `end_at` and snapshot `duration_minutes`,
  `price_cents`, `currency`.
- Validate working hours, leave, active statuses and slot alignment.
- Run the concurrency guard (see database design).
- Return `409 appointment_slot_taken` on conflict; do not partially write.

Response `201 Created`:

```json
{
  "id": "64b7f0c2a1b2c3d4e5f60723",
  "business_id": "64b7f0c2a1b2c3d4e5f60719",
  "employee_id": "64b7f0c2a1b2c3d4e5f60720",
  "service_id": "64b7f0c2a1b2c3d4e5f60721",
  "customer_id": "64b7f0c2a1b2c3d4e5f60722",
  "start_at": "2026-02-02T10:00:00Z",
  "end_at": "2026-02-02T10:55:00Z",
  "timezone": "Europe/London",
  "status": "confirmed",
  "source": "dashboard",
  "duration_minutes": 45,
  "price_cents": 4500,
  "currency": "GBP",
  "notes": "First visit",
  "created_by": "64b7f0c2a1b2c3d4e5f60718",
  "created_at": "2026-01-10T08:00:00Z",
  "updated_at": "2026-01-10T08:00:00Z"
}
```

`internal_notes` is staff-only and may be omitted from customer-facing responses.

### `GET /api/v1/appointments`

Query: `from`, `to` (UTC instants, required or bounded), `employee_id`, `customer_id`,
`service_id`, `status`, `page`, `page_size`. Response: `Page[AppointmentRead]`.

Calendar views request a bounded date range; unbounded lists are rejected with `422`.

### `GET /api/v1/appointments/{appointment_id}`

Returns one appointment scoped to the tenant. `404` for other tenants.

### `PUT /api/v1/appointments/{appointment_id}`

Reschedule/update:

```json
{
  "start_at": "2026-02-03T14:00:00Z",
  "timezone": "Europe/London",
  "status": "confirmed",
  "notes": "Rescheduled by phone"
}
```

The server recomputes `end_at` from the original service duration, revalidates the target
slot and returns `409` if unavailable. Status transitions must be validated
(e.g. `completed` cannot return to `pending` without an explicit policy).

### `DELETE /api/v1/appointments/{appointment_id}`

Cancels rather than deletes:

```json
{ "reason": "Customer requested cancellation" }
```

Response `200 OK` with the updated appointment (`status: "cancelled"`,
`cancelled_at`, `cancellation_reason`). Historical records remain for analytics.

### `GET /api/v1/appointments/availability` *(planned)*

Query: `employee_id`, `service_id`, `from`, `to` (or `date`), optional `timezone`.

```json
{
  "employee_id": "64b7f0c2a1b2c3d4e5f60720",
  "service_id": "64b7f0c2a1b2c3d4e5f60721",
  "timezone": "Europe/London",
  "slots": [
    { "start_at": "2026-02-02T09:00:00Z", "end_at": "2026-02-02T09:55:00Z" }
  ]
}
```

Availability is computed from working hours, leave, existing active appointments and
buffers. Student 4 owns this logic; Student 3 owns its employee/leave inputs.

---

## 10. Analytics contracts

Owner: **Student 5** (read models + frontend), consuming Student 4's appointment data.
Not implemented.

### `GET /api/v1/analytics/overview`

Query: `from`, `to` (required date range), optional `timezone` (defaults to the
business timezone), optional `compare` (`previous_period`).

```json
{
  "range": {
    "from": "2026-01-01T00:00:00Z",
    "to": "2026-02-01T00:00:00Z",
    "timezone": "Europe/London"
  },
  "currency": "GBP",
  "appointments": {
    "total": 128,
    "completed": 102,
    "cancelled": 14,
    "no_show": 12,
    "completion_rate": 0.7969
  },
  "revenue": {
    "gross_cents": 459000,
    "completed_cents": 417000
  },
  "customers": {
    "total": 84,
    "new": 21,
    "returning": 63
  },
  "utilization": {
    "booked_minutes": 5610,
    "available_minutes": 9600,
    "rate": 0.5844
  }
}
```

Rules:

- Always filter and group by `business_id`.
- Return integer cents; never floats for money.
- Rates are decimals between 0 and 1, documented consistently.
- Calendar grouping uses the business timezone.
- No customer PII in aggregate payloads.
- Heavy reports may be cached in Redis with tenant-specific keys; invalidate on booking
  changes or use a short TTL.

Future additive endpoints: `GET /analytics/revenue`, `GET /analytics/appointments`,
`GET /analytics/employees`.

---

## 11. Contract change process

1. Open a discussion with the affected owner(s) and the Team Leader.
2. Update this document and the relevant Pydantic schemas in the same PR.
3. Keep changes additive within v1: new optional fields, new endpoints, new enum values
   that clients can ignore.
4. Breaking changes (renamed/removed fields, changed semantics, narrowed enums) require a
   new major version or a coordinated migration.
5. Student 5 updates the frontend types and services in the same integration window.
6. The Team Leader verifies the OpenAPI document after merging.

### Contract review checklist

- [ ] Request/response examples are valid JSON.
- [ ] Tenant scoping is explicit.
- [ ] Timezone behavior is defined.
- [ ] Money is integer minor units.
- [ ] Error codes and status codes are documented.
- [ ] Pagination is defined for collections.
- [ ] Authorization roles are stated.
- [ ] Frontend consumer has acknowledged the change.

---

## 12. OpenAPI

FastAPI generates the schema automatically from the routers:

- JSON: `GET /api/v1/openapi.json`
- Swagger UI: `GET /docs`
- ReDoc: `GET /redoc`

Empty module routers produce no paths until their owners add endpoints. The health
endpoint is always present. The OpenAPI document is the machine-readable complement to
this file; this file remains the human-facing contract and design rationale.
