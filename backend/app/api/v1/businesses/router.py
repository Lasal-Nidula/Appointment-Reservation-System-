"""Business profile API routes.

OWNER: Student 2 - feature/auth-business
Routes are mounted at /api/v1/businesses. Tenant scoping derives from the
authenticated user, never from a client-supplied business_id.
"""

from fastapi import APIRouter

router = APIRouter()

# TODO(Student 2): POST /, GET /me, PUT /me, PUT /me/settings.
