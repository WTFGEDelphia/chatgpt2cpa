from chatgpt2cpa.converter import (
    build_cockpit_auth_json,
    build_codex_auth_json,
    extract_session_fields,
    normalize_auth_filename,
    normalize_cockpit_filename,
)
from tests.helpers import sample_session_payload


def test_extract_session_fields_resolves_nested_session_values() -> None:
    source = sample_session_payload(include_id_token=True)

    fields = extract_session_fields(source)

    assert fields["email"] == "demo@example.com"
    assert fields["account_id"] == "acc_1234567890"
    assert fields["plan_type"] == "plus"
    assert fields["user_id"] == "user_123"
    assert fields["access_token"] == source["access_token"]
    assert fields["refresh_token"] == "refresh-demo"


def test_extract_session_fields_reads_credentials_access_token() -> None:
    source = sample_session_payload(include_id_token=False)
    access_token = source.pop("access_token")
    source["credentials"] = {"access_token": access_token}

    fields = extract_session_fields(source)

    assert fields["access_token"] == access_token


def test_extract_session_fields_reads_credentials_access_token_camel_case() -> None:
    source = sample_session_payload(include_id_token=False)
    access_token = source.pop("access_token")
    source["credentials"] = {"accessToken": access_token}

    fields = extract_session_fields(source)

    assert fields["access_token"] == access_token


def test_build_codex_auth_json_uses_real_id_token() -> None:
    source = sample_session_payload(include_id_token=True)
    result = build_codex_auth_json(source, "demo-auth")

    assert result.filename == "demo-auth-cpa.json"
    assert result.auth_data["type"] == "codex"
    assert result.auth_data["email"] == "demo@example.com"
    assert result.auth_data["account_id"] == "acc_1234567890"
    assert result.auth_data["plan_type"] == "plus"
    assert result.auth_data["id_token"] == source["id_token"]
    assert result.auth_data["access_token"] == source["access_token"]
    assert result.warnings == []


def test_build_codex_auth_json_synthesizes_missing_id_token() -> None:
    source = sample_session_payload(include_id_token=False)
    result = build_codex_auth_json(source, "")

    assert result.filename == "codex-demo@example.com-plus-cpa.json"
    assert result.auth_data["id_token"].count(".") == 2
    assert result.auth_data["id_token_synthetic"] is True
    assert "缺少真实 id_token" in result.warnings[0]


def test_build_codex_auth_json_requires_access_token() -> None:
    source = sample_session_payload(include_id_token=False)
    source.pop("access_token")

    try:
        build_codex_auth_json(source, "")
    except ValueError as exc:
        assert str(exc) == "missing access_token/accessToken"
    else:
        raise AssertionError("expected ValueError")


def test_normalize_auth_filename_appends_json_suffix() -> None:
    auth_data = {"email": "demo@example.com", "account_id": "acc_1234567890"}
    assert normalize_auth_filename("custom-name", auth_data) == "custom-name-cpa.json"


def test_normalize_cockpit_filename_rejects_invalid_stem() -> None:
    auth_data = {"email": "demo@example.com", "plan_type": "plus"}

    try:
        normalize_cockpit_filename("!!!", auth_data)
    except ValueError as exc:
        assert str(exc) == "invalid cockpit filename"
    else:
        raise AssertionError("expected ValueError")


def test_build_cockpit_auth_json_uses_codex_credentials_shape() -> None:
    source = sample_session_payload(include_id_token=True)
    source["account_note"] = "daily check-in account"
    source["last_refresh"] = "2026-01-02T03:04:05Z"

    result = build_cockpit_auth_json(source, "cockpit-export")

    assert result.filename == "cockpit-export-cockpit.json"
    assert result.auth_data == {
        "type": "codex",
        "id_token": source["id_token"],
        "access_token": source["access_token"],
        "refresh_token": "refresh-demo",
        "account_id": "acc_1234567890",
        "last_refresh": "2026-01-02T03:04:05Z",
        "email": "demo@example.com",
        "expired": "2030-01-01T00:00:00Z",
        "account_note": "daily check-in account",
    }
    assert result.warnings == []


def test_build_cockpit_auth_json_skips_container_account_note_values() -> None:
    source = sample_session_payload(include_id_token=True)
    source["accountInfo"] = {"note": "nested note", "token": "do-not-export"}
    source["remark"] = "safe remark"

    result = build_cockpit_auth_json(source, "")

    assert result.auth_data["account_note"] == "safe remark"
    assert "do-not-export" not in result.auth_data["account_note"]


def test_build_cockpit_auth_json_synthesizes_missing_id_token() -> None:
    source = sample_session_payload(include_id_token=False)

    result = build_cockpit_auth_json(source, "")

    assert result.filename == "codex-demo@example.com-plus-cockpit.json"
    assert result.auth_data["id_token"].count(".") == 2
    assert any("缺少真实 id_token" in warning for warning in result.warnings)
