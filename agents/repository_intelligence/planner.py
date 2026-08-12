"""Task planner: turn the gap analysis into an ordered execution plan.

Tasks are ordered by layer (Repository Intelligence -> LAYER 1 -> LAYER 2 ->
LAYER 3 -> LAYER 4 -> Orchestration -> Supporting Services) so each milestone
builds on the previous one. Each task carries a priority, a complexity
estimate, dependencies, and acceptance criteria derived from the target module.
"""

from __future__ import annotations

from dataclasses import dataclass

LAYER_ORDER = [
    "repository_intelligence",
    "layer1_request_understanding",
    "layer2_knowledge_research",
    "layer3_authoring",
    "layer4_quality_assurance",
    "orchestration",
    "supporting_services",
]

PRIORITY_BY_STATUS = {"MISSING": "high", "STUB": "medium", "PARTIAL": "low"}

COMPLEXITY_KEYWORDS = {
    "high": [
        "adapter",
        "vector",
        "embedding",
        "langgraph",
        "orchestrator",
        "observability",
        "storage",
        "compiler",
        "sandbox",
        "knowledge",
    ],
    "medium": ["resolver", "retrieval", "validator", "scorer", "planner", "analyzer"],
}


@dataclass
class Task:
    """One engineering task derived from a gap."""

    id: str
    title: str
    layer: str
    status: str
    priority: str
    complexity: str
    target_path: str
    matched_file: str
    dependencies: list[str]
    acceptance_criteria: list[str]


class TaskPlanner:
    """Produce the execution plan from a gap report."""

    def __init__(self, gap_report: dict) -> None:
        self.gap_report = gap_report

    def plan(self) -> dict:
        rows = self.gap_report.get("rows", [])
        ordered = sorted(
            rows,
            key=lambda r: LAYER_ORDER.index(r["layer_id"])
            if r["layer_id"] in LAYER_ORDER
            else len(LAYER_ORDER),
        )
        tasks: list[Task] = []
        counter = 0
        layer_seen: set[str] = set()
        for row in ordered:
            if row["status"] == "IMPLEMENTED":
                continue
            counter += 1
            layer_seen.add(row["layer_id"])
            layer_idx = LAYER_ORDER.index(row["layer_id"])
            deps = [d for d in LAYER_ORDER if LAYER_ORDER.index(d) < layer_idx]
            tasks.append(
                Task(
                    id=f"T{counter:03d}",
                    title=row["name"],
                    layer=row["layer_name"],
                    status=row["status"],
                    priority=PRIORITY_BY_STATUS.get(row["status"], "medium"),
                    complexity=self._complexity(row["id"], row["name"]),
                    target_path=row["target_path"],
                    matched_file=row["matched_file"],
                    dependencies=deps,
                    acceptance_criteria=self._acceptance(row),
                )
            )
        return {
            "open_tasks": len(tasks),
            "tasks": [t.__dict__ for t in tasks],
            "milestones": self._milestones(tasks),
        }

    @staticmethod
    def _complexity(module_id: str, name: str) -> str:
        haystack = f"{module_id} {name}".lower()
        for keyword, level in COMPLEXITY_KEYWORDS.items():
            if any(k in haystack for k in level):
                return keyword
        return "low"

    @staticmethod
    def _acceptance(row: dict) -> list[str]:
        target = row["target_path"]
        features = (
            ", ".join(row["missing_features"]) if row["missing_features"] else "full contract"
        )
        return [
            f"Module exists at {target} with a public interface and unit tests.",
            f"All key features implemented: {features}.",
            f"Pipeline dry-run passes with status IMPLEMENTED for '{row['name']}'.",
        ]

    def _milestones(self, tasks: list[Task]) -> list[dict]:
        by_layer: dict[str, list[Task]] = {}
        for task in tasks:
            by_layer.setdefault(task.layer, []).append(task)
        milestones: list[dict] = []
        for index, layer_id in enumerate(LAYER_ORDER, start=1):
            layer_tasks = by_layer.get(self._layer_name(layer_id), [])
            if not layer_tasks:
                continue
            milestones.append(
                {
                    "milestone": f"M{index}",
                    "layer": self._layer_name(layer_id),
                    "tasks": [t.id for t in layer_tasks],
                    "task_count": len(layer_tasks),
                }
            )
        return milestones

    @staticmethod
    def _layer_name(layer_id: str) -> str:
        from agents.repository_intelligence.manifest import TARGET_LAYERS

        for layer in TARGET_LAYERS:
            if layer["id"] == layer_id:
                return layer["name"]
        return layer_id
