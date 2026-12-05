import shutil
import subprocess

import pytest

from metric_tree.llm import LLMError, _check_url, apply_llm, build_payload
from metric_tree.viewer import build_viewer

from helpers import ROOT, example


def test_llm_payload_and_fake_transport(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    r = example()
    payload = build_payload(r)
    assert "plate" not in payload and payload["product"] == "Tallyboard"
    seen = {}

    def fake(url, headers, body):
        seen["url"] = url
        return {"content": [{"type": "text", "text": "Log integration_connected first."}]}

    apply_llm(r, "anthropic", transport=fake, notify=lambda m: None)
    assert seen["url"].startswith("https://api.anthropic.com/")
    assert r.llm_commentary == "Log integration_connected first."


def test_llm_refuses_plain_http():
    with pytest.raises(LLMError):
        _check_url("http://example.com/v1")
    _check_url("http://localhost:11434/api/chat")


def test_viewer_is_self_contained_and_current():
    html = build_viewer()
    assert "default-src 'none'" in html and "<script src" not in html
    assert html.count("</script>") == 2
    assert "innerHTML" not in html
    assert (ROOT / "web" / "index.html").read_text(encoding="utf-8") == html


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_viewer_script_parses():
    app = ROOT / "src" / "metric_tree" / "viewer" / "app.js"
    subprocess.run(["node", "--check", str(app)], check=True, timeout=60)


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_viewer_rejects_invalid_structure_and_keeps_last_valid_view():
    script = ROOT / "tests" / "viewer-import.cjs"
    subprocess.run(["node", str(script)], check=True, timeout=60)
