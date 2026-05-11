import pytest

from chatgpt2cpa.session_collection import collect_session_records
from tests.helpers import sample_session_payload


def test_collect_session_records_keeps_top_level_session() -> None:
    payload = sample_session_payload(include_id_token=False)

    records = collect_session_records(payload)

    assert len(records) == 1
    assert records[0].value is payload
    assert records[0].source_name == "pasted-json"
    assert records[0].path == "$"


def test_session_record_repr_hides_sensitive_payload_values() -> None:
    payload = sample_session_payload(include_id_token=False)

    record_repr = repr(collect_session_records(payload)[0])

    assert payload["access_token"] not in record_repr
    assert payload["refresh_token"] not in record_repr
    assert payload["session_token"] not in record_repr
    assert "source_name='pasted-json'" in record_repr
    assert "path='$'" in record_repr


def test_collect_session_records_finds_nested_sessions() -> None:
    first = sample_session_payload(include_id_token=False)
    second = sample_session_payload(include_id_token=True)
    second["user"]["email"] = "second@example.com"
    data = {"wrapper": {"sessions": [first, {"child": second}]}}

    records = collect_session_records(data, source_name="batch.json")

    assert [record.value for record in records] == [first, second]
    assert [record.path for record in records] == ["$.wrapper.sessions[0]", "$.wrapper.sessions[1].child"]
    assert [record.source_name for record in records] == ["batch.json", "batch.json"]


def test_collect_session_records_ignores_objects_without_access_token() -> None:
    records = collect_session_records({"user": {"email": "demo@example.com"}})

    assert records == []


def test_collect_session_records_finds_session_nested_under_access_token_key() -> None:
    session = sample_session_payload(include_id_token=False)
    data = {"access_token": {"nested": session}}

    records = collect_session_records(data)

    assert len(records) == 1
    assert records[0].value is session
    assert records[0].path == "$.access_token.nested"


@pytest.mark.parametrize("token_value", [True, 123, 1.5, [], {}, {"nested": "not-token"}])
def test_collect_session_records_ignores_non_string_access_token_values(token_value: object) -> None:
    assert collect_session_records(
        {"access_token": token_value, "user": {"email": "demo@example.com"}}
    ) == []



def test_collect_session_records_does_not_duplicate_reused_objects() -> None:
    session = sample_session_payload(include_id_token=False)
    data = [session, session]

    records = collect_session_records(data)

    assert len(records) == 1
    assert records[0].path == "$[0]"
