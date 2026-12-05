import json

import pytest

from metric_tree.load import InputError, load_description, parse_description, parse_events
from metric_tree.templates import library, load_file, validate


def test_description_parsing():
    d = parse_description("# **Acme**\n\nNorth star: Weekly active teams\nModel: SaaS\n\n"
                          "## Roadmap\n- Ship [SSO](http://x)\n2. `Audit` logs\n\n## Other\n- not a feature\n")
    assert d.name == "Acme" and d.north_star == "Weekly active teams" and d.model == "SaaS"
    assert d.features == ["Ship SSO", "Audit logs"]


def test_csv_with_counts_and_aliases():
    evs = parse_events("Event Name;Volume (30 days)\nSign Up;1,200\nSign Up;300\nX;2k\n", "e.csv")
    assert [(e.key, e.count) for e in evs] == [("signup", 1500), ("x", 2000)]


def test_csv_without_header():
    evs = parse_events("order_completed,10\nproduct_added,3\n", "e.csv")
    assert [e.key for e in evs] == ["order_completed", "product_added"]


@pytest.mark.parametrize("text", [
    '["Order Completed", "Product Added"]',
    '{"events": [{"name": "Order Completed"}, {"event": "Product Added", "count": 3}]}',
    '{"rules": {"events": [{"name": "Order Completed"}, {"name": "Product Added"}]}}',
    '{"events": {"order.completed": {"volume_30d": 1}, "product.added": {}}}',
])
def test_json_shapes(text):
    assert [e.key for e in parse_events(text, "e.json")] == ["order_completed", "product_added"]


def test_bad_json_is_an_input_error():
    with pytest.raises(InputError):
        parse_events("{nope", "e.json")


def test_missing_and_oversized_files(tmp_path):
    with pytest.raises(InputError):
        load_description(tmp_path / "missing.md")
    big = tmp_path / "big.md"
    big.write_bytes(b"x" * (1024 * 1024 + 10))
    with pytest.raises(InputError):
        load_description(big)


def test_bundled_templates_are_valid():
    lib = library()
    assert [t["id"] for t in lib] == ["saas", "marketplace", "consumer_subscription", "ecommerce",
                                      "devtool"]
    for t in lib:
        assert validate(t)


def test_template_validation_errors(tmp_path):
    with pytest.raises(InputError):
        validate({"id": "x", "name": "x", "north_star": {"name": "n"}, "metrics": []})
    p = tmp_path / "t.json"
    p.write_text(json.dumps({"id": "x", "name": "X", "north_star": {"name": "N"},
                             "metrics": [{"name": "M", "drivers": [{"name": "D",
                                                                    "events": [{"name": "e"}]}]}]}))
    assert load_file(p)["id"] == "x"
    lib = library(tmp_path)
    assert lib[-1]["id"] == "x"
