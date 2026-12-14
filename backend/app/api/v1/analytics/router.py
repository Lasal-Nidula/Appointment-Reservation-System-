"""Analytics and reporting API routes.

OWNER: Student 4 - feature/appointments (read models over appointments)
UI consumption: Student 5 - feature/frontend-dashboard
Routes are mounted at /api/v1/analytics.
"""

from fastapi import APIRouter

router = APIRouter()

# TODO(Student 4): GET /overview, GET /revenue, GET /appointments.
# All aggregations must filter by the caller's business_id.
