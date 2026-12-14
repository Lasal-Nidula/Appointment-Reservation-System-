"""Service layer: business rules and orchestration.

Add `<module>_service.py` per module. Services accept/return Pydantic schemas or
domain values, enforce tenant scoping, and raise `app.core.errors.AppError`
subclasses. Keep FastAPI request/response objects out of this layer.

Ownership follows the owning feature module (Students 2-4).
"""
