import json

from metric_tree.cli import main

from helpers import EXAMPLES, NAMES, ROOT


def test_demo_runs(capsys):
    assert main(["--demo", "--no-color"]) == 0
    assert "Weekly active teams is 58% measurable" in capsys.readouterr().out


def test_every_demo(capsys):
    for n in NAMES:
        assert main(["--demo", n, "-q"]) == 0


def test_out_dir_writes_all_formats(tmp_path):
    assert main(["--demo", "-q", "--out-dir", str(tmp_path)]) == 0
    names = {p.name for p in tmp_path.iterdir()}
    assert {"metric-tree.html", "metric-tree.svg", "metric-tree.json", "metric-tree.md",
            "metric-tree.mmd", "metric-tree.txt", "metric-tree.badge.md"} <= names


def test_gate(capsys):
    assert main(["--demo", "-q", "--fail-under", "50"]) == 0
    assert main(["--demo", "-q", "--fail-under", "90"]) == 1
    assert "gate failed" in capsys.readouterr().err
    assert main([str(EXAMPLES / "saas" / "product.md"), "-q", "--fail-under", "50"]) == 2


def test_usage_errors(capsys, tmp_path):
    assert main([]) == 2
    assert main([str(tmp_path / "nope.md")]) == 2
    assert main(["--demo", "--model", "nope", "-q"]) == 2


def test_json_to_file_and_custom_tree(tmp_path):
    tree = tmp_path / "t.json"
    tree.write_text(json.dumps({"id": "mine", "name": "Mine", "north_star": {"name": "Stars"},
                                "metrics": [{"name": "M", "drivers": [{"name": "D", "events": [
                                    {"name": "thing_done"}]}]}]}))
    out = tmp_path / "o.json"
    assert main([str(EXAMPLES / "saas" / "product.md"), "--tree", str(tree), "-f", "json",
                 "-o", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["model"]["chosen_by"] == "custom tree file" and d["tree"]["name"] == "Weekly active teams"  # the description names it


def test_list_models(capsys):
    assert main(["--list-models"]) == 0
    assert "marketplace" in capsys.readouterr().out


def test_llm_needs_a_key(monkeypatch, capsys):
    for k in ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "OLLAMA_HOST"):
        monkeypatch.delenv(k, raising=False)
    assert main(["--demo", "-q", "--llm"]) == 2


def test_demo_matches_examples():
    for n in NAMES:
        for p in (EXAMPLES / n).iterdir():
            if p.is_file():
                assert (ROOT / "src" / "metric_tree" / "demo" / n / p.name).read_bytes() == p.read_bytes()
