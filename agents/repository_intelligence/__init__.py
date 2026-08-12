"""Repository Intelligence Agent.

Scans the repository, understands the existing implementation, detects what is
built versus what is missing against the TalHelix v2.0 target architecture, and
produces an execution plan before development begins.

Run with: python -m agents.repository_intelligence --repo . --out reports
"""

from __future__ import annotations

from agents.repository_intelligence.analyzer import GapAnalyzer
from agents.repository_intelligence.manifest import TARGET_LAYERS
from agents.repository_intelligence.planner import TaskPlanner
from agents.repository_intelligence.scanner import RepositoryScanner

__all__ = [
    "GapAnalyzer",
    "RepositoryScanner",
    "TaskPlanner",
    "TARGET_LAYERS",
]
