import json

from fastapi.testclient import TestClient

from chatgpt2cpa.app import app
from tests.helpers import sample_session_payload


def test_convert_endpoint_defaults_to_cpa_export() -> None:
    client = TestClient(app)
    payload = sample_session_payload(include_id_token=True)

    response = client.post(
        "/api/convert",
        json={"raw_json": json.dumps(payload), "filename": "my-auth"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["export_format"] == "cpa"
    assert body["filename"] == "my-auth-cpa.json"
    assert body["download_data"]["type"] == "codex"
    assert body["auth_data"]["type"] == "codex"
    assert body["auth_data"]["email"] == "demo@example.com"
    assert body["download_data"]["access_token"] == payload["access_token"]
    assert body["warnings"] == []


def test_convert_endpoint_returns_sub2api_payload_when_requested() -> None:
    client = TestClient(app)
    payload = sample_session_payload(include_id_token=False)

    response = client.post(
        "/api/convert",
        json={
            "raw_json": json.dumps(payload),
            "filename": "",
            "export_format": "sub2api",
        },
    )

    assert response.status_code == 200
    body = response.json()
    account = body["download_data"]["accounts"][0]
    credentials = account["credentials"]
    assert body["export_format"] == "sub2api"
    assert body["filename"] == "pasted-json-sub2api.json"
    assert body["download_data"]["type"] == "sub2api-data"
    assert account["name"] == "demo@example.com"
    assert credentials["type"] == "codex"
    assert credentials["chatgpt_account_id"] == "acc_1234567890"
    assert credentials["chatgpt_plan_type"] == "plus"
    assert credentials["id_token_synthetic"] is True
    assert "source_format" not in credentials
    assert body["auth_data"] is None


def test_convert_endpoint_returns_sub2api_warnings_when_tokens_missing() -> None:
    client = TestClient(app)
    payload = sample_session_payload(include_id_token=False)
    payload.pop("refresh_token")

    response = client.post(
        "/api/convert",
        json={
            "raw_json": json.dumps(payload),
            "filename": "sub2api",
            "export_format": "sub2api",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert any("缺少 refresh_token" in warning for warning in body["warnings"])


def test_convert_endpoint_returns_cockpit_payload_when_requested() -> None:
    client = TestClient(app)
    payload = sample_session_payload(include_id_token=True)

    response = client.post(
        "/api/convert",
        json={"raw_json": json.dumps(payload), "filename": "cockpit", "export_format": "cockpit"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["export_format"] == "cockpit"
    assert body["filename"] == "cockpit-cockpit.json"
    assert body["account_count"] == 1
    assert body["skipped"] == []
    assert body["download_data"]["type"] == "codex"
    assert body["download_data"]["account_id"] == "acc_1234567890"
    assert body["auth_data"] == body["download_data"]


def test_convert_endpoint_returns_multiple_cpa_payloads_from_nested_json() -> None:
    client = TestClient(app)
    first = sample_session_payload(include_id_token=True)
    second = sample_session_payload(include_id_token=False)
    second["user"]["email"] = "second@example.com"

    response = client.post(
        "/api/convert",
        json={
            "raw_json": json.dumps({"data": {"sessions": [first, second]}}),
            "filename": "batch",
            "export_format": "cpa",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["export_format"] == "cpa"
    assert body["filename"] == "batch-cpa.json"
    assert body["account_count"] == 2
    assert isinstance(body["download_data"], list)
    assert [item["email"] for item in body["download_data"]] == ["demo@example.com", "second@example.com"]
    assert body["auth_data"] == body["download_data"]


def test_convert_endpoint_returns_400_when_no_session_record_found() -> None:
    client = TestClient(app)

    response = client.post(
        "/api/convert",
        json={"raw_json": json.dumps({"user": {"email": "demo@example.com"}}), "filename": "", "export_format": "cpa"},
    )

    assert response.status_code == 400
    assert response.json() == {"detail": "未找到包含 access_token 的 session 对象。"}


def test_convert_endpoint_returns_400_for_invalid_json() -> None:
    client = TestClient(app)

    response = client.post(
        "/api/convert",
        json={"raw_json": "{", "filename": "", "export_format": "cpa"},
    )

    assert response.status_code == 400
    assert response.json() == {"detail": "输入不是合法 JSON。"}


def test_favicon_endpoint_returns_icon() -> None:
    client = TestClient(app)

    response = client.get("/favicon.ico")

    assert response.status_code == 200
    assert response.headers.get("content-type", "").split(";")[0] in {
        "image/x-icon",
        "image/vnd.microsoft.icon",
    }
    assert response.content
