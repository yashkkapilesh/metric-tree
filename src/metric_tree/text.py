"""Deterministic text helpers: event-name normalisation, tokens and a tiny stemmer."""

from __future__ import annotations

import re

_CAMEL = re.compile(r"([a-z0-9])([A-Z])")
_NON = re.compile(r"[^a-z0-9]+")
_COMPOUNDS = {"sign_up": "signup", "log_in": "login", "sign_in": "signin", "check_out": "checkout",
              "e_commerce": "ecommerce", "set_up": "setup", "log_out": "logout"}
SYNONYMS = {"register": "signup", "registration": "signup", "signin": "login", "logon": "login",
            "finish": "complet", "begin": "start", "cancel": "cancel", "remov": "delet",
            "favourit": "favorit", "purchas": "purchas"}
STOP = frozenset(
    ["a", "an", "and", "are", "as", "at", "be", "by", "can", "for", "from", "has", "have", "in", "into", "is", "it", "its", "of", "on", "or", "our", "so", "that", "the", "their", "them", "they", "this", "to", "up", "us", "was", "we", "what", "when", "where", "which", "who", "will", "with", "you", "your", "app", "product", "new", "page", "user", "users", "people", "one", "more", "each", "every", "all", "any", "via", "without", "get", "let", "lets", "make", "makes", "also", "like", "just", "own"])


def normalize_event(name: str) -> str:
    """'Order Completed', 'orderCompleted', 'order.completed' -> 'order_completed'."""
    s = _CAMEL.sub(r"\1_\2", str(name))
    s = _NON.sub("_", s.lower()).strip("_")
    for a, b in _COMPOUNDS.items():
        s = re.sub(rf"(^|_){a}(_|$)", rf"\g<1>{b}\g<2>", s)
    return s


def stem(word: str) -> str:
    w = word.lower()
    if w.endswith("'s"):
        w = w[:-2]
    if len(w) > 4 and w.endswith("ies"):
        w = w[:-3] + "y"
    elif len(w) > 5 and w.endswith("ing"):
        w = w[:-3]
    elif (len(w) > 4 and w.endswith("ed")) or (len(w) > 4 and w.endswith(("ses", "xes", "ches", "shes"))):
        w = w[:-2]
    elif len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
        w = w[:-1]
    if len(w) > 4 and w[-1] == w[-2] and w[-1] not in "aeiousz":
        w = w[:-1]
    if len(w) > 4 and w.endswith("e"):
        w = w[:-1]
    return SYNONYMS.get(w, w)


def event_tokens(key: str) -> frozenset[str]:
    return frozenset(stem(t) for t in key.split("_") if t)


def words(text: str) -> list[str]:
    """Lowercase words of free text (letters, digits, hyphens inside words)."""
    return re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", text.lower())


def content_stems(text: str) -> set[str]:
    out = set()
    for w in words(text):
        for part in [w, *w.split("-")] if "-" in w else [w]:
            if part not in STOP and len(part) > 1:
                out.add(stem(part))
    return out
