"use client";

import { useState, useRef, useEffect } from "react";
import { Sparkles, ArrowUp, Code2, Zap, Terminal } from "lucide-react";
import { cn } from "@/lib/utils";

interface GradientChatInputProps {
  onSubmit: (prompt: string) => void;
  isLoading?: boolean;
  placeholder?: string;
  className?: string;
}

const PRESET_PROMPTS = [
  { label: "Python Data Structures", prompt: "Create a 3-question Python assessment on Trees, Graphs, and Hash Tables for Senior Devs." },
  { label: "DSA & Sorting", prompt: "Create a 2-question assessment on Binary Search and QuickSort with sample test cases." },
  { label: "Full-Stack API Design", prompt: "Create a 3-question JavaScript assessment on Async/Await, Fetch API, and Express routing." },
];

export function GradientChatInput({
  onSubmit,
  isLoading = false,
  placeholder = "Describe your coding assessment (e.g. '3 Python questions on Graph Algorithms for Senior Devs')...",
  className,
}: GradientChatInputProps) {
  const [value, setValue] = useState("");
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
      textareaRef.current.style.height = `${Math.min(textareaRef.current.scrollHeight, 180)}px`;
    }
  }, [value]);

  const handleSubmit = (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (!value.trim() || isLoading) return;
    onSubmit(value.trim());
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  const handleSelectPreset = (promptText: string) => {
    setValue(promptText);
    if (textareaRef.current) {
      textareaRef.current.focus();
    }
  };

  return (
    <div className={cn("w-full max-w-4xl mx-auto space-y-4", className)}>
      {/* Quick Prompt Pills */}
      <div className="flex flex-wrap items-center gap-2 justify-center sm:justify-start">
        <span className="text-xs font-medium text-faint flex items-center gap-1">
          <Zap className="w-3.5 h-3.5 text-amber-400" /> Suggestions:
        </span>
        {PRESET_PROMPTS.map((preset, idx) => (
          <button
            key={idx}
            type="button"
            onClick={() => handleSelectPreset(preset.prompt)}
            className="text-xs px-3 py-1.5 rounded-full border line bg-surface-2 text-muted hover:text-strong hover:border-violet-500/50 hover:bg-violet-950/10 dark:hover:bg-violet-950/20 transition-all duration-200 backdrop-blur-md flex items-center gap-1.5 group"
          >
            <Code2 className="w-3 h-3 text-violet-400 group-hover:scale-110 transition-transform" />
            {preset.label}
          </button>
        ))}
      </div>

      {/* Main 21st Gradient Input Box Container */}
      <div className="relative group">
        {/* Animated Gradient Glow Border Backdrop */}
        <div className="absolute -inset-0.5 rounded-2xl bg-gradient-to-r from-violet-600 via-pink-500 via-cyan-400 to-indigo-600 opacity-60 blur-md group-hover:opacity-100 group-focus-within:opacity-100 transition duration-500 animate-aurora-gradient" />

        {/* Input Card Container */}
        <div className="relative rounded-2xl bg-surface border line-strong p-3 sm:p-4 shadow-2xl backdrop-blur-xl transition-all duration-300">
          <form onSubmit={handleSubmit} className="space-y-3">
            <div className="flex items-start gap-3">
              <div className="mt-1 p-2 rounded-xl bg-violet-500/10 border border-violet-500/20 text-violet-500 dark:text-violet-400">
                <Sparkles className="w-5 h-5 animate-pulse" />
              </div>
              <textarea
                ref={textareaRef}
                value={value}
                onChange={(e) => setValue(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder={placeholder}
                rows={2}
                disabled={isLoading}
                className="w-full bg-transparent text-sm sm:text-base text-strong placeholder-faint focus:outline-none resize-none min-h-[50px] max-h-[180px] leading-relaxed"
              />
            </div>

            {/* Bottom Toolbar & Action Controls */}
            <div className="flex items-center justify-between pt-2 border-t line">
              <div className="flex items-center gap-2 text-xs text-faint">
                <span className="inline-flex items-center gap-1 bg-surface-2 px-2 py-1 rounded border line text-muted">
                  <Terminal className="w-3 h-3 text-cyan-500 dark:text-cyan-400" /> Assessment Generator v1.0
                </span>
                <span className="hidden sm:inline-flex items-center gap-1 text-[11px] text-faint">
                  Press <kbd className="px-1 py-0.5 bg-surface-2 border line rounded text-[10px] text-muted">Enter</kbd> to generate, <kbd className="px-1 py-0.5 bg-surface-2 border line rounded text-[10px] text-muted">Shift+Enter</kbd> for line break
                </span>
              </div>

              <button
                type="submit"
                disabled={isLoading || !value.trim()}
                className={cn(
                  "relative group/btn flex items-center justify-center gap-2 px-5 py-2 rounded-xl text-xs sm:text-sm font-semibold transition-all duration-300 shadow-lg",
                  value.trim() && !isLoading
                    ? "bg-gradient-to-r from-violet-600 to-indigo-600 text-white hover:from-violet-500 hover:to-indigo-500 hover:shadow-violet-500/25 hover:scale-[1.02]"
                    : "bg-surface-2 text-faint border line cursor-not-allowed"
                )}
              >
                {isLoading ? (
                  <>
                    <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                    <span>Generating...</span>
                  </>
                ) : (
                  <>
                    <span>Generate Assessment</span>
                    <ArrowUp className="w-4 h-4 group-hover/btn:-translate-y-0.5 transition-transform" />
                  </>
                )}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
}
