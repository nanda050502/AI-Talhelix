"use client";

import { motion, AnimatePresence } from "framer-motion";
import { CheckCircle2, Loader2, Cpu, FileCode2, ShieldCheck, Sparkles, BrainCircuit } from "lucide-react";
import { cn } from "@/lib/utils";

export interface StepState {
  id: string;
  label: string;
  description: string;
  icon: React.ElementType;
}

const PIPELINE_STEPS: StepState[] = [
  {
    id: "parse",
    label: "Analyzing Prompt & Intent",
    description: "Extracting target difficulty, topic tags, and question count...",
    icon: BrainCircuit,
  },
  {
    id: "generate",
    label: "Synthesizing Problem Statements",
    description: "Crafting real-world problem scenarios, constraints, and formulas...",
    icon: Cpu,
  },
  {
    id: "code",
    label: "Generating Starter Code & Tests",
    description: "Writing language implementations and sample/hidden test cases...",
    icon: FileCode2,
  },
  {
    id: "validate",
    label: "Validating Quality & Schema Rules",
    description: "Verifying test weights, passing score rules, and structure...",
    icon: ShieldCheck,
  },
  {
    id: "complete",
    label: "Assembling Final Assessment",
    description: "Formatting payload and generating validation score badge...",
    icon: Sparkles,
  },
];

interface AgentProcessingStatesProps {
  currentStepIndex: number;
  className?: string;
}

export function AgentProcessingStates({ currentStepIndex, className }: AgentProcessingStatesProps) {
  const activeStep = PIPELINE_STEPS[Math.min(currentStepIndex, PIPELINE_STEPS.length - 1)];

  return (
    <div className={cn("w-full max-w-3xl mx-auto my-8 p-6 sm:p-8 rounded-2xl bg-surface border line-strong backdrop-blur-xl shadow-2xl space-y-6 relative overflow-hidden", className)}>
      {/* Background Subtle Gradient Glow */}
      <div className="absolute -top-24 -right-24 w-72 h-72 bg-violet-500/10 dark:bg-violet-600/15 rounded-full blur-3xl pointer-events-none" />
      <div className="absolute -bottom-24 -left-24 w-72 h-72 bg-cyan-500/10 dark:bg-cyan-600/15 rounded-full blur-3xl pointer-events-none" />

      {/* Header */}
      <div className="flex items-center justify-between border-b line pb-4">
        <div className="flex items-center gap-3">
          <div className="relative">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-violet-600 to-indigo-600 p-0.5 animate-pulse">
              <div className="w-full h-full bg-surface rounded-[10px] flex items-center justify-center">
                <Cpu className="w-5 h-5 text-violet-500 dark:text-violet-400" />
              </div>
            </div>
            <span className="absolute -bottom-1 -right-1 w-3 h-3 bg-emerald-500 rounded-full border-2 border-surface animate-ping" />
          </div>
          <div>
            <h3 className="text-base font-semibold text-strong flex items-center gap-2">
              AI Agent Pipeline Processing
              <span className="text-xs px-2 py-0.5 rounded-full bg-violet-500/10 border border-violet-500/30 text-violet-600 dark:text-violet-300 font-mono">
                Stage {Math.min(currentStepIndex + 1, PIPELINE_STEPS.length)} / {PIPELINE_STEPS.length}
              </span>
            </h3>
            <p className="text-xs text-faint">Autonomous LLM generation & verification workflow</p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <Loader2 className="w-4 h-4 text-violet-500 dark:text-violet-400 animate-spin" />
          <span className="text-xs text-faint font-mono hidden sm:inline">Active</span>
        </div>
      </div>

      {/* Progress Bar */}
      <div className="space-y-1.5">
        <div className="w-full h-2 bg-surface-2 rounded-full overflow-hidden border line">
          <motion.div
            className="h-full bg-gradient-to-r from-violet-500 via-pink-500 to-cyan-400"
            initial={{ width: "0%" }}
            animate={{ width: `${((currentStepIndex + 1) / PIPELINE_STEPS.length) * 100}%` }}
            transition={{ duration: 0.5, ease: "easeInOut" }}
          />
        </div>
      </div>

      {/* Step Stepper List */}
      <div className="space-y-3 pt-2">
        {PIPELINE_STEPS.map((step, idx) => {
          const isDone = idx < currentStepIndex;
          const isCurrent = idx === currentStepIndex;
          const isPending = idx > currentStepIndex;
          const StepIcon = step.icon;

          return (
            <motion.div
              key={step.id}
              initial={{ opacity: 0, x: -10 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: idx * 0.05 }}
              className={cn(
                "flex items-start gap-4 p-3 rounded-xl border transition-all duration-300",
                isCurrent
                  ? "bg-violet-500/10 border-violet-500/50 shadow-lg shadow-violet-500/10 dark:bg-violet-950/30"
                  : isDone
                  ? "bg-surface-2 border line-strong opacity-80"
                  : "bg-transparent border line opacity-40"
              )}
            >
              <div className="mt-0.5 relative">
                {isDone ? (
                  <CheckCircle2 className="w-5 h-5 text-emerald-500 dark:text-emerald-400" />
                ) : isCurrent ? (
                  <div className="relative flex items-center justify-center">
                    <Loader2 className="w-5 h-5 text-violet-500 dark:text-violet-400 animate-spin" />
                  </div>
                ) : (
                  <div className="w-5 h-5 rounded-full border-2 border-slate-400 dark:border-slate-700 flex items-center justify-center text-[10px] text-faint font-mono">
                    {idx + 1}
                  </div>
                )}
              </div>

              <div className="flex-1 space-y-0.5">
                <div className="flex items-center justify-between">
                  <span
                    className={cn(
                      "text-sm font-medium flex items-center gap-2",
                      isCurrent ? "text-strong" : isDone ? "text-muted" : "text-faint"
                    )}
                  >
                    <StepIcon className={cn("w-4 h-4", isCurrent ? "text-violet-500 dark:text-violet-400" : isDone ? "text-emerald-500 dark:text-emerald-400" : "text-faint")} />
                    {step.label}
                  </span>
                  {isCurrent && (
                    <span className="text-[10px] px-2 py-0.5 rounded bg-violet-500/20 text-violet-600 dark:text-violet-300 font-mono animate-pulse">
                      Processing...
                    </span>
                  )}
                  {isDone && (
                    <span className="text-[10px] px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 font-mono">
                      Completed
                    </span>
                  )}
                </div>
                <p className="text-xs text-faint">{step.description}</p>
              </div>
            </motion.div>
          );
        })}
      </div>
    </div>
  );
}
