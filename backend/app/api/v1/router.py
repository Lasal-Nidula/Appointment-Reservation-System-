"""API v1 router aggregator - SHARED FILE (Student 1).

All feature routers are mounted here once. Module owners never edit this file
to add endpoints: add routes to their own `api/v1/<module>/router.py` instead.
This is the primary safeguard against merge conflicts in five parallel branches.
"""

from fastapi import APIRouter

from app.api.v1.analytics import router as analytics_router
from app.api.v1.appointments import router as appointments_router
from app.api.v1.auth import router as auth_router
from app.api.v1.businesses import router as businesses_router
from app.api.v1.customers import router as customers_router
from app.api.v1.employees import router as employees_router
from app.api.v1.health import router as health_router
from app.api.v1.services import router as services_router

api_router = APIRouter()

api_router.include_router(health_router, prefix="/health", tags=["Health"])
api_router.include_router(auth_router, prefix="/auth", tags=["Authentication"])
api_router.include_router(businesses_router, prefix="/businesses", tags=["Businesses"])
api_router.include_router(employees_router, prefix="/employees", tags=["Employees"])
api_router.include_router(services_router, prefix="/services", tags=["Services"])
api_router.include_router(appointments_router, prefix="/appointments", tags=["Appointments"])
api_router.include_router(customers_router, prefix="/customers", tags=["Customers"])
api_router.include_router(analytics_router, prefix="/analytics", tags=["Analytics"])
