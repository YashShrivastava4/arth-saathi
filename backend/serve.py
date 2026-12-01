"""Serve the built frontend and API from one origin."""
import os
from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from main import app as api

DIST_DIR = Path(os.getenv("STATIC_DIR", str(Path(__file__).resolve().parent.parent / "dist")))
app = FastAPI(title="ArthSaathi", docs_url=None, redoc_url=None, openapi_url=None)
app.mount("/api", api)


@app.get("/", include_in_schema=False)
def frontend():
    index = DIST_DIR / "index.html"
    if not index.is_file():
        return JSONResponse(
            {"error": "Frontend build is missing. Run npm ci and npm run build, then restart the server."},
            status_code=503,
        )
    return FileResponse(index)


if (DIST_DIR / "assets").is_dir():
    app.mount("/assets", StaticFiles(directory=DIST_DIR / "assets"), name="frontend-assets")

# Original API URLs remain available for Vite, Swagger, and local integrations.
# Keep last so these routes cannot hide the frontend and static assets.
app.mount("/", api)
