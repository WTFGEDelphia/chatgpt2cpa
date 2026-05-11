from pathlib import Path


def test_frontend_script_uses_delayed_blob_cleanup_and_download_state_guard() -> None:
    script = Path("src/chatgpt2cpa/static/app.js").read_text(encoding="utf-8")

    assert "window.setTimeout" in script
    assert "URL.revokeObjectURL(url)" in script
    assert "el.downloadBtn.disabled" in script
    assert "el.copyOutputBtn.disabled" in script


def test_frontend_script_has_copy_text_fallback() -> None:
    script = Path("src/chatgpt2cpa/static/app.js").read_text(encoding="utf-8")

    assert "async function copyText(text)" in script
    assert "navigator.clipboard.writeText(text)" in script
    assert 'document.createElement("textarea")' in script
    assert 'document.execCommand("copy")' in script


def test_frontend_script_supports_files_cockpit_and_output_copy() -> None:
    script = Path("src/chatgpt2cpa/static/app.js").read_text(encoding="utf-8")

    assert "fileInput" in script
    assert "async function readFiles(files)" in script
    assert "renderCockpitResult" in script
    assert "copyOutputBtn" in script
    assert "outputPreview" in script
    assert 'exportFormat === "cockpit"' in script
    assert "generated.outputText" in script


def test_cockpit_summary_only_uses_cockpit_output_fields() -> None:
    script = Path("src/chatgpt2cpa/static/app.js").read_text(encoding="utf-8")
    start = script.index("function renderCockpitResult")
    end = script.index("function formatLabel", start)
    cockpit_renderer = script[start:end]

    assert "first.plan_type" not in cockpit_renderer
    assert "first.session_token" not in cockpit_renderer
    assert "first.id_token_synthetic" not in cockpit_renderer
