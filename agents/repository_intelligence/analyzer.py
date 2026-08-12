"""Gap analyzer: map the scanned inventory against the v2.0 target architecture.

For every target module the analyzer either uses an explicit ``match_files``
mapping or locates the best current file whose *path* contains a target keyword.
A module is MISSING when no current module corresponds to it, STUB when the
matched file is a stub, PARTIAL when the matched file is thin, and IMPLEMENTED
otherwise. ``key_features`` that are not literally present in the matched file
are reported as advisory notes rather than downgrades.
"""

from __future__ import annotations

from dataclasses import dataclass

STATUS_MISSING = "MISSING"
STATUS_STUB = "STUB"
STATUS_PARTIAL = "PARTIAL"
STATUS_IMPLEMENTED = "IMPLEMENTED"

# Only implementation packages count as candidates; test files, root scripts and
# the manifest's own declarative data are never matches.
CANDIDATE_PACKAGES = ("src", "agents")
EXCLUDED_FILES = {"agents/repository_intelligence/manifest.py"}

MIN_IMPLEMENTED_LOC = 40


@dataclass
class ModuleGap:
    """Gap record for one target module."""

    id: str
    name: str
    target_path: str
    layer_id: str
    layer_name: str
    status: str
    matched_file: str
    matched_loc: int
    matched_stub: bool
    missing_features: list[str]
    notes: list[str]


class GapAnalyzer:
    """Compare the scan output against the target manifest."""

    def __init__(self, scan: dict, layers: list[dict]) -> None:
        self.scan = scan
        self.layers = layers
        self._files = [
            r
            for r in scan.get("files", [])
            if r["is_py"]
            and (r["rel_path"].startswith("src/") or r["rel_path"].startswith("agents/"))
            and r["rel_path"] not in EXCLUDED_FILES
        ]
        self._text_cache: dict[str, str] = {}

    def analyze(self) -> dict:
        rows: list[dict] = []
        summary = {STATUS_MISSING: 0, STATUS_STUB: 0, STATUS_PARTIAL: 0, STATUS_IMPLEMENTED: 0}
        for layer in self.layers:
            for module in layer["modules"]:
                gap = self._evaluate(module, layer)
                rows.append(gap.__dict__)
                summary[gap.status] += 1
        total = sum(summary.values()) or 1
        return {
            "target_modules": total,
            "coverage": {
                "implemented": summary[STATUS_IMPLEMENTED],
                "partial": summary[STATUS_PARTIAL],
                "stub": summary[STATUS_STUB],
                "missing": summary[STATUS_MISSING],
                "implemented_pct": round(100.0 * summary[STATUS_IMPLEMENTED] / total, 1),
                "completeness_pct": round(
                    100.0 * (summary[STATUS_IMPLEMENTED] + summary[STATUS_PARTIAL]) / total, 1
                ),
            },
            "rows": rows,
        }

    def _evaluate(self, module: dict, layer: dict) -> ModuleGap:
        match = self._best_match(module)
        features = module.get("key_features", [])
        missing_features: list[str] = []
        notes: list[str] = []

        if match is None:
            return ModuleGap(
                id=module["id"],
                name=module["name"],
                target_path=module["target_path"],
                layer_id=layer["id"],
                layer_name=layer["name"],
                status=STATUS_MISSING,
                matched_file="",
                matched_loc=0,
                matched_stub=False,
                missing_features=features,
                notes=["No current module corresponds to this target responsibility."],
            )

        path, record = match
        text = self._text(path)
        for feature in features:
            if feature.lower() not in text.lower():
                missing_features.append(feature)

        if record["is_stub"] and not record["is_package_marker"]:
            status = STATUS_STUB
            notes.append("Matched file is a stub.")
        elif record["loc"] < MIN_IMPLEMENTED_LOC:
            status = STATUS_PARTIAL
            notes.append("Matched file is thin for the target responsibility.")
        else:
            status = STATUS_IMPLEMENTED
            notes.append("A substantive current module maps to this responsibility.")

        if missing_features:
            notes.append(
                "Key features not literal in the matched file: " + ", ".join(missing_features) + "."
            )

        return ModuleGap(
            id=module["id"],
            name=module["name"],
            target_path=module["target_path"],
            layer_id=layer["id"],
            layer_name=layer["name"],
            status=status,
            matched_file=path,
            matched_loc=record["loc"],
            matched_stub=record["is_stub"],
            missing_features=missing_features,
            notes=notes,
        )

    def _best_match(self, module: dict) -> tuple[str, dict] | None:
        explicit = module.get("match_files") or []
        if explicit:
            by_path = {r["rel_path"]: r for r in self._files}
            hits = [(path, by_path[path]) for path in explicit if path in by_path]
            if hits:
                return max(hits, key=lambda item: item[1]["loc"])

        keywords = module.get("keywords", [])
        best: tuple[int, str, dict] | None = None
        for record in self._files:
            rel = record["rel_path"].lower()
            score = 0
            for kw in keywords:
                if kw.lower() in rel:
                    score += 3
            if score <= 0:
                continue
            if best is None or score > best[0]:
                best = (score, record["rel_path"], record)
        if best is None:
            return None
        return best[1], best[2]

    def _text(self, rel_path: str) -> str:
        if rel_path not in self._text_cache:
            import pathlib

            root = pathlib.Path(self.scan["root"])
            self._text_cache[rel_path] = (root / rel_path).read_text(
                encoding="utf-8", errors="ignore"
            )
        return self._text_cache[rel_path]
