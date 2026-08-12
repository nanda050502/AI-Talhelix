"""Repository scanner: walk the tree and produce a structured inventory.

Discovers files, parses Python imports with ``ast``, classifies stub files, and
builds a module-level import graph used for dependency and cycle analysis.
"""

from __future__ import annotations

import ast
from dataclasses import dataclass, field
from pathlib import Path

NOISE_DIRS = {
    ".git",
    ".next",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    ".venv",
    "venv",
    "node_modules",
    ".github",
    "egg-info",
    "reports",
    "dist",
    "build",
    "storage",
}

SCAN_SUFFIXES = {".py", ".ts", ".tsx", ".js", ".md", ".json", ".yml", ".yaml", ".toml"}

# A python file shorter than this (excluding the package __init__ marker) is a stub.
MIN_IMPL_LOC = 30


@dataclass
class ModuleRef:
    """One python module and the in-repo modules it imports."""

    name: str
    path: str
    imports: list[str] = field(default_factory=list)


@dataclass
class FileRecord:
    """Inventory record for a single scanned file."""

    rel_path: str
    suffix: str
    size_bytes: int
    line_count: int
    loc: int
    is_py: bool
    is_package_marker: bool
    is_stub: bool
    classes: list[str]
    functions: list[str]
    imports: list[str]
    from_imports: list[dict]
    module_name: str = ""


class RepositoryScanner:
    """Scan a repository root into an inventory dict."""

    def __init__(self, root: Path) -> None:
        self.root = root.resolve()

    def scan(self) -> dict:
        records = self._walk()
        py_records = [r for r in records if r.is_py]
        graph = self._build_graph(py_records)
        cycles = self._find_cycles(graph)
        return {
            "root": str(self.root),
            "scanned_at": __import__("datetime").datetime.now().isoformat(timespec="seconds"),
            "packages": sorted({r.module_name.split(".")[0] for r in py_records}),
            "files": [self._as_dict(r) for r in sorted(records, key=lambda r: r.rel_path)],
            "modules": [{"name": m.name, "path": m.path, "imports": m.imports} for m in graph],
            "import_graph": {m.name: m.imports for m in graph},
            "cycles": [list(c) for c in cycles],
            "totals": {
                "files": len(records),
                "python_files": len(py_records),
                "lines": sum(r.line_count for r in records),
                "loc": sum(r.loc for r in records),
                "stub_files": sum(1 for r in py_records if r.is_stub and not r.is_package_marker),
            },
        }

    def _walk(self) -> list[FileRecord]:
        records: list[FileRecord] = []
        for path in self.root.rglob("*"):
            if not path.is_file():
                continue
            rel = path.relative_to(self.root).as_posix()
            if self._is_noise(path):
                continue
            if path.suffix.lower() not in SCAN_SUFFIXES:
                continue
            records.append(self._record(path, rel))
        return records

    def _is_noise(self, path: Path) -> bool:
        """Skip build/vendor directories, except ``src/storage`` which is code.

        ``storage`` is a real package in this repo (``src/storage/``), so it is
        only treated as noise when it does *not* sit under ``src/``.
        """
        for part in path.parts:
            if part == "storage" and "src" in path.parts:
                continue
            if part in NOISE_DIRS:
                return True
        return False

    def _record(self, path: Path, rel: str) -> FileRecord:
        is_py = path.suffix.lower() == ".py"
        text = path.read_text(encoding="utf-8", errors="ignore")
        lines = text.splitlines()
        loc = self._count_loc(lines)
        module_name = self._module_name(rel, is_py)
        is_package_marker = is_py and path.name == "__init__.py" and loc < 12
        if is_py:
            tree, classes, functions, imports, from_imports = self._parse_python(text)
        else:
            tree = None
            classes, functions, imports, from_imports = [], [], [], []
        is_stub = self._is_stub(is_py, loc, text, tree)
        return FileRecord(
            rel_path=rel,
            suffix=path.suffix.lower(),
            size_bytes=path.stat().st_size,
            line_count=len(lines),
            loc=loc,
            is_py=is_py,
            is_package_marker=is_package_marker,
            is_stub=is_stub,
            classes=sorted(classes),
            functions=sorted(functions),
            imports=sorted(imports),
            from_imports=from_imports,
            module_name=module_name,
        )

    @staticmethod
    def _count_loc(lines: list[str]) -> int:
        return sum(1 for line in lines if line.strip() and not line.lstrip().startswith("#"))

    @staticmethod
    def _module_name(rel: str, is_py: bool) -> str:
        if not is_py:
            return ""
        stem = rel[:-3].replace("/", ".")
        if stem.endswith(".__init__"):
            stem = stem[: -len(".__init__")]
        return stem

    @staticmethod
    def _parse_python(
        text: str,
    ) -> tuple[ast.Module | None, list[str], list[str], list[str], list[dict]]:
        try:
            tree = ast.parse(text)
        except SyntaxError:
            return None, [], [], [], []
        classes: list[str] = []
        functions: list[str] = []
        imports: list[str] = []
        from_imports: list[dict] = []
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                classes.append(node.name)
            elif isinstance(node, ast.FunctionDef) or isinstance(node, ast.AsyncFunctionDef):
                functions.append(node.name)
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append(alias.name)
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ""
                names = [alias.name for alias in node.names if alias.name != "*"]
                if module:
                    from_imports.append({"module": module, "names": names})
        return tree, classes, functions, imports, from_imports

    @staticmethod
    def _is_stub(is_py: bool, loc: int, text: str, tree: ast.Module | None) -> bool:
        if not is_py:
            return loc < 5
        if loc < MIN_IMPL_LOC:
            return True
        if tree is not None:
            bodies: list[ast.AST] = []
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    body = node.body
                    if body:
                        bodies.append(body[0])
            if bodies and all(
                isinstance(stmt, ast.Pass)
                or (
                    isinstance(stmt, ast.Expr)
                    and isinstance(stmt.value, ast.Constant)
                    and stmt.value.value is Ellipsis
                )
                for stmt in bodies
            ):
                return True
        return False

    def _build_graph(self, py_records: list[FileRecord]) -> list[ModuleRef]:
        known = {r.module_name for r in py_records if r.module_name}
        graph: list[ModuleRef] = []
        for record in py_records:
            if not record.module_name:
                continue
            edges: list[str] = []
            for module_name in record.imports:
                resolved = self._resolve_module(module_name, known)
                if resolved and resolved != record.module_name:
                    edges.append(resolved)
            for import_from in record.from_imports:
                base = import_from["module"]
                for name in import_from["names"]:
                    candidate = f"{base}.{name}" if base else name
                    resolved = self._resolve_module(candidate, known)
                    if resolved and resolved != record.module_name:
                        edges.append(resolved)
            graph.append(
                ModuleRef(
                    name=record.module_name,
                    path=record.rel_path,
                    imports=sorted(set(edges)),
                )
            )
        return graph

    @staticmethod
    def _resolve_module(name: str, known: set[str]) -> str | None:
        """Resolve an imported name to the nearest in-repo module it refers to."""
        if name in known:
            return name
        parts = name.split(".")
        for index in range(len(parts) - 1, 0, -1):
            candidate = ".".join(parts[:index])
            if candidate in known:
                return candidate
        return None

    @staticmethod
    def _find_cycles(graph: list[ModuleRef]) -> list[tuple[str, ...]]:
        edges: dict[str, list[str]] = {m.name: list(m.imports) for m in graph}
        visited: set[str] = set()
        stack: list[str] = []
        on_stack: set[str] = set()
        cycles: list[tuple[str, ...]] = []
        found: set[tuple[str, ...]] = set()

        def dfs(node: str) -> None:
            if node in visited:
                return
            visited.add(node)
            stack.append(node)
            on_stack.add(node)
            for nxt in edges.get(node, []):
                if nxt not in edges:
                    continue
                if nxt in on_stack:
                    start = stack.index(nxt)
                    cycle = tuple(stack[start:] + [nxt])
                    key = tuple(sorted(cycle))
                    if key not in found:
                        found.add(key)
                        cycles.append(cycle)
                else:
                    dfs(nxt)
            stack.pop()
            on_stack.discard(node)

        for node in edges:
            dfs(node)
        return cycles

    @staticmethod
    def _as_dict(record: FileRecord) -> dict:
        return {
            "rel_path": record.rel_path,
            "suffix": record.suffix,
            "size_bytes": record.size_bytes,
            "line_count": record.line_count,
            "loc": record.loc,
            "is_py": record.is_py,
            "is_package_marker": record.is_package_marker,
            "is_stub": record.is_stub,
            "classes": record.classes,
            "functions": record.functions,
            "module_name": record.module_name,
        }
