"""Serve the API and, when built, the offline-friendly React client."""

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.types import ASGIApp, Receive, Scope, Send

from app.api.v1.router import router


class BodyLimit:
    """Bound bytes before JSON or multipart parsing, including chunked bodies."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or scope["method"] not in {"POST", "PUT", "PATCH", "DELETE"}:
            await self.app(scope, receive, send)
            return
        is_upload = scope["path"].rstrip("/") == "/api/v1/resumes/extract"
        limit = 2 * 1024 * 1024 + 16384 if is_upload else 512 * 1024
        body = bytearray()
        while True:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            if len(body) + len(message["body"]) > limit:
                detail = (
                    "Choose a file up to 2 MB."
                    if is_upload
                    else "Reduce the request to 512 KB."
                )
                response = JSONResponse({"detail": detail}, status_code=413)
                await response(scope, receive, send)
                return
            body.extend(message["body"])
            if not message.get("more_body"):
                break

        consumed = False

        async def replay():
            nonlocal consumed
            if consumed:
                return await receive()
            consumed = True
            return {"type": "http.request", "body": bytes(body), "more_body": False}

        await self.app(scope, replay, send)


app = FastAPI(
    title="DOXA",
    version="0.1.0",
    docs_url=None,
    redoc_url=None,
    description="Stateless résumé comparison and project planning.",
)
app.add_middleware(BodyLimit)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type", "Authorization"],
)
app.include_router(router)


@app.middleware("http")
async def private_responses(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    if request.url.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    return response


@app.exception_handler(RequestValidationError)
async def invalid_request(request: Request, error: RequestValidationError):
    # Never echo Pydantic's 'input' field (which may contain a whole résumé).
    if request.url.path.startswith("/api/v1/jobs"):
        return JSONResponse(
            status_code=422,
            content={
                "detail": "Check the job ID and filters. Use pages 1–1000 and page sizes 1–50."
            },
        )
    issue = error.errors()[0]
    field = issue["loc"][1] if len(issue["loc"]) > 1 else ""
    fields = {
        "resume_text": "Enter a résumé between 1 and 20,000 characters.",
        "job_text": "Enter a job description between 1 and 20,000 characters.",
        "file": "Choose a PDF, DOCX or TXT file.",
        "password": "Use a password between 12 and 128 characters.",
        "email": "Use a valid email address.",
        "share_resume": "Confirm sharing the selected résumé with this employer.",
        "display_name": "Enter a display name between 1 and 100 characters.",
    }
    detail = fields.get(field, "Check the JSON fields and value types.")
    if field in {"candidate_skills", "required_skills", "preferred_skills"}:
        detail = f"Use up to 200 nonblank skills of up to 80 characters in {field}."
    return JSONResponse(status_code=422, content={"detail": detail})


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


# Use bundled Swagger UI 5 assets so OpenAPI 3.1 renders without a CDN.
app.mount(
    "/docs-assets",
    StaticFiles(packages=[("fastapi_offline", "static")]),
    name="swagger-ui",
)


@app.get("/docs", include_in_schema=False)
def documentation():
    return get_swagger_ui_html(
        openapi_url="/openapi.json",
        title="DOXA API",
        swagger_js_url="/docs-assets/swagger-ui-bundle.js",
        swagger_css_url="/docs-assets/swagger-ui.css",
        swagger_favicon_url="/docs-assets/favicon.png",
        swagger_ui_parameters={"validatorUrl": None},
    )


dist = Path(__file__).resolve().parents[3] / "frontend" / "dist"
if (dist / "index.html").is_file():
    app.mount("/assets", StaticFiles(directory=dist / "assets"), name="assets")

    @app.get("/", include_in_schema=False)
    @app.get("/projects", include_in_schema=False)
    def client() -> FileResponse:
        return FileResponse(dist / "index.html", headers={"Cache-Control": "no-cache"})

    @app.get("/doxa.svg", include_in_schema=False)
    def favicon() -> FileResponse:
        return FileResponse(dist / "doxa.svg")
