"""Plain data classes shared by the engine and the renderers."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class SchemaEvent:
    """One event from the tracking plan or analytics export."""

    name: str
    key: str  # normalised name, e.g. order_completed
    count: float | None = None
    description: str = ""


@dataclass
class Description:
    """What we read from the product description Markdown."""

    name: str
    text: str
    source: str
    north_star: str = ""
    model: str = ""
    features: list[str] = field(default_factory=list)


@dataclass
class Leaf:
    name: str  # canonical event name from the template
    aliases: list[str]
    status: str = "unchecked"  # logged | silent | missing | unchecked
    match: str = ""  # schema event name that matched
    kind: str = ""  # exact | same words | similar
    score: float = 0.0
    count: float | None = None


@dataclass
class Driver:
    id: str
    name: str
    keywords: list[str]
    leaves: list[Leaf]
    features: list[str] = field(default_factory=list)

    @property
    def logged(self) -> int:
        return sum(1 for x in self.leaves if x.status == "logged")

    @property
    def status(self) -> str:
        return status_of(self.logged, len(self.leaves), self.leaves)


@dataclass
class Metric:
    id: str
    name: str
    definition: str
    drivers: list[Driver]

    @property
    def leaves(self) -> list[Leaf]:
        return [x for d in self.drivers for x in d.leaves]

    @property
    def logged(self) -> int:
        return sum(d.logged for d in self.drivers)

    @property
    def status(self) -> str:
        return status_of(self.logged, len(self.leaves), self.leaves)


def status_of(logged: int, total: int, leaves: list[Leaf]) -> str:
    if leaves and all(x.status == "unchecked" for x in leaves):
        return "unchecked"
    if total and logged == total:
        return "measured"
    return "partly measured" if logged else "unmeasurable"


@dataclass
class Tree:
    id: str
    name: str
    definition: str
    formula: str
    metrics: list[Metric]

    @property
    def leaves(self) -> list[Leaf]:
        return [x for m in self.metrics for x in m.leaves]

    @property
    def drivers(self) -> list[Driver]:
        return [d for m in self.metrics for d in m.drivers]


@dataclass
class ModelScore:
    id: str
    name: str
    score: float
    hits: list[tuple[str, int]]


@dataclass
class Orphan:
    name: str
    count: float | None
    suggestion: str = ""  # driver name it probably belongs to


@dataclass
class Feature:
    text: str
    driver: str = ""
    metric: str = ""


@dataclass
class Report:
    product: str
    sources: list[str]
    model_id: str
    model_name: str
    chosen_by: str
    scores: list[ModelScore]
    tree: Tree
    has_schema: bool
    schema_count: int
    orphans: list[Orphan]
    features: list[Feature]
    title: str = ""
    hero: str = ""
    context: str = ""
    advice: list[tuple[str, str]] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    llm_note: str = ""
    llm_commentary: str = ""

    def count(self, status: str) -> int:
        return sum(1 for x in self.tree.leaves if x.status == status)

    @property
    def measurability(self) -> float | None:
        leaves = self.tree.leaves
        if not self.has_schema or not leaves:
            return None
        return self.count("logged") / len(leaves)
