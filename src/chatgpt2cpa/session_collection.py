from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class SessionRecord:
    value: dict[str, Any] = field(repr=False)
    source_name: str
    path: str


def get_path_value(source: dict[str, Any], *paths: str) -> str:
    for path in paths:
        current: Any = source
        found = True
        for part in path.split("."):
            if isinstance(current, dict) and part in current:
                current = current[part]
            else:
                found = False
                break
        if found:
            text = stringify_token_value(current)
            if text:
                return text
    return ""


def stringify_token_value(value: Any) -> str:
    if isinstance(value, str):
        return value.strip()
    return ""


def has_access_token(value: dict[str, Any]) -> bool:
    return bool(
        get_path_value(
            value,
            "access_token",
            "accessToken",
            "token.access_token",
            "token.accessToken",
            "credentials.access_token",
            "credentials.accessToken",
        )
    )


def collect_session_records(value: Any, source_name: str = "pasted-json") -> list[SessionRecord]:
    records: list[SessionRecord] = []
    visited: set[int] = set()

    def visit(item: Any, path: str) -> None:
        if not isinstance(item, (dict, list)):
            return

        identity = id(item)
        if identity in visited:
            return
        visited.add(identity)

        if isinstance(item, dict):
            if has_access_token(item):
                records.append(SessionRecord(value=item, source_name=source_name, path=path))
                return
            for key, child in item.items():
                visit(child, f"{path}.{key}")
            return

        for index, child in enumerate(item):
            visit(child, f"{path}[{index}]")

    visit(value, "$")
    return records
