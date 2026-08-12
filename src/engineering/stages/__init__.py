"""Engineering stages: one module owns exactly one artifact."""

from src.engineering.stages.acquisition import AcquisitionStage
from src.engineering.stages.algorithm import AlgorithmStage
from src.engineering.stages.assembly import AssemblyStage
from src.engineering.stages.base import EngineeringStage, StageContext
from src.engineering.stages.boilerplate import BoilerplateStage
from src.engineering.stages.hidden_tests import HiddenTestStage
from src.engineering.stages.intent import IntentStage
from src.engineering.stages.metadata import MetadataStage
from src.engineering.stages.package import PackageStage
from src.engineering.stages.planning import PlannerStage
from src.engineering.stages.questions import QuestionStage
from src.engineering.stages.reference import ReferenceSolutionStage
from src.engineering.stages.repair import RepairStage
from src.engineering.stages.research import ResearchStage
from src.engineering.stages.review import ReviewStage
from src.engineering.stages.stress_tests import StressTestStage
from src.engineering.stages.tests import TestCaseStage
from src.engineering.stages.validation import ValidationStage

__all__ = [
    "AcquisitionStage",
    "AlgorithmStage",
    "AssemblyStage",
    "BoilerplateStage",
    "EngineeringStage",
    "HiddenTestStage",
    "IntentStage",
    "MetadataStage",
    "PackageStage",
    "PlannerStage",
    "QuestionStage",
    "ReferenceSolutionStage",
    "RepairStage",
    "ResearchStage",
    "ReviewStage",
    "StageContext",
    "StressTestStage",
    "TestCaseStage",
    "ValidationStage",
]
