"""Authoring layer: original assessment content generators.

Layer 3 of the target architecture authors an original, faithful assessment
from an Educational Knowledge Package. Every generator is deterministic and
offline-capable: it produces original wording (never a copied problem
statement) grounded in the resolved problem's algorithmic contract.
"""

from src.authoring.assessment_json_builder import AssessmentJsonBuilder
from src.authoring.constraint_generator import ConstraintGenerator, ConstraintSpec
from src.authoring.example_generator import ExampleGenerator
from src.authoring.explanation_generator import ExplanationGenerator, ExplanationSpec
from src.authoring.story_generator import StoryGenerator, StorySpec

__all__ = [
    "AssessmentJsonBuilder",
    "ConstraintGenerator",
    "ConstraintSpec",
    "ExampleGenerator",
    "ExplanationGenerator",
    "ExplanationSpec",
    "StoryGenerator",
    "StorySpec",
]
