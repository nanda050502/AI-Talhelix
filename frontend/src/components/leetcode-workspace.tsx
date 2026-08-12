"use client";

import { useState, useRef, useEffect, useCallback } from "react";
import type { Assessment, ExecutionResult, ValidationResult } from "@/lib/types";
import { executeCode } from "@/lib/api";
import {
  Brain,
  ListChecks,
  CheckCircle,
  Clock,
  Shield,
  Play,
  Send,
  RotateCcw,
  Copy,
  Check,
  ChevronDown,
  Terminal,
  FileText,
  Maximize2,
  Minimize2,
  GripVertical,
  GripHorizontal,
  Moon,
  Sun,
} from "lucide-react";
import { cn } from "@/lib/utils";

interface LeetCodeWorkspaceProps {
  assessment: Assessment;
  validation: ValidationResult | null;
  onCopyJson: () => void;
  copied: boolean;
}

const SUPPORTED_LANGUAGES = [
  { id: "python", name: "Python 3", extension: ".py" },
  { id: "javascript", name: "JavaScript", extension: ".js" },
  { id: "typescript", name: "TypeScript", extension: ".ts" },
  { id: "cpp", name: "C++ 20", extension: ".cpp" },
  { id: "java", name: "Java 17", extension: ".java" },
  { id: "go", name: "Go 1.21", extension: ".go" },
];

export function LeetCodeWorkspace({
  assessment,
  validation,
  onCopyJson,
  copied,
}: LeetCodeWorkspaceProps) {
  const [activeQuestionIndex, setActiveQuestionIndex] = useState(0);
  const activeQuestion = assessment.questions[activeQuestionIndex] || assessment.questions[0];

  // Theme state for top toolbar toggle
  const [isDark, setIsDark] = useState(true);

  useEffect(() => {
    const isDarkMode = document.documentElement.classList.contains("dark");
    setIsDark(isDarkMode);
  }, []);

  const toggleTheme = () => {
    const next = !isDark;
    setIsDark(next);
    document.documentElement.classList.toggle("dark", next);
    document.documentElement.style.colorScheme = next ? "dark" : "light";
    localStorage.setItem("theme", next ? "dark" : "light");
  };

  // Language & Code state
  const [selectedLang, setSelectedLang] = useState<string>("python");
  const [codes, setCodes] = useState<Record<string, string>>({});

  // Initialize code when question changes or on load
  useEffect(() => {
    if (!activeQuestion) return;
    const initialCodes: Record<string, string> = {};
    
    // Find starter code matching selected lang or available ones
    if (activeQuestion.starter_codes && activeQuestion.starter_codes.length > 0) {
      activeQuestion.starter_codes.forEach((sc) => {
        const langKey = sc.language.toLowerCase();
        initialCodes[langKey] = sc.code;
      });
    }

    // Default fallbacks for common languages if missing
    SUPPORTED_LANGUAGES.forEach((lang) => {
      if (!initialCodes[lang.id]) {
        if (lang.id === "python") {
          initialCodes[lang.id] = `def solution():\n    # Write your solution here\n    pass\n`;
        } else if (lang.id === "javascript" || lang.id === "typescript") {
          initialCodes[lang.id] = `function solution() {\n  // Write your solution here\n}\n`;
        } else if (lang.id === "cpp") {
          initialCodes[lang.id] = `#include <iostream>\nusing namespace std;\n\nint main() {\n    // Solution code\n    return 0;\n}\n`;
        } else if (lang.id === "java") {
          initialCodes[lang.id] = `public class Solution {\n    public static void main(String[] args) {\n        // Solution code\n    }\n}\n`;
        } else {
          initialCodes[lang.id] = `package main\n\nfunc main() {\n    // Solution code\n}\n`;
        }
      }
    });

    setCodes(initialCodes);

    // Default to first available language in starter_codes if available
    if (activeQuestion.starter_codes && activeQuestion.starter_codes.length > 0) {
      const firstLang = activeQuestion.starter_codes[0].language.toLowerCase();
      setSelectedLang(firstLang.includes("python") ? "python" : firstLang.includes("javascript") ? "javascript" : firstLang);
    }
  }, [activeQuestionIndex, activeQuestion]);

  const currentCode = codes[selectedLang] || "";

  const handleCodeChange = (newCode: string) => {
    setCodes((prev) => ({ ...prev, [selectedLang]: newCode }));
  };

  const handleResetCode = () => {
    if (!activeQuestion) return;
    const matched = activeQuestion.starter_codes?.find(
      (sc) => sc.language.toLowerCase().includes(selectedLang)
    );
    if (matched) {
      setCodes((prev) => ({ ...prev, [selectedLang]: matched.code }));
    }
  };

  // Splitter state for left/right resize (percentage)
  const [splitRatio, setSplitRatio] = useState(44); // 44% left, 56% right
  const [isDraggingSplit, setIsDraggingSplit] = useState(false);

  // Bottom console drawer height (px)
  const [consoleHeight, setConsoleHeight] = useState(260);
  const [isDraggingConsole, setIsDraggingConsole] = useState(false);
  const [isConsoleCollapsed, setIsConsoleCollapsed] = useState(false);

  // Left Panel Tab
  const [leftTab, setLeftTab] = useState<"description" | "testsuite" | "specs">("description");

  // Right Bottom Drawer Tab
  const [bottomTab, setBottomTab] = useState<"testcase" | "result">("testcase");
  const [selectedTestCaseIndex, setSelectedTestCaseIndex] = useState(0);

  // Execution & Simulation State
  const [isRunning, setIsRunning] = useState(false);
  const [executionError, setExecutionError] = useState<string | null>(null);
  const [executionResult, setExecutionResult] = useState<{
    status: "Accepted" | "Wrong Answer" | "Runtime Error";
    passedCount: number;
    totalCount: number;
    runtimeMs: number;
    compilationError: string | null;
    cases: Array<{
      input: string;
      expected: string;
      actual: string;
      passed: boolean;
      error: string | null;
    }>;
  } | null>(null);

  // Dragging logic for left/right split
  const containerRef = useRef<HTMLDivElement>(null);

  const handleSplitMouseDown = (e: React.MouseEvent) => {
    e.preventDefault();
    setIsDraggingSplit(true);
  };

  const handleConsoleMouseDown = (e: React.MouseEvent) => {
    e.preventDefault();
    setIsDraggingConsole(true);
  };

  const handleMouseMove = useCallback(
    (e: MouseEvent) => {
      if (isDraggingSplit && containerRef.current) {
        const rect = containerRef.current.getBoundingClientRect();
        const offsetX = e.clientX - rect.left;
        const newRatio = Math.max(25, Math.min(75, (offsetX / rect.width) * 100));
        setSplitRatio(newRatio);
      }

      if (isDraggingConsole && containerRef.current) {
        const rect = containerRef.current.getBoundingClientRect();
        const offsetY = rect.bottom - e.clientY;
        const newHeight = Math.max(120, Math.min(550, offsetY));
        setConsoleHeight(newHeight);
      }
    },
    [isDraggingSplit, isDraggingConsole]
  );

  const handleMouseUp = useCallback(() => {
    setIsDraggingSplit(false);
    setIsDraggingConsole(false);
  }, []);

  useEffect(() => {
    if (isDraggingSplit || isDraggingConsole) {
      window.addEventListener("mousemove", handleMouseMove);
      window.addEventListener("mouseup", handleMouseUp);
    } else {
      window.removeEventListener("mousemove", handleMouseMove);
      window.removeEventListener("mouseup", handleMouseUp);
    }
    return () => {
      window.removeEventListener("mousemove", handleMouseMove);
      window.removeEventListener("mouseup", handleMouseUp);
    };
  }, [isDraggingSplit, isDraggingConsole, handleMouseMove, handleMouseUp]);

  // Run Testcases against the real execution backend
  const handleRunCode = async (isSubmit = false) => {
    if (!activeQuestion) return;
    setIsRunning(true);
    setExecutionError(null);
    setBottomTab("result");
    setIsConsoleCollapsed(false);

    try {
      const testCases = isSubmit
        ? activeQuestion.test_cases
        : activeQuestion.test_cases.filter(
            (tc) => tc.is_sample || activeQuestion.test_cases.length <= 2
          );
      const casesToRun = testCases.length > 0 ? testCases : activeQuestion.test_cases;

      const result: ExecutionResult = await executeCode(
        currentCode,
        casesToRun.map((tc) => ({
          input: tc.input,
          expected_output: tc.expected_output,
        })),
        selectedLang
      );

      setExecutionResult({
        status: result.status,
        passedCount: result.passed_count,
        totalCount: result.total_count,
        runtimeMs: result.cases.reduce((acc, c) => acc + c.runtime_ms, 0),
        compilationError: result.compilation_error,
        cases: result.cases.map((c) => ({
          input: c.input,
          expected: c.expected,
          actual: c.actual,
          passed: c.passed,
          error: c.error,
        })),
      });
    } catch (err) {
      setExecutionResult(null);
      setExecutionError(
        err instanceof Error
          ? err.message
          : "Execution failed. Only Python code is executable in this preview."
      );
    } finally {
      setIsRunning(false);
    }
  };

  return (
    <div className="w-full flex flex-col space-y-4">
      {/* Top Assessment Control Header Banner */}
      <div className="rounded-2xl glass-card p-4 sm:p-5 border line-strong shadow-xl flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex items-center gap-3 overflow-x-auto pb-1 md:pb-0">
          <div className="p-2.5 rounded-xl bg-violet-500/10 border border-violet-500/30 text-violet-500 dark:text-violet-400 shrink-0">
            <Brain className="w-5 h-5" />
          </div>
          <div>
            <div className="flex items-center gap-2 text-xs font-mono text-violet-600 dark:text-violet-400 uppercase tracking-wider">
              <span>{assessment.questions.length} Questions</span> • 
              <span>{assessment.duration_minutes} Mins</span> • 
              <span>Pass: {assessment.passing_score}%</span>
            </div>
            <h2 className="text-lg sm:text-xl font-bold text-strong truncate">{assessment.assessment_title}</h2>
          </div>
        </div>

        {/* Question Selector Tabs & Copy Action */}
        <div className="flex items-center gap-3 shrink-0">
          <div className="flex items-center gap-1 bg-surface-2 p-1 rounded-xl border line">
            {assessment.questions.map((q, idx) => (
              <button
                key={idx}
                onClick={() => setActiveQuestionIndex(idx)}
                className={cn(
                  "px-3 py-1.5 rounded-lg text-xs font-medium transition-all flex items-center gap-1.5",
                  activeQuestionIndex === idx
                    ? "bg-violet-600 text-white shadow-md font-semibold"
                    : "text-muted hover:text-strong hover:bg-surface-3"
                )}
              >
                <span>Q{idx + 1}</span>
                <span
                  className={cn(
                    "text-[10px] px-1.5 py-0.2 rounded font-mono uppercase",
                    q.question_difficulty?.toLowerCase() === "easy"
                      ? "bg-emerald-500/20 text-emerald-300"
                      : q.question_difficulty?.toLowerCase() === "medium"
                      ? "bg-amber-500/20 text-amber-300"
                      : "bg-red-500/20 text-red-300"
                  )}
                >
                  {q.question_difficulty?.charAt(0) || "M"}
                </span>
              </button>
            ))}
          </div>

          <button
            onClick={onCopyJson}
            className="flex items-center gap-1.5 px-3.5 py-1.5 rounded-xl bg-surface-2 border line hover:border-violet-500/40 text-xs font-medium text-strong transition"
          >
            {copied ? <Check className="w-3.5 h-3.5 text-emerald-500" /> : <Copy className="w-3.5 h-3.5 text-faint" />}
            <span>{copied ? "Copied" : "JSON"}</span>
          </button>
        </div>
      </div>

      {/* Main LeetCode Dual Split Panel Container */}
      <div
        ref={containerRef}
        className="relative w-full min-h-[680px] h-[calc(100vh-240px)] rounded-2xl border line-strong bg-surface shadow-2xl overflow-hidden flex flex-col md:flex-row select-none"
      >
        {/* ============================================================ */}
        {/* LEFT PANEL: Problem Description, Constraints, Examples */}
        {/* ============================================================ */}
        <div
          style={{ width: `${splitRatio}%` }}
          className="h-full flex flex-col bg-surface border-r line overflow-hidden shrink-0"
        >
          {/* Description Top Header Navigation Tabs */}
          <div className="flex items-center justify-between px-4 py-2.5 border-b line bg-surface-2 shrink-0">
            <div className="flex items-center gap-1">
              <button
                onClick={() => setLeftTab("description")}
                className={cn(
                  "px-3 py-1.5 rounded-lg text-xs font-medium transition flex items-center gap-1.5",
                  leftTab === "description"
                    ? "bg-surface text-strong border line shadow-sm"
                    : "text-faint hover:text-muted"
                )}
              >
                <FileText className="w-3.5 h-3.5 text-violet-500" />
                <span>Description</span>
              </button>

              <button
                onClick={() => setLeftTab("testsuite")}
                className={cn(
                  "px-3 py-1.5 rounded-lg text-xs font-medium transition flex items-center gap-1.5",
                  leftTab === "testsuite"
                    ? "bg-surface text-strong border line shadow-sm"
                    : "text-faint hover:text-muted"
                )}
              >
                <ListChecks className="w-3.5 h-3.5 text-amber-500" />
                <span>Test Suite ({activeQuestion.test_cases?.length || 0})</span>
              </button>

              <button
                onClick={() => setLeftTab("specs")}
                className={cn(
                  "px-3 py-1.5 rounded-lg text-xs font-medium transition flex items-center gap-1.5",
                  leftTab === "specs"
                    ? "bg-surface text-strong border line shadow-sm"
                    : "text-faint hover:text-muted"
                )}
              >
                <Shield className="w-3.5 h-3.5 text-emerald-500" />
                <span>Specs</span>
              </button>
            </div>

            <div className="flex items-center gap-2">
              <span className="text-[11px] font-mono text-faint">
                Q{activeQuestionIndex + 1} of {assessment.questions.length}
              </span>
            </div>
          </div>

          {/* Left Panel Scrollable Body */}
          <div className="flex-1 overflow-y-auto p-5 space-y-6 text-sm">
            {leftTab === "description" && (
              <>
                {/* Title & Badges Bar */}
                <div className="space-y-3 pb-4 border-b line">
                  <div className="flex items-center justify-between gap-2">
                    <h1 className="text-xl sm:text-2xl font-bold text-strong leading-snug">
                      {activeQuestionIndex + 1}. {activeQuestion.question_title}
                    </h1>
                  </div>

                  <div className="flex flex-wrap items-center gap-2">
                    <span
                      className={cn(
                        "px-2.5 py-0.5 rounded-md text-xs font-medium uppercase tracking-wide border",
                        activeQuestion.question_difficulty?.toLowerCase() === "easy"
                          ? "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border-emerald-500/30"
                          : activeQuestion.question_difficulty?.toLowerCase() === "medium"
                          ? "bg-amber-500/10 text-amber-600 dark:text-amber-400 border-amber-500/30"
                          : "bg-red-500/10 text-red-500 dark:text-red-400 border-red-500/30"
                      )}
                    >
                      {activeQuestion.question_difficulty || "Medium"}
                    </span>

                    <span className="px-2.5 py-0.5 rounded-md bg-surface-2 border line text-xs font-mono text-muted">
                      {activeQuestion.question_marks} Marks
                    </span>

                    <span className="px-2.5 py-0.5 rounded-md bg-surface-2 border line text-xs font-mono text-muted flex items-center gap-1">
                      <Clock className="w-3 h-3 text-cyan-500" />
                      {activeQuestion.time_limit_ms ?? 1000}ms limit
                    </span>

                    {activeQuestion.question_tags?.map((tag) => (
                      <span
                        key={tag}
                        className="px-2 py-0.5 rounded-md bg-violet-500/10 text-violet-600 dark:text-violet-300 border border-violet-500/20 text-[11px] font-mono"
                      >
                        {tag}
                      </span>
                    ))}
                  </div>
                </div>

                {/* Problem Statement Description */}
                <div className="space-y-2">
                  <h3 className="text-xs font-bold uppercase tracking-wider text-faint">Problem Statement</h3>
                  <div className="text-muted leading-relaxed whitespace-pre-line text-sm bg-surface-2/60 p-4 rounded-xl border line">
                    {activeQuestion.description}
                  </div>
                </div>

                {/* Formatted Examples Section */}
                {activeQuestion.examples && activeQuestion.examples.length > 0 ? (
                  <div className="space-y-4">
                    <h3 className="text-xs font-bold uppercase tracking-wider text-faint">Examples</h3>
                    {activeQuestion.examples.map((ex, idx) => (
                      <div key={idx} className="space-y-2 bg-surface-2 p-4 rounded-xl border line">
                        <div className="text-xs font-semibold text-strong font-mono">Example {idx + 1}:</div>
                        <div className="space-y-1.5 text-xs font-mono">
                          <div className="flex gap-2">
                            <span className="text-faint font-sans font-semibold min-w-[70px]">Input:</span>
                            <code className="text-cyan-600 dark:text-cyan-300 bg-surface-3 px-2 py-0.5 rounded border line">
                              {ex.input}
                            </code>
                          </div>
                          <div className="flex gap-2">
                            <span className="text-faint font-sans font-semibold min-w-[70px]">Output:</span>
                            <code className="text-pink-600 dark:text-pink-300 bg-surface-3 px-2 py-0.5 rounded border line">
                              {ex.expected_output || ex.output}
                            </code>
                          </div>
                          {ex.explanation && (
                            <div className="flex gap-2 pt-1 border-t line font-sans text-muted text-xs">
                              <span className="text-faint font-semibold min-w-[70px]">Explanation:</span>
                              <span>{ex.explanation}</span>
                            </div>
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  /* Fallback display of Sample Testcases as Examples */
                  activeQuestion.test_cases && (
                    <div className="space-y-4">
                      <h3 className="text-xs font-bold uppercase tracking-wider text-faint">Examples</h3>
                      {activeQuestion.test_cases.filter((tc) => tc.is_sample).slice(0, 2).map((tc, idx) => (
                        <div key={idx} className="space-y-2 bg-surface-2 p-4 rounded-xl border line">
                          <div className="text-xs font-semibold text-strong font-mono">Example {idx + 1}:</div>
                          <div className="space-y-1.5 text-xs font-mono">
                            <div className="flex gap-2">
                              <span className="text-faint font-sans font-semibold min-w-[70px]">Input:</span>
                              <code className="text-cyan-600 dark:text-cyan-300 bg-surface-3 px-2 py-0.5 rounded border line">
                                {tc.input}
                              </code>
                            </div>
                            <div className="flex gap-2">
                              <span className="text-faint font-sans font-semibold min-w-[70px]">Output:</span>
                              <code className="text-pink-600 dark:text-pink-300 bg-surface-3 px-2 py-0.5 rounded border line">
                                {tc.expected_output}
                              </code>
                            </div>
                            {tc.explanation && (
                              <div className="flex gap-2 pt-1 border-t line font-sans text-muted text-xs">
                                <span className="text-faint font-semibold min-w-[70px]">Explanation:</span>
                                <span>{tc.explanation}</span>
                              </div>
                            )}
                          </div>
                        </div>
                      ))}
                    </div>
                  )
                )}

                {/* Input & Output Format */}
                <div className="grid gap-3 sm:grid-cols-2">
                  <div className="bg-surface-2 p-3.5 rounded-xl border line space-y-1">
                    <span className="text-[11px] font-bold uppercase tracking-wider text-faint">Input Format</span>
                    <p className="text-xs text-muted leading-relaxed">{activeQuestion.input_format}</p>
                  </div>
                  <div className="bg-surface-2 p-3.5 rounded-xl border line space-y-1">
                    <span className="text-[11px] font-bold uppercase tracking-wider text-faint">Output Format</span>
                    <p className="text-xs text-muted leading-relaxed">{activeQuestion.output_format}</p>
                  </div>
                </div>

                {/* Constraints List */}
                {activeQuestion.constraints && activeQuestion.constraints.length > 0 && (
                  <div className="space-y-2">
                    <h3 className="text-xs font-bold uppercase tracking-wider text-faint">Constraints</h3>
                    <ul className="space-y-1.5">
                      {activeQuestion.constraints.map((c, i) => (
                        <li
                          key={i}
                          className="text-xs font-mono text-muted bg-surface-2 px-3 py-1.5 rounded-lg border line flex items-center gap-2"
                        >
                          <span className="w-1.5 h-1.5 rounded-full bg-violet-500 shrink-0" />
                          <span>{c}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </>
            )}

            {leftTab === "testsuite" && (
              <div className="space-y-4">
                <h3 className="text-xs font-bold uppercase tracking-wider text-faint">Test Case Suite Details</h3>
                <div className="space-y-3">
                  {activeQuestion.test_cases?.map((tc, idx) => (
                    <div key={idx} className="bg-surface-2 p-4 rounded-xl border line space-y-2">
                      <div className="flex items-center justify-between text-xs">
                        <span className="font-mono font-semibold text-strong">Test Case #{idx + 1}</span>
                        {tc.is_sample ? (
                          <span className="px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border border-emerald-500/20 text-[10px]">
                            Sample Case
                          </span>
                        ) : (
                          <span className="px-2 py-0.5 rounded bg-amber-500/10 text-amber-600 dark:text-amber-400 border border-amber-500/20 text-[10px]">
                            Hidden Test (Weight: {tc.weight}%)
                          </span>
                        )}
                      </div>

                      <div className="space-y-1 text-xs font-mono">
                        <div>
                          <span className="text-faint font-sans">Input: </span>
                          <code className="text-cyan-600 dark:text-cyan-300">{tc.input}</code>
                        </div>
                        <div>
                          <span className="text-faint font-sans">Expected: </span>
                          <code className="text-pink-600 dark:text-pink-300">{tc.expected_output}</code>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {leftTab === "specs" && (
              <div className="space-y-4">
                <h3 className="text-xs font-bold uppercase tracking-wider text-faint">Assessment Specifications</h3>
                <div className="grid gap-3">
                  <div className="bg-surface-2 p-3.5 rounded-xl border line space-y-1">
                    <div className="text-xs font-medium text-strong">SEB Environment Lockdown</div>
                    <div className="text-xs text-muted">
                      {assessment.seb_enabled ? "Enabled — Safe Exam Browser lockdown enforced" : "Disabled"}
                    </div>
                  </div>

                  <div className="bg-surface-2 p-3.5 rounded-xl border line space-y-1">
                    <div className="text-xs font-medium text-strong">Passing Benchmark</div>
                    <div className="text-xs text-muted">{assessment.passing_score}% total mark threshold</div>
                  </div>

                  {validation && (
                    <div className="bg-surface-2 p-3.5 rounded-xl border line space-y-2">
                      <div className="flex items-center justify-between text-xs font-medium text-strong">
                        <span>Quality Validation Score</span>
                        <span className="text-emerald-500">{validation.overall_score}/100</span>
                      </div>
                      <div className="w-full bg-surface-3 rounded-full h-2 overflow-hidden border line">
                        <div
                          className="bg-emerald-500 h-full transition-all"
                          style={{ width: `${validation.overall_score}%` }}
                        />
                      </div>
                    </div>
                  )}
                </div>
              </div>
            )}
          </div>
        </div>

        {/* ============================================================ */}
        {/* DRAGGABLE HORIZONTAL SPLITTER BAR */}
        {/* ============================================================ */}
        <div
          onMouseDown={handleSplitMouseDown}
          className={cn(
            "w-2 hover:w-2 bg-surface-3 border-x line cursor-col-resize flex items-center justify-center transition-colors group shrink-0 hidden md:flex",
            isDraggingSplit && "bg-violet-500 border-violet-500"
          )}
          title="Drag to resize panels"
        >
          <GripVertical className="w-3 h-3 text-faint group-hover:text-strong transition" />
        </div>

        {/* ============================================================ */}
        {/* RIGHT PANEL: Code Editor Pane & Bottom Testcases Drawer */}
        {/* ============================================================ */}
        <div className="flex-1 flex flex-col h-full overflow-hidden bg-slate-950 text-slate-100 relative">
          {/* Top Control Bar Pane (Language Selector, Dark/Light Mode, Run/Submit) */}
          <div className="flex flex-wrap items-center justify-between gap-3 px-4 py-2.5 border-b line bg-surface-2 shrink-0">
            {/* Language Selector & Reset */}
            <div className="flex items-center gap-2">
              <div className="relative">
                <select
                  value={selectedLang}
                  onChange={(e) => setSelectedLang(e.target.value)}
                  className="appearance-none bg-surface border line rounded-lg px-3 py-1.5 pr-8 text-xs font-mono text-strong focus:outline-none focus:border-violet-500/50 transition cursor-pointer"
                >
                  {SUPPORTED_LANGUAGES.map((lang) => (
                    <option key={lang.id} value={lang.id}>
                      {lang.name}
                    </option>
                  ))}
                </select>
                <ChevronDown className="w-3.5 h-3.5 text-faint absolute right-2.5 top-1/2 -translate-y-1/2 pointer-events-none" />
              </div>

              <button
                onClick={handleResetCode}
                title="Reset to Starter Code"
                className="p-1.5 rounded-lg border line bg-surface text-faint hover:text-strong hover:bg-surface-3 transition"
              >
                <RotateCcw className="w-3.5 h-3.5" />
              </button>
            </div>

            {/* Controls: Theme Toggle & Run / Submit Action Buttons */}
            <div className="flex items-center gap-2">
              {/* Dark / Light Mode Toggle */}
              <button
                onClick={toggleTheme}
                title={isDark ? "Switch to Light Mode" : "Switch to Dark Mode"}
                className="p-1.5 rounded-lg border line bg-surface text-faint hover:text-strong hover:bg-surface-3 transition flex items-center gap-1 px-2.5 text-xs font-medium"
              >
                {isDark ? <Sun className="w-3.5 h-3.5 text-amber-400" /> : <Moon className="w-3.5 h-3.5 text-violet-500" />}
                <span className="text-[11px] text-muted">{isDark ? "Light" : "Dark"}</span>
              </button>

              {/* Run Code Button */}
              <button
                onClick={() => handleRunCode(false)}
                disabled={isRunning}
                className="flex items-center gap-1.5 px-3.5 py-1.5 rounded-lg bg-surface-3 border line hover:border-violet-500/40 text-xs font-semibold text-strong transition shadow-sm"
              >
                <Play className="w-3.5 h-3.5 text-emerald-400 fill-emerald-400" />
                <span>Run</span>
              </button>

              {/* Submit Code Button */}
              <button
                onClick={() => handleRunCode(true)}
                disabled={isRunning}
                className="flex items-center gap-1.5 px-4 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-semibold shadow-md hover:shadow-emerald-500/20 transition"
              >
                <Send className="w-3.5 h-3.5" />
                <span>Submit</span>
              </button>
            </div>
          </div>

          {/* Interactive Code Editor Area */}
          <div className="flex-1 relative overflow-hidden bg-slate-950 font-mono text-xs text-slate-200">
            <textarea
              value={currentCode}
              onChange={(e) => handleCodeChange(e.target.value)}
              spellCheck={false}
              className="w-full h-full p-4 bg-transparent resize-none font-mono text-xs text-slate-100 placeholder-slate-600 focus:outline-none leading-relaxed border-none selection:bg-violet-600 selection:text-white"
              style={{
                tabSize: 2,
              }}
            />
          </div>

          {/* ============================================================ */}
          {/* DRAGGABLE VERTICAL CONSOLE RESIZER HANDLE */}
          {/* ============================================================ */}
          <div
            onMouseDown={handleConsoleMouseDown}
            className={cn(
              "h-2 hover:h-2 bg-slate-900 border-t border-slate-800 cursor-row-resize flex items-center justify-center transition-colors group shrink-0",
              isDraggingConsole && "bg-violet-600 border-violet-600"
            )}
            title="Drag to resize testcases console"
          >
            <GripHorizontal className="w-4 h-3 text-slate-600 group-hover:text-slate-200 transition" />
          </div>

          {/* ============================================================ */}
          {/* BOTTOM RESIZABLE CONSOLE / TESTCASES & RESULTS DRAWER */}
          {/* ============================================================ */}
          <div
            style={{ height: isConsoleCollapsed ? "38px" : `${consoleHeight}px` }}
            className="w-full bg-slate-900 border-t border-slate-800 flex flex-col shrink-0 transition-all duration-150"
          >
            {/* Drawer Header Tabs */}
            <div className="flex items-center justify-between px-4 py-1.5 border-b border-slate-800 bg-slate-950 shrink-0">
              <div className="flex items-center gap-2">
                <button
                  onClick={() => {
                    setBottomTab("testcase");
                    setIsConsoleCollapsed(false);
                  }}
                  className={cn(
                    "px-3 py-1 rounded-md text-xs font-semibold transition flex items-center gap-1.5",
                    bottomTab === "testcase" && !isConsoleCollapsed
                      ? "bg-slate-800 text-white"
                      : "text-slate-400 hover:text-slate-200"
                  )}
                >
                  <Terminal className="w-3.5 h-3.5 text-cyan-400" />
                  <span>Testcase</span>
                </button>

                <button
                  onClick={() => {
                    setBottomTab("result");
                    setIsConsoleCollapsed(false);
                  }}
                  className={cn(
                    "px-3 py-1 rounded-md text-xs font-semibold transition flex items-center gap-1.5 relative",
                    bottomTab === "result" && !isConsoleCollapsed
                      ? "bg-slate-800 text-white"
                      : "text-slate-400 hover:text-slate-200"
                  )}
                >
                  <CheckCircle className="w-3.5 h-3.5 text-emerald-400" />
                  <span>Test Result</span>
                  {executionResult && (
                    <span className="w-2 h-2 rounded-full bg-emerald-400 animate-ping absolute right-1 top-1" />
                  )}
                </button>
              </div>

              {/* Collapse/Expand Toggle */}
              <button
                onClick={() => setIsConsoleCollapsed(!isConsoleCollapsed)}
                className="p-1 rounded text-slate-400 hover:text-slate-200 hover:bg-slate-800 transition"
              >
                {isConsoleCollapsed ? <Maximize2 className="w-3.5 h-3.5" /> : <Minimize2 className="w-3.5 h-3.5" />}
              </button>
            </div>

            {/* Drawer Content Area */}
            {!isConsoleCollapsed && (
              <div className="flex-1 overflow-y-auto p-4 font-mono text-xs space-y-4">
                {bottomTab === "testcase" && (
                  <div className="space-y-3">
                    {/* Sample Test Case Selector Tabs */}
                    <div className="flex items-center gap-2">
                      {activeQuestion.test_cases?.map((tc, idx) => (
                        <button
                          key={idx}
                          onClick={() => setSelectedTestCaseIndex(idx)}
                          className={cn(
                            "px-3 py-1 rounded-lg border text-xs font-medium transition",
                            selectedTestCaseIndex === idx
                              ? "bg-violet-600/30 border-violet-500 text-violet-300 font-semibold"
                              : "bg-slate-950 border-slate-800 text-slate-400 hover:text-slate-200"
                          )}
                        >
                          Case {idx + 1}
                        </button>
                      ))}
                    </div>

                    {/* Active Testcase Details */}
                    {activeQuestion.test_cases && activeQuestion.test_cases[selectedTestCaseIndex] && (
                      <div className="space-y-3">
                        <div>
                          <label className="text-[11px] text-slate-400 block mb-1 font-sans font-semibold">
                            Input =
                          </label>
                          <div className="bg-slate-950 border border-slate-800 rounded-lg p-2.5 text-cyan-300 leading-relaxed font-mono">
                            {activeQuestion.test_cases[selectedTestCaseIndex].input}
                          </div>
                        </div>

                        <div>
                          <label className="text-[11px] text-slate-400 block mb-1 font-sans font-semibold">
                            Expected Output =
                          </label>
                          <div className="bg-slate-950 border border-slate-800 rounded-lg p-2.5 text-pink-300 leading-relaxed font-mono">
                            {activeQuestion.test_cases[selectedTestCaseIndex].expected_output}
                          </div>
                        </div>
                      </div>
                    )}
                  </div>
                )}

                {bottomTab === "result" && (
                  <div className="space-y-4">
                    {isRunning ? (
                      <div className="flex items-center gap-3 py-6 justify-center text-slate-400">
                        <div className="w-5 h-5 border-2 border-violet-500 border-t-transparent rounded-full animate-spin" />
                        <span>Compiling & Running Test Suite...</span>
                      </div>
                    ) : executionResult ? (
                      <div className="space-y-4">
                        {/* Status Header Bar */}
                        <div className="flex items-center justify-between">
                          <div className="flex items-center gap-2">
                            <span
                              className={cn(
                                "text-base font-extrabold",
                                executionResult.status === "Accepted"
                                  ? "text-emerald-400"
                                  : "text-red-400"
                              )}
                            >
                              {executionResult.status}
                            </span>
                            <span className="text-slate-400 text-xs font-sans">
                              ({executionResult.passedCount}/{executionResult.totalCount} test cases passed)
                            </span>
                          </div>

                          <div className="flex items-center gap-3 text-[11px] text-slate-400">
                            <span>Runtime: <strong className="text-slate-200">{executionResult.runtimeMs} ms</strong></span>
                            {executionResult.compilationError && (
                              <span className="text-red-400 truncate max-w-[280px]" title={executionResult.compilationError}>
                                {executionResult.compilationError}
                              </span>
                            )}
                          </div>
                        </div>

                        {/* Test Cases Results List */}
                        <div className="space-y-2">
                          {executionResult.cases.map((c, i) => (
                            <div key={i} className="bg-slate-950 border border-slate-800 rounded-lg p-3 space-y-1.5">
                              <div className="flex items-center justify-between text-xs">
                                <span className="font-semibold text-slate-300">Case {i + 1}</span>
                                <span
                                  className={
                                    c.passed
                                      ? "text-emerald-400 font-semibold text-[11px]"
                                      : "text-red-400 font-semibold text-[11px]"
                                  }
                                >
                                  {c.passed ? "Passed" : c.error || "Failed"}
                                </span>
                              </div>
                              <div className="grid grid-cols-2 gap-2 text-[11px]">
                                <div>
                                  <span className="text-slate-500 block">Input</span>
                                  <code className="text-cyan-300">{c.input}</code>
                                </div>
                                <div>
                                  <span className="text-slate-500 block">Expected</span>
                                  <code className="text-pink-300">{c.expected}</code>
                                </div>
                                <div>
                                  <span className="text-slate-500 block">Your Output</span>
                                  <code className={c.passed ? "text-emerald-300" : "text-red-300"}>
                                    {c.actual || "(no output)"}
                                  </code>
                                </div>
                              </div>
                            </div>
                          ))}
                        </div>
                      </div>
                    ) : executionError ? (
                      <div className="py-4 text-center text-red-400 text-xs">
                        {executionError}
                      </div>
                    ) : (
                      <div className="py-6 text-center text-slate-500 text-xs">
                        Click "Run" or "Submit" to execute code against the test suite.
                      </div>
                    )}
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
