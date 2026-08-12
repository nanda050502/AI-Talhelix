# Repository Intelligence Agent

Scans the repository before development, reports what exists versus what is
missing against the **TalHelix AI Assessment Author v2.0** target
architecture, and emits an ordered execution plan.

## Run

```bash
python -m agents.repository_intelligence --repo . --out reports
```

Outputs to `reports/`:

- `current_system.json` / `current_system.md` — scanned inventory, import graph,
  LOC, import cycles.
- `gap_analysis.json` / `gap_analysis.md` — per-module IMPLEMENTED / PARTIAL /
  STUB / MISSING table versus the target manifest.
- `execution_plan.json` / `execution_plan.md` — layer-ordered milestones and a
  task backlog with acceptance criteria.

## How it works

1. **Scanner** (`scanner.py`) — AST-parses every Python file, classifies stubs,
   builds the module import graph, and detects import cycles.
2. **Analyzer** (`analyzer.py`) — matches the target manifest against the scan
   using path-scoped keyword + `match_files` heuristics.
3. **Planner** (`planner.py`) — orders gaps by target layer, estimates
   complexity, derives dependencies, and emits tasks + milestones.
4. **Manifest** (`manifest.py`) — the target v2.0 layer/module contract.
5. **CLI** (`cli.py`) — wires the pipeline and renders markdown + JSON.

The target architecture is documented in `context/TARGET_ARCHITECTURE.md`;
curated findings live in `context/CURRENT_SYSTEM.md` and `context/GAP_ANALYSIS.md`.
The agent contract is `context/prompts/repository/REPOSITORY_INTELLIGENCE.md`.
