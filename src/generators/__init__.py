"""Generation agents: structured AI producers for the pipeline."""

from src.generators.assessment import AssessmentGeneratorAgent, AssessmentJsonBuilder
from src.generators.base import AgentContext, GenerationAgent, GenerationError
from src.generators.contracts import (
    AssessmentBlueprint,
    AssessmentPackage,
    ExampleCase,
    IntentObject,
    IntentValidation,
    QuestionPlan,
    QuestionSpec,
    StarterCodeSpec,
    TestCaseSpec,
)
from src.generators.intent import (
    IntentAnalyzerAgent,
    IntentNormalizerAgent,
    IntentValidatorAgent,
)
from src.generators.metadata import MetadataGeneratorAgent
from src.generators.planner import (
    AssessmentPlannerAgent,
    DifficultyPlannerAgent,
    MarksAllocatorAgent,
    TopicDistributorAgent,
)
from src.generators.questions import (
    HiddenTestGeneratorAgent,
    QuestionGeneratorAgent,
    StarterCodeGeneratorAgent,
    TestCaseGeneratorAgent,
)
from src.generators.review import (
    EngineeringReviewAgent,
    HiddenTestReviewAgent,
    ReferenceSolutionReviewAgent,
)

__all__ = [
    "AgentContext",
    "AssessmentBlueprint",
    "AssessmentGeneratorAgent",
    "AssessmentJsonBuilder",
    "AssessmentPackage",
    "AssessmentPlannerAgent",
    "DifficultyPlannerAgent",
    "EngineeringReviewAgent",
    "ExampleCase",
    "GenerationAgent",
    "GenerationError",
    "HiddenTestGeneratorAgent",
    "HiddenTestReviewAgent",
    "IntentAnalyzerAgent",
    "IntentNormalizerAgent",
    "IntentObject",
    "IntentValidation",
    "IntentValidatorAgent",
    "MarksAllocatorAgent",
    "MetadataGeneratorAgent",
    "QuestionGeneratorAgent",
    "QuestionPlan",
    "QuestionSpec",
    "ReferenceSolutionReviewAgent",
    "StarterCodeGeneratorAgent",
    "StarterCodeSpec",
    "TestCaseGeneratorAgent",
    "TestCaseSpec",
    "TopicDistributorAgent",
]
