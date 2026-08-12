"use client";

import type {
  EngineeringPackage,
  EngineeringValidation,
  ReferenceSolutionSpec,
  StressTestReport,
} from "@/lib/types";
import {
  CheckCircle2,
  ChevronDown,
  Cpu,
  FlaskConical,
  GitBranch,
  ShieldCheck,
  XCircle,
} from "lucide-react";
import { useState } from "react";

interface EngineeringPanelProps {
  pkg: EngineeringPackage;
  validation: EngineeringValidation | null;
}

function VerdictBadge({ approved }: { approved: boolean }) {
  return approved ? (
    <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-emerald-500/10 text-emerald-600 dark:text-emerald-300 border border-emerald-500/30 text-xs font-semibold">
      <CheckCircle2 className="w-3.5 h-3.5" /> APPROVED
    </span>
  ) : (
    <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-red-500/10 text-red-500 dark:text-red-300 border border-red-500/30 text-xs font-semibold">
      <XCircle className="w-3.5 h-3.5" /> REJECTED
    </span>
  );
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  const [open, setOpen] = useState(true);
  return (
    <div className="rounded-2xl border line bg-surface-2/60 backdrop-blur-lg overflow-hidden">
      <button
        type="button"
        onClick={() => setOpen((v) => !v)}
        className="w-full flex items-center justify-between gap-2 px-4 py-3 text-sm font-semibold text-strong hover:bg-surface-2"
      >
        <span>{title}</span>
        <ChevronDown className={`w-4 h-4 text-faint transition-transform ${open ? "rotate-180" : ""}`} />
      </button>
      {open && <div className="px-4 pb-4 space-y-3">{children}</div>}
    </div>
  );
}

function ReferenceBlock({ solution }: { solution: ReferenceSolutionSpec }) {
  const [open, setOpen] = useState(false);
  return (
    <div className="rounded-xl border line bg-surface-1 p-3 space-y-2">
      <div className="flex items-center justify-between">
        <span className="text-xs font-medium text-muted">{solution.language}</span>
        {solution.verified ? (
          <span className="inline-flex items-center gap-1 text-xs text-emerald-500">
            <CheckCircle2 className="w-3.5 h-3.5" /> verified
          </span>
        ) : (
          <span className="inline-flex items-center gap-1 text-xs text-amber-500">
            <XCircle className="w-3.5 h-3.5" /> unverified
          </span>
        )}
      </div>
      {solution.complexity && <p className="text-xs text-faint">Complexity: {solution.complexity}</p>}
      {solution.algorithm && <p className="text-xs text-faint">Algorithm: {solution.algorithm}</p>}
      <button
        type="button"
        onClick={() => setOpen((v) => !v)}
        className="text-xs text-violet-600 dark:text-violet-300 font-medium hover:underline"
      >
        {open ? "Hide code" : "Show code"}
      </button>
      {open && (
        <pre className="text-xs p-3 rounded-lg bg-surface-2 overflow-x-auto max-h-48">{solution.code}</pre>
      )}
    </div>
  );
}

function StressBlock({ report }: { report: StressTestReport }) {
  return (
    <div className="rounded-xl border line bg-surface-1 p-3 flex items-center justify-between">
      <div>
        <p className="text-xs font-medium text-muted">
          {report.passed}/{report.rounds} rounds passed
        </p>
        <p className="text-[11px] text-faint">Max input size: {report.maxInputSize}</p>
      </div>
      {report.passed_all ? (
        <span className="inline-flex items-center gap-1 text-xs text-emerald-500">
          <CheckCircle2 className="w-3.5 h-3.5" /> passed
        </span>
      ) : (
        <span className="inline-flex items-center gap-1 text-xs text-red-500">
          <XCircle className="w-3.5 h-3.5" /> {report.failed} failed
        </span>
      )}
    </div>
  );
}

export function EngineeringPanel({ pkg, validation }: EngineeringPanelProps) {
  const categories = Object.entries(validation?.category_scores ?? {});
  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between flex-wrap gap-3">
        <div className="flex items-center gap-2 text-sm font-semibold text-strong">
          <Cpu className="w-4 h-4 text-violet-500" /> Engineering Package
        </div>
        {validation && <VerdictBadge approved={validation.status === "APPROVED"} />}
      </div>

      {validation && (
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
          {categories.map(([name, score]) => (
            <div key={name} className="rounded-xl border line bg-surface-2/60 p-3">
              <p className="text-[11px] uppercase tracking-wide text-faint">{name.replace("_", " ")}</p>
              <p className="text-lg font-bold gradient-text">{Math.round(score)}</p>
            </div>
          ))}
        </div>
      )}

      {validation && validation.critical_errors.length > 0 && (
        <div className="rounded-xl border border-red-500/30 bg-red-500/10 p-3 space-y-1">
          <p className="text-xs font-semibold text-red-500">Critical errors</p>
          {validation.critical_errors.map((err) => (
            <p key={err} className="text-xs text-red-500/80">{err}</p>
          ))}
        </div>
      )}

      <Section title={`Reference Solutions (${(pkg.referenceSolutions ?? []).length})`}>
        {(pkg.referenceSolutions ?? []).map((sol, i) => (
          <ReferenceBlock key={`${sol.language}-${i}`} solution={sol} />
        ))}
      </Section>

      <Section title={`Hidden Test Matrix (${(pkg.hiddenTestCases ?? []).length} questions)`}>
        {(pkg.hiddenTestCases ?? []).map((specs, qi) => (
          <div key={qi} className="space-y-2">
            <p className="text-xs font-medium text-muted flex items-center gap-1.5">
              <FlaskConical className="w-3.5 h-3.5 text-pink-500" /> Question {qi + 1} — {(specs ?? []).length} hidden tests
            </p>
            <div className="flex flex-wrap gap-1.5">
              {(specs ?? []).map((spec) => (
                <span
                  key={spec.category + spec.input}
                  title={spec.explanation}
                  className="px-2 py-1 rounded-lg border line bg-surface-1 text-[11px] text-muted"
                >
                  {spec.category}
                </span>
              ))}
            </div>
          </div>
        ))}
      </Section>

      <Section title={`Stress Test Reports (${(pkg.stressTestReports ?? []).length})`}>
        {(pkg.stressTestReports ?? []).map((report, i) => (
          <StressBlock key={i} report={report} />
        ))}
      </Section>

      <Section title="Stage Traceability">
        <div className="space-y-1.5">
          {(pkg.traceability?.stages ?? []).map((trace) => (
            <div
              key={trace.name}
              className="flex items-center justify-between text-xs rounded-lg border line bg-surface-1 px-3 py-2"
            >
              <span className="flex items-center gap-1.5 font-medium text-muted">
                <GitBranch className="w-3.5 h-3.5 text-violet-500/70" />
                {trace.name}
              </span>
              <span className="flex items-center gap-2 text-faint">
                <span className="inline-flex items-center gap-1">
                  <ShieldCheck className="w-3.5 h-3.5 text-emerald-500" /> {trace.provider}
                </span>
                {trace.status === "COMPLETED" ? (
                  <span className="text-emerald-500">✓</span>
                ) : (
                  <span className="text-amber-500">…</span>
                )}
                <span>{trace.durationMs}ms</span>
              </span>
            </div>
          ))}
        </div>
      </Section>
    </div>
  );
}
