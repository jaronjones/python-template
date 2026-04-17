"""Litestar application factory."""

from pathlib import Path

from litestar import Litestar, Router
from litestar.config.cors import CORSConfig
from litestar.config.csrf import CSRFConfig
from litestar.di import Provide
from litestar.plugins.jinja import JinjaTemplateEngine
from litestar.static_files import create_static_files_router
from litestar.template.config import TemplateConfig

from {{ project_slug }} import config
from {{ project_slug }}.api.health import health_check
from {{ project_slug }}.api.v1.version import get_version
from {{ project_slug }}.api.web import index

TEMPLATES_DIR = Path(__file__).parent / "templates"
STATIC_DIR = Path(__file__).parent / "static"


def create_app() -> Litestar:
    cfg = config.load()

    v1_router = Router(path="/api/v1", route_handlers=[get_version])

    route_handlers: list = [index, health_check, v1_router]

    if STATIC_DIR.is_dir():
        route_handlers.append(create_static_files_router(path="/static", directories=[STATIC_DIR]))

    return Litestar(
        route_handlers=route_handlers,
        dependencies={"config": Provide(lambda: cfg, sync_to_thread=False)},
        template_config=TemplateConfig(
            directory=TEMPLATES_DIR,
            engine=JinjaTemplateEngine,
        ),
        cors_config=CORSConfig(
            allow_origins=["*"],
            allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH"],
            allow_headers=["*"],
        ),
        csrf_config=CSRFConfig(secret=cfg.csrf_secret),
    )
