"use client";

import type {
  ApiEnvelope,
  Assessment,
  ExecutionResult,
  GenerateData,
  GenerateV2Data,
  ValidationResult,
} from "@/lib/types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1";

async function postJson<T>(path: string, body: unknown): Promise<ApiEnvelope<T>> {
  const response = await fetch(`${API_BASE}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const payload = (await response.json()) as ApiEnvelope<T>;
  if (!response.ok || !payload.success) {
    const err = payload as unknown as { error?: { message: string } };
    throw new Error(err?.error?.message ?? `Request failed (${response.status})`);
  }
  return payload;
}

export async function generateAssessment(request: string): Promise<GenerateData> {
  const envelope = await postJson<GenerateData>("/generate-assessment", { request });
  return envelope.data;
}

export async function generateAssessmentV2(
  request: string,
  stageMap?: Record<string, string | string[]>
): Promise<GenerateV2Data> {
  const envelope = await postJson<GenerateV2Data>("/generate-assessment/v2", {
    request,
    stage_map: stageMap,
  });
  return envelope.data;
}

export async function validateAssessment(assessment: Assessment): Promise<ValidationResult> {
  const envelope = await postJson<ValidationResult>("/validate", { assessment });
  return envelope.data;
}

export async function executeCode(
  code: string,
  testCases: Array<{ input: string; expected_output: string }>,
  language = "python"
): Promise<ExecutionResult> {
  const envelope = await postJson<ExecutionResult>("/execute", {
    code,
    language,
    test_cases: testCases,
  });
  return envelope.data;
}
