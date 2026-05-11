from pathlib import Path


def test_readme_uses_current_ui_button_labels() -> None:
    readme = Path("README.md").read_text(encoding="utf-8")

    assert "导入 JSON 文件" in readme
    assert "加载示例" in readme
    assert "选择 JSON 文件" not in readme
    assert "填入示例结构" not in readme
