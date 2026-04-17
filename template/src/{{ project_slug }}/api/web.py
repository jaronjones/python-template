"""Web routes serving HTML via HTMX."""

from litestar import get
from litestar.response import Template


@get("/")
async def index() -> Template:
    return Template(template_name="index.html")
