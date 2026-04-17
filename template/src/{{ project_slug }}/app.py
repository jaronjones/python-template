"""Litestar application factory."""

from pathlib import Path

from litestar import Litestar
from litestar.contrib.jinja import JinjaTemplateEngine
from litestar.static_files import create_static_files_router
from litestar.template.config import TemplateConfig

from {{ project_slug }}.api.health import health_check
from {{ project_slug }}.api.v1.version import get_version
from {{ project_slug }}.api.web import index

TEMPLATES_DIR = Path(__file__).parent / "templates"
STATIC_DIR = Path(__file__).parent / "static"


def create_app() -> Litestar:
    route_handlers = [
        index,
        health_check,
        get_version,
    ]

    if STATIC_DIR.is_dir():
        route_handlers.append(create_static_files_router(path="/static", directories=[STATIC_DIR]))

    return Litestar(
        route_handlers=route_handlers,
        template_config=TemplateConfig(
            directory=TEMPLATES_DIR,
            engine=JinjaTemplateEngine,
        ),
    )
