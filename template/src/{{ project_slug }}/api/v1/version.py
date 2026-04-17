"""``GET /api/v1/version`` — return the build version."""

from litestar import get

from {{ project_slug }}.version import VERSION


@get("/api/v1/version")
async def get_version() -> dict[str, str]:
    return {"version": VERSION}
