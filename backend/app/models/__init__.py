"""Beanie document models, one file per feature owner.

Imports stay out of this file on purpose: `app.database.registry` discovers
concrete models automatically. Import concrete classes directly, e.g.:

    from app.models.user import User
    from app.models.appointment import Appointment
"""
