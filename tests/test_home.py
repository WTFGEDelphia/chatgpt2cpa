from fastapi.testclient import TestClient

from chatgpt2cpa.app import app


def test_home_page_renders_dual_export_actions() -> None:
    client = TestClient(app)
    response = client.get("/")
    text = response.text

    assert response.status_code == 200
    assert "ChatGPT Session Converter" in text
    assert "OpenAI / Codex JSON 导出" in text
    assert "支持 session -> CPA、session -> sub2api 与 session -> Cockpit" in text
    assert "生成后可下载 CPA、sub2api 或 Cockpit JSON 文件。" in text
    assert "codex-&lt;email&gt;-&lt;plan_type&gt;-cpa.json" in text
    assert "codex-&lt;email&gt;-&lt;plan_type&gt;-sub2api.json" in text
    assert "自动补上 -cpa、-sub2api 或 -cockpit" in text
    assert 'id="convertForm"' in text
    assert "https://chatgpt.com/api/auth/session" in text
    assert 'id="rawJson"' in text
    assert 'id="fileInput"' in text
    assert 'id="pickFilesBtn"' in text
    assert 'id="loadExampleBtn"' in text
    assert 'id="fileName"' in text
    assert 'id="generateCpaBtn"' in text
    assert 'class="format-tab generate-btn generate-btn-cpa"' in text
    assert 'id="generateSub2apiBtn"' in text
    assert 'class="format-tab generate-btn generate-btn-sub2api"' in text
    assert 'data-export-format="cockpit"' in text
    assert 'id="errorBox"' in text
    assert 'id="statusPill"' in text
    assert 'id="resultPanelActions"' in text
    assert 'id="summary"' in text
    assert 'id="warnings"' in text
    assert 'id="downloadBtn"' in text
    assert 'disabled' in text
    assert 'id="copyOutputBtn"' in text
    assert 'id="outputPreview"' in text
    assert 'id="accountTableBody"' in text
    assert 'id="statCount"' in text
    assert 'id="statFormat"' in text
    assert 'id="statSkipped"' in text
    assert "复制输出" in text
    assert "账号数" in text
    assert "跳过项" in text
    assert "这段 JSON 包含 accessToken 和 sessionToken" in text
    assert "导入 JSON 文件" in text
    assert "加载示例" in text
    assert "选择 JSON 文件" not in text
    assert "填入示例结构" not in text
    assert "操作" not in text
    assert "下载与复制" not in text
    assert 'href="/static/styles.css"' in text
    assert 'src="/static/app.js"' in text


def test_home_page_declares_favicon() -> None:
    client = TestClient(app)
    response = client.get("/")

    assert response.status_code == 200
    assert '<link rel="icon" href="/favicon.ico">' in response.text
