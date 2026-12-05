import pytest

from metric_tree.engine import match_leaf
from metric_tree.models import Leaf, SchemaEvent
from metric_tree.text import normalize_event, stem

from helpers import NAMES, example, quick


@pytest.mark.parametrize("raw,key", [
    ("Order Completed", "order_completed"), ("orderCompleted", "order_completed"),
    ("order.completed", "order_completed"), ("Sign Up", "signup"), ("user:Signed-Up", "user_signed_up"),
    ("  Product   Added  ", "product_added"),
])
def test_normalize_event(raw, key):
    assert normalize_event(raw) == key


def test_stemmer_folds_tense_and_plural():
    assert stem("completed") == stem("complete")
    assert stem("cancelled") == stem("cancel") == stem("canceled")
    assert stem("searches") == stem("search")
    assert stem("shipped") == stem("ship")


def _ev(name, count=None):
    return SchemaEvent(name, normalize_event(name), count)


def test_match_exact_alias_same_words_and_similar():
    leaf = Leaf("order_completed", ["purchase"])
    assert match_leaf(leaf, [_ev("Purchase")])[1] == "exact"
    assert match_leaf(leaf, [_ev("Completed Order")])[1] == "same words"
    _ev2, kind, score = match_leaf(Leaf("checkout_payment_started", []), [_ev("checkout_started")])
    assert kind == "similar" and 0 < score < 0.9
    assert match_leaf(leaf, [_ev("Page Viewed")])[0] is None


def test_versioned_events_do_not_fuzzy_match():
    assert match_leaf(Leaf("api_v2_call", []), [_ev("api_v1_call")])[0] is None


@pytest.mark.parametrize("name,model", [
    ("saas", "saas"), ("marketplace", "marketplace"),
    ("consumer-subscription", "consumer_subscription"), ("ecommerce", "ecommerce"),
    ("devtool", "devtool"),
])
def test_examples_choose_the_right_model(name, model):
    assert example(name).model_id == model


def test_saas_example_numbers():
    r = example("saas")
    assert r.title == "Weekly active teams is 58% measurable"
    assert (r.count("logged"), r.count("missing"), r.count("silent")) == (11, 7, 1)
    assert len(r.orphans) == 8
    assert [d.name for d in r.tree.drivers if d.status == "unmeasurable"] == [
        "Integrations connected", "Seat and plan expansion"]


def test_silent_event_is_not_measured():
    r = quick("# X\nA saas tool with seats", "event,count\nPlan Upgraded,0\n")
    leaf = next(x for x in r.tree.leaves if x.name == "plan_upgraded")
    assert leaf.status == "silent" and leaf.count == 0


def test_no_schema_lists_events_to_log():
    r = quick("# Shop\nAn ecommerce store with a cart and checkout.")
    assert r.model_id == "ecommerce" and r.measurability is None
    assert r.title == "Weekly orders delivered breaks down into 15 events to log"
    assert all(x.status == "unchecked" for x in r.tree.leaves)


def test_stated_model_and_north_star_win():
    r = quick("# X\nBusiness model: marketplace\nNorth star: Nights booked\nAn API for developers")
    assert r.model_id == "marketplace" and r.chosen_by == "stated in the description"
    assert r.tree.name == "Nights booked"


def test_model_flag_overrides_and_unknown_model_errors():
    assert quick("# X\nan api sdk", model="ecommerce").model_id == "ecommerce"
    with pytest.raises(ValueError):
        quick("# X", model="nope")


def test_no_keywords_falls_back_with_warning():
    r = quick("# X\nNothing useful here.")
    assert r.chosen_by.startswith("default") and r.warnings


def test_schema_events_add_to_model_score():
    r = quick("# X\nA thing.", "event\nProduct Added\nOrder Completed\nCheckout Started\n")
    assert r.model_id == "ecommerce"


def test_features_link_to_drivers_or_get_flagged():
    r = example("saas")
    f = {x.text.split()[0]: x for x in r.features}
    assert f["Slack"].driver == "Integrations connected"
    assert f["Dark"].driver == ""
    assert any(h.startswith("Give 1 feature a metric") for h, _ in r.advice)


def test_orphans_sorted_by_volume_with_suggestions():
    r = example("marketplace")
    assert [o.name for o in r.orphans] == ["Map Panned", "Date Picker Opened", "Referral Link Copied"]
    assert r.orphans[0].suggestion == "Search and discovery"


def test_every_example_is_deterministic():
    for n in NAMES:
        a, b = example(n), example(n)
        assert (a.title, a.context, a.advice) == (b.title, b.context, b.advice)


def test_fully_logged_tree_advice():
    names = "\n".join(x.name for x in quick("# X\nan api sdk developer").tree.leaves)
    r = quick("# X\nan api sdk developer", "event,count\n" + "\n".join(f"{n},5" for n in names.split()))
    assert r.measurability == 1 and r.advice[0][0] == "Keep the tree honest"
