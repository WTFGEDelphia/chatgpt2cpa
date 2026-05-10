import json
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .converter import build_codex_auth_json
from .schemas import ConvertRequest, ErrorResponse, ExportFormat, ExportResponse
from .sub2api_converter import build_sub2api_json

BASE_DIR = Path(__file__).resolve().parent
TEMPLATES = Jinja2Templates(directory=str(BASE_DIR / "templates"))

app = FastAPI(title="chatgpt2cpa")
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")


@app.get("/", response_class=HTMLResponse)
def index(request: Request) -> HTMLResponse:
    return TEMPLATES.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "session_url": "https://chatgpt.com/api/auth/session",
        },
    )


@app.post(
    "/api/convert",
    response_model=ExportResponse,
    responses={400: {"model": ErrorResponse}},
)
def convert(payload: ConvertRequest) -> ExportResponse:
    try:
        source = json.loads(payload.raw_json)
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=400, detail="输入不是合法 JSON。") from exc

    try:
        if payload.export_format == ExportFormat.SUB2API:
            result = build_sub2api_json(source, payload.filename)
            return ExportResponse(
                export_format=ExportFormat.SUB2API,
                filename=result.filename,
                download_data=result.payload_data,
                warnings=result.warnings,
                auth_data=None,
            )

        result = build_codex_auth_json(source, payload.filename)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return ExportResponse(
        export_format=ExportFormat.CPA,
        filename=result.filename,
        download_data=result.auth_data,
        auth_data=result.auth_data,
        warnings=result.warnings,
    )
