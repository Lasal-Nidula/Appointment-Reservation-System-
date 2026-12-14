"""BookSync backend application package.

Modular monolith layout:

    app/api/v1/<module>/   HTTP layer - one package per feature owner
    app/models/<module>    Beanie documents - one file per feature owner
    app/schemas/<module>   Pydantic request/response models
    app/repositories/      Persistence access, one file per feature owner
    app/services/          Business logic, one file per feature owner
    app/core/              Shared config, security, errors, logging (Student 1)
    app/database/          Mongo/Beanie/Redis lifecycle (Student 1)
    app/workers/           Celery app and deferred jobs (Student 1 + Student 4)

Only the foundation is implemented here. Feature modules are intentionally
empty routers until their owners implement the documented API contracts.
"""

__version__ = "0.1.0"
