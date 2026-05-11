from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class ExportFormat(str, Enum):
    CPA = "cpa"
    SUB2API = "sub2api"
    COCKPIT = "cockpit"


class ConvertRequest(BaseModel):
    raw_json: str
    filename: str = ""
    export_format: ExportFormat = ExportFormat.CPA


class ExportResponse(BaseModel):
    export_format: ExportFormat
    filename: str
    download_data: dict[str, Any] | list[dict[str, Any]]
    auth_data: dict[str, Any] | list[dict[str, Any]] | None = None
    warnings: list[str] = Field(default_factory=list)
    skipped: list[str] = Field(default_factory=list)
    account_count: int = 0


class ConversionResult(BaseModel):
    filename: str
    auth_data: dict[str, Any]
    warnings: list[str] = Field(default_factory=list)


class Sub2ApiConversionResult(BaseModel):
    filename: str
    payload_data: dict[str, Any]
    warnings: list[str] = Field(default_factory=list)


class ErrorResponse(BaseModel):
    detail: str
