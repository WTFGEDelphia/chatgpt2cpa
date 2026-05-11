import json
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .converter import build_cockpit_auth_json, build_codex_auth_json
from .schemas import ConvertRequest, ErrorResponse, ExportFormat, ExportResponse
from .session_collection import collect_session_records
from .sub2api_converter import build_sub2api_json_from_sessions

BASE_DIR = Path(__file__).resolve().parent
TEMPLATES = Jinja2Templates(directory=str(BASE_DIR / "templates"))

app = FastAPI(title="chatgpt2cpa")
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")


@app.get("/favicon.ico", include_in_schema=False)
def favicon() -> FileResponse:
    return FileResponse(BASE_DIR / "static" / "favicon.ico", media_type="image/x-icon")


@app.get("/", response_class=HTMLResponse)
def index(request: Request) -> HTMLResponse:
    return TEMPLATES.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "session_url": "https://chatgpt.com/api/auth/session",
        },
    )


def one_or_many(items: list[dict[str, object]]) -> dict[str, object] | list[dict[str, object]]:
    return items[0] if len(items) == 1 else items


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

    records = collect_session_records(source)
    if not records:
        raise HTTPException(status_code=400, detail="未找到包含 access_token 的 session 对象。")

    try:
        if payload.export_format == ExportFormat.SUB2API:
            result = build_sub2api_json_from_sessions(records, payload.filename)
            return ExportResponse(
                export_format=ExportFormat.SUB2API,
                filename=result.filename,
                download_data=result.payload_data,
                warnings=result.warnings,
                auth_data=None,
                skipped=[],
                account_count=len(result.payload_data.get("accounts", [])),
            )
        if payload.export_format == ExportFormat.COCKPIT:
            results = [build_cockpit_auth_json(record.value, payload.filename) for record in records]
            converted = [result.auth_data for result in results]
            return ExportResponse(
                export_format=ExportFormat.COCKPIT,
                filename=results[0].filename,
                download_data=one_or_many(converted),
                warnings=[warning for result in results for warning in result.warnings],
                auth_data=one_or_many(converted),
                skipped=[],
                account_count=len(converted),
            )

        results = [build_codex_auth_json(record.value, payload.filename) for record in records]
        converted = [result.auth_data for result in results]
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return ExportResponse(
        export_format=ExportFormat.CPA,
        filename=results[0].filename,
        download_data=one_or_many(converted),
        auth_data=one_or_many(converted),
        warnings=[warning for result in results for warning in result.warnings],
        skipped=[],
        account_count=len(converted),
    )
