"use client";

export interface ApiEnvelope<T> {
  success: boolean;
  data: T;
  metadata?: Record<string, unknown>;
  requestId?: string;
  timestamp?: string;
}

export interface ApiErrorEnvelope {
  success: false;
  error: { code: string; message: string; details: string[] };
  requestId?: string;
  timestamp?: string;
}

export interface StarterCode {
  language: string;
  code: string;
}

export interface TestCase {
  input: string;
  expected_output: string;
  explanation: string;
  is_sample: boolean;
  order_index: number;
  weight: number;
}

export interface Question {
  question_title: string;
  question_difficulty: string;
  question_marks: number;
  question_tags: string[];
  description: string;
  input_format: string;
  output_format: string;
  constraints: string[];
  examples: Array<{ input: string; expected_output?: string; output?: string; explanation: string }>;
  starter_codes: StarterCode[];
  test_cases: TestCase[];
  time_limit_ms: number;
  memory_limit_kb: number;
  max_submissions: number;
}

export interface Assessment {
  assessment_title: string;
  assessment_description: string;
  duration_minutes: number;
  passing_score: number;
  seb_enabled: boolean;
  questions: Question[];
}

export interface ValidationResult {
  status: string;
  overall_score: number;
  critical_errors: string[];
  major_errors: string[];
  minor_suggestions: string[];
}

export interface GenerateData {
  assessment: Assessment;
  validation: ValidationResult;
}

export interface HiddenTestSpec {
  category: string;
  input: string;
  expectedOutput: string;
  explanation: string;
}

export interface ReferenceSolutionSpec {
  language: string;
  code: string;
  algorithm: string;
  complexity: string;
  verified: boolean;
}

export interface StressTestReport {
  rounds: number;
  passed: number;
  failed: number;
  maxInputSize: number;
  notes: string[];
  passed_all: boolean;
}

export interface StageTrace {
  name: string;
  provider: string;
  model: string;
  promptVersion: string;
  status: string;
  durationMs: number;
  artifacts: string[];
}

export interface EngineeringTraceability {
  acquisitionMode: string;
  stages: StageTrace[];
}

export interface EngineeringValidation {
  status: string;
  overall_score: number;
  v1_score: number;
  critical_errors: string[];
  major_errors: string[];
  minor_suggestions: string[];
  category_scores: Record<string, number>;
}

export interface EngineeringPackage {
  assessment: Assessment;
  referenceSolutions: ReferenceSolutionSpec[];
  hiddenTestCases: HiddenTestSpec[][];
  sampleTestCases: HiddenTestSpec[][];
  stressTestReports: StressTestReport[];
  traceability: EngineeringTraceability;
}

export interface GenerateV2Data {
  assessment: Assessment;
  engineering_package: EngineeringPackage;
  validation: ValidationResult;
  engineering_validation: EngineeringValidation;
}

export interface ExecutionCaseResult {
  input: string;
  expected: string;
  actual: string;
  passed: boolean;
  error: string | null;
  runtime_ms: number;
}

export interface ExecutionResult {
  status: "Accepted" | "Wrong Answer" | "Runtime Error";
  syntax_valid: boolean;
  passed_count: number;
  total_count: number;
  execution_score: number;
  compilation_error: string | null;
  cases: ExecutionCaseResult[];
}
