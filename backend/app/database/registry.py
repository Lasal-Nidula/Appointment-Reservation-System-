"""Automatic discovery of Beanie document models.

Why: Beanie needs the complete document list when `init_beanie()` runs. Rather
than forcing every student to edit a shared registry (a guaranteed merge
conflict hotspot), concrete subclasses of `app.models.base.BaseDocument` are
discovered from every module in `app.models`.

Convention:
  * concrete models live in `app/models/<module>.py`;
  * abstract bases set `__abstract__ = True`;
  * the models package `__init__.py` stays import-free.
"""

from __future__ import annotations

import importlib
import pkgutil

from beanie import Document

import app.models as models_package

_SKIP_MODULES = {"base", "enums"}


def _walk_subclasses(cls: type) -> list[type]:
    found: list[type] = []
    for subclass in cls.__subclasses__():
        found.append(subclass)
        found.extend(_walk_subclasses(subclass))
    return found


def discover_document_models() -> list[type[Document]]:
    """Import every model module and return concrete document classes."""

    for module_info in pkgutil.iter_modules(
        models_package.__path__, prefix=f"{models_package.__name__}."
    ):
        short_name = module_info.name.rsplit(".", 1)[-1]
        if short_name.startswith("_") or short_name in _SKIP_MODULES:
            continue
        importlib.import_module(module_info.name)

    documents: list[type[Document]] = []
    seen: set[type[Document]] = set()

    for candidate in _walk_subclasses(Document):
        if candidate in seen:
            continue
        seen.add(candidate)
        if candidate.__dict__.get("__abstract__", False):
            continue
        if not candidate.__module__.startswith(f"{models_package.__name__}."):
            continue
        documents.append(candidate)

    return sorted(documents, key=lambda document: document.__name__)
