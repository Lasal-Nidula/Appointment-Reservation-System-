## Summary

<!-- What changed and why? Link the issue/checklist item. -->

## Owner and branch

- Student / role:
- Branch:
- Module(s):

## Type of change

- [ ] Feature
- [ ] Bug fix
- [ ] Refactor
- [ ] Tests
- [ ] Documentation
- [ ] Infrastructure / dependencies
- [ ] Shared API or database contract change

## What was tested

<!-- State exact commands and results. Do not claim untested behavior. -->

```bash
# backend
cd backend
pytest
ruff check app tests
ruff format --check app tests

# frontend
cd ../frontend
npm run typecheck
npm run build
```

Result:

## Tenant, timezone and money checklist

- [ ] All tenant queries filter by `business_id` resolved from the authenticated user.
- [ ] Referenced employee/service/customer IDs are validated within the same tenant.
- [ ] Instants are stored as timezone-aware UTC; display timezone is explicit.
- [ ] Money uses integer minor units (`price_cents`) and an ISO-4217 currency.

## Contract and data impact

- [ ] No API contract change.
- [ ] `docs/api/api-contracts.md` updated.
- [ ] No database/index change.
- [ ] `docs/database/database-design.md` updated.
- [ ] Frontend consumer (Student 5) notified of contract changes.
- [ ] Dependency change approved by the Team Leader.

## Screenshots (UI changes)

<!-- Include desktop and mobile screenshots plus loading/empty/error states. -->

## Review checklist

- [ ] Branch rebased on latest `origin/main`.
- [ ] Only owned files changed, or shared changes approved.
- [ ] No secrets, `.env`, local data or generated artifacts committed.
- [ ] Documentation updated.
- [ ] Team Leader review requested.
