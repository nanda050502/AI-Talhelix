"""Shared domain constants and enumerations.

Canonical vocabulary derived from ``context/DOMAIN_MODEL.md`` and
``context/DATABASE_ARCHITECTURE.md``. No alternative names should be introduced.
"""

from __future__ import annotations

from enum import Enum


class EntityStatus(str, Enum):
    """Lifecycle state shared by every persisted entity."""

    DRAFT = "draft"
    ACTIVE = "active"
    PENDING = "pending"
    PUBLISHED = "published"
    ARCHIVED = "archived"
    DELETED = "deleted"


class DifficultyLevel(str, Enum):
    """Overall challenge level of an assessment."""

    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"
    MIXED = "mixed"


class QuestionDifficulty(str, Enum):
    """Per-question difficulty."""

    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class AlgorithmCategory(str, Enum):
    """Algorithm classification for a question."""

    ARRAYS = "arrays"
    LOOPS = "loops"
    STRINGS = "strings"
    RECURSION = "recursion"
    TREES = "trees"
    GRAPHS = "graphs"
    DYNAMIC_PROGRAMMING = "dynamic_programming"
    GREEDY = "greedy"
    BINARY_SEARCH = "binary_search"
    SORTING = "sorting"
    HASHING = "hashing"
    MATH = "math"
    OTHER = "other"


class Language(str, Enum):
    """Programming languages supported by the platform."""

    PYTHON = "python"
    JAVA = "java"
    CPP = "cpp"
    JAVASCRIPT = "javascript"
    GO = "go"
    RUST = "rust"
    CSHARP = "csharp"
    KOTLIN = "kotlin"


class Complexity(str, Enum):
    """Asymptotic complexity labels for reference solutions."""

    O_1 = "O(1)"
    O_LOG_N = "O(log n)"
    O_N = "O(n)"
    O_N_LOG_N = "O(n log n)"
    O_N2 = "O(n^2)"
    O_N3 = "O(n^3)"
    O_2_N = "O(2^n)"
    O_N_FACTORIAL = "O(n!)"


class BloomLevel(str, Enum):
    """Bloom's taxonomy level for a learning outcome."""

    REMEMBER = "remember"
    UNDERSTAND = "understand"
    APPLY = "apply"
    ANALYZE = "analyze"
    EVALUATE = "evaluate"
    CREATE = "create"


class TestCaseCategory(str, Enum):
    """Category of a test case."""

    SAMPLE = "sample"
    HIDDEN = "hidden"
    BOUNDARY = "boundary"
    EDGE = "edge"
    STRESS = "stress"
    RANDOMIZED = "randomized"
    REGRESSION = "regression"


class TestCaseVisibility(str, Enum):
    """Whether a test case is visible to candidates."""

    SAMPLE = "sample"
    HIDDEN = "hidden"


class ConstraintType(str, Enum):
    """Type of a question constraint."""

    RANGE = "range"
    TIME_LIMIT = "time_limit"
    MEMORY_LIMIT = "memory_limit"
    CONDITION = "condition"
    OTHER = "other"


class AssessmentType(str, Enum):
    """Type of an assessment."""

    CODING = "coding"
    MCQ = "mcq"
    SQL = "sql"
    SYSTEM_DESIGN = "system_design"


class Visibility(str, Enum):
    """Who can access an assessment."""

    PRIVATE = "private"
    ORGANIZATION = "organization"
    PUBLIC = "public"


class ReviewStatus(str, Enum):
    """Human review state."""

    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    NEEDS_REVISION = "needs_revision"


class ValidationStatus(str, Enum):
    """Outcome of a validation check."""

    PENDING = "pending"
    PASSED = "passed"
    FAILED = "failed"
    WARNING = "warning"


class Severity(str, Enum):
    """Severity of a validation or audit entry."""

    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


class ExportFormat(str, Enum):
    """Supported export formats."""

    PLATFORM_JSON = "platform_json"
    PDF = "pdf"
    MARKDOWN = "markdown"
    HTML = "html"
    DOCX = "docx"


class ExportStatus(str, Enum):
    """State of an export job."""

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class PromptStatus(str, Enum):
    """Lifecycle of a prompt."""

    DRAFT = "draft"
    ACTIVE = "active"
    DEPRECATED = "deprecated"
    ARCHIVED = "archived"


class GenerationStatus(str, Enum):
    """State of a generation session or workflow."""

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    RETRYING = "retrying"


class ProviderName(str, Enum):
    """Supported LLM providers."""

    OPENROUTER = "openrouter"
    GOOGLE = "google"
    DEEPSEEK = "deepseek"
    GEMINI = "gemini"
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GROQ = "groq"
    OLLAMA = "ollama"
    LOCAL = "local"
    MOCK = "mock"



class UserRole(str, Enum):
    """Platform user roles."""

    ADMINISTRATOR = "administrator"
    AUTHOR = "author"
    REVIEWER = "reviewer"
    FACULTY = "faculty"
    RECRUITER = "recruiter"
    TRAINER = "trainer"
    ORGANIZATION_ADMIN = "organization_admin"


class OrganizationType(str, Enum):
    """Kind of tenant."""

    UNIVERSITY = "university"
    COMPANY = "company"
    BOOTCAMP = "bootcamp"
    TRAINING_INSTITUTE = "training_institute"
    HIRING_ORGANIZATION = "hiring_organization"


class SubscriptionPlan(str, Enum):
    """Tenant subscription tier."""

    FREE = "free"
    PRO = "pro"
    ENTERPRISE = "enterprise"
