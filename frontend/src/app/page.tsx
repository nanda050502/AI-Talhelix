"use client";

import { useState, useEffect } from "react";
import { generateAssessment, generateAssessmentV2 } from "@/lib/api";
import type {
  Assessment,
  EngineeringPackage,
  EngineeringValidation,
  ValidationResult,
} from "@/lib/types";
import { GradientChatInput } from "@/components/gradient-chat-input";
import { AgentProcessingStates } from "@/components/agent-processing-states";
import { LeetCodeWorkspace } from "@/components/leetcode-workspace";
import { EngineeringPanel } from "@/components/engineering-panel";
import {
  Sparkles,
  AlertTriangle,
  Moon,
  Sun,
  Layers,
  Braces,
} from "lucide-react";

const DEFAULT_DEMO_ASSESSMENT: Assessment = {
  assessment_title: "Senior Software Engineer Assessment - Algorithms & System Logic",
  assessment_description: "Evaluates candidates on graph algorithms, dynamic programming, and data structure optimizations.",
  duration_minutes: 60,
  passing_score: 75,
  seb_enabled: true,
  questions: [
    {
      question_title: "Network Delay Time & Routing Optimization",
      question_difficulty: "Medium",
      question_marks: 35,
      question_tags: ["Graph", "Dijkstra", "Shortest Path"],
      description: "You are given a network of `n` nodes, labeled from `1` to `n`. You are also given `times`, a list of travel times as directed edges `times[i] = (u_i, v_i, w_i)`, where `u_i` is the source node, `v_i` is the target node, and `w_i` is the signal travel time from source to target.\n\nWe send a signal from a given node `k`. Return the minimum time it takes for all the `n` nodes to receive the signal. If it is impossible for all the `n` nodes to receive the signal, return `-1`.",
      input_format: "First line contains n and k. Subsequent lines contain times array (u, v, w).",
      output_format: "Single integer representing the time delay or -1.",
      constraints: [
        "1 <= k <= n <= 100",
        "1 <= times.length <= 6000",
        "0 <= w_i <= 100",
      ],
      examples: [
        {
          input: "times = [[2,1,1],[2,3,1],[3,4,1]], n = 4, k = 2",
          expected_output: "2",
          explanation: "The signal starts at node 2. Node 1 and 3 receive signal at time 1. Node 4 receives signal at time 2.",
        },
        {
          input: "times = [[1,2,1]], n = 2, k = 1",
          expected_output: "1",
          explanation: "Signal travels directly from node 1 to node 2 in 1 unit of time.",
        },
      ],
      starter_codes: [
        {
          language: "Python 3",
          code: `import heapq
from typing import List

class Solution:
    def networkDelayTime(self, times: List[List[int]], n: int, k: int) -> int:
        # Build adjacency graph
        graph = {}
        for u, v, w in times:
            if u not in graph:
                graph[u] = []
            graph[u].append((v, w))
            
        # Min-heap priority queue (dist, node)
        pq = [(0, k)]
        distances = {}
        
        while pq:
            d, node = heapq.heappop(pq)
            if node in distances:
                continue
            distances[node] = d
            
            if node in graph:
                for neighbor, weight in graph[node]:
                    if neighbor not in distances:
                        heapq.heappush(pq, (d + weight, neighbor))
                        
        if len(distances) == n:
            return max(distances.values())
        return -1
`,
        },
        {
          language: "JavaScript",
          code: `/**
 * @param {number[][]} times
 * @param {number} n
 * @param {number} k
 * @return {number}
 */
var networkDelayTime = function(times, n, k) {
  // Build adjacency list graph & compute shortest paths
  return -1;
};
`,
        },
      ],
      test_cases: [
        {
          input: "times = [[2,1,1],[2,3,1],[3,4,1]], n = 4, k = 2",
          expected_output: "2",
          explanation: "Signal reaches all 4 nodes in 2 time units.",
          is_sample: true,
          order_index: 0,
          weight: 50,
        },
        {
          input: "times = [[1,2,1]], n = 2, k = 2",
          expected_output: "-1",
          explanation: "Node 1 is unreachable from node 2.",
          is_sample: true,
          order_index: 1,
          weight: 50,
        },
      ],
      time_limit_ms: 1000,
      memory_limit_kb: 256000,
      max_submissions: 5,
    },
    {
      question_title: "LRU Cache Memory Optimization",
      question_difficulty: "Hard",
      question_marks: 40,
      question_tags: ["Data Structure", "Hash Table", "Doubly Linked List"],
      description: "Design a data structure that follows the constraints of a Least Recently Used (LRU) cache.\n\nImplement the `LRUCache` class with `get(key)` and `put(key, value)` operating in O(1) average time complexity.",
      input_format: "Method invocations and arguments.",
      output_format: "Return value array.",
      constraints: [
        "1 <= capacity <= 3000",
        "0 <= key <= 10^4",
        "0 <= value <= 10^5",
        "At most 2 * 10^5 calls to get and put",
      ],
      examples: [
        {
          input: '["LRUCache", "put", "put", "get", "put", "get"], [[2], [1, 1], [2, 2], [1], [3, 3], [2]]',
          expected_output: "[null, null, null, 1, null, -1]",
          explanation: "Key 2 was evicted when key 3 was inserted.",
        },
      ],
      starter_codes: [
        {
          language: "Python 3",
          code: `class LRUCache:

    def __init__(self, capacity: int):
        self.cap = capacity
        self.cache = {}

    def get(self, key: int) -> int:
        if key not in self.cache:
            return -1
        val = self.cache.pop(key)
        self.cache[key] = val
        return val

    def put(self, key: int, value: int) -> None:
        if key in self.cache:
            self.cache.pop(key)
        elif len(self.cache) >= self.cap:
            # Evict LRU key (first key inserted)
            first_key = next(iter(self.cache))
            del self.cache[first_key]
        self.cache[key] = value
`,
        },
      ],
      test_cases: [
        {
          input: '["LRUCache", "put", "put", "get"], [[2], [1, 1], [2, 2], [1]]',
          expected_output: "[null, null, null, 1]",
          explanation: "Basic cache hit verification.",
          is_sample: true,
          order_index: 0,
          weight: 100,
        },
      ],
      time_limit_ms: 1200,
      memory_limit_kb: 512000,
      max_submissions: 5,
    },
  ],
};

function ThemeToggle() {
  const [dark, setDark] = useState(true);

  useEffect(() => {
    const stored = localStorage.getItem("theme");
    setDark(stored ? stored === "dark" : window.matchMedia("(prefers-color-scheme: dark)").matches);
  }, []);

  const toggle = () => {
    const next = !dark;
    setDark(next);
    document.documentElement.classList.toggle("dark", next);
    document.documentElement.style.colorScheme = next ? "dark" : "light";
    localStorage.setItem("theme", next ? "dark" : "light");
  };

  return (
    <button
      type="button"
      onClick={toggle}
      aria-label={dark ? "Switch to light mode" : "Switch to dark mode"}
      className="flex items-center gap-2 px-3.5 py-1.5 rounded-full border line bg-surface-2 text-muted hover:text-strong hover:border-violet-500/50 transition-all duration-200"
    >
      {dark ? <Sun className="w-4 h-4 text-amber-400" /> : <Moon className="w-4 h-4 text-violet-500" />}
      <span className="text-xs font-medium">{dark ? "Light" : "Dark"}</span>
    </button>
  );
}

export default function GeneratorPage() {
  const [assessment, setAssessment] = useState<Assessment | null>(DEFAULT_DEMO_ASSESSMENT);
  const [validation, setValidation] = useState<ValidationResult | null>({
    status: "valid",
    overall_score: 95,
    critical_errors: [],
    major_errors: [],
    minor_suggestions: ["Consider adding more edge cases"],
  });
  const [loading, setLoading] = useState(false);
  const [processingStep, setProcessingStep] = useState(0);
  const [error, setError] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);
  const [v2Mode, setV2Mode] = useState(false);
  const [engineeringPkg, setEngineeringPkg] = useState<EngineeringPackage | null>(null);
  const [engineeringValidation, setEngineeringValidation] = useState<EngineeringValidation | null>(null);

  const handleGenerate = async (promptText: string) => {
    setLoading(true);
    setError(null);
    setProcessingStep(0);

    const stepInterval = setInterval(() => {
      setProcessingStep((prev) => (prev < 4 ? prev + 1 : prev));
    }, 600);

    try {
      if (v2Mode) {
        const data = await generateAssessmentV2(promptText);
        setAssessment(data.assessment);
        setValidation(data.validation);
        setEngineeringPkg(data.engineering_package);
        setEngineeringValidation(data.engineering_validation);
      } else {
        const data = await generateAssessment(promptText);
        setAssessment(data.assessment);
        setValidation(data.validation);
        setEngineeringPkg(null);
        setEngineeringValidation(null);
      }
      setProcessingStep(4);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Generation failed");
    } finally {
      clearInterval(stepInterval);
      setLoading(false);
    }
  };

  const handleCopyJson = () => {
    if (!assessment) return;
    navigator.clipboard.writeText(JSON.stringify(assessment, null, 2));
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <main className="flex-1 max-w-7xl w-full mx-auto px-3 sm:px-6 py-6 sm:py-8 space-y-8">
      {/* Header Banner */}
      <header className="text-center space-y-3 max-w-3xl mx-auto">
        <div className="flex items-center justify-between gap-3">
          <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full border border-violet-500/30 bg-violet-500/10 text-violet-600 dark:text-violet-300 text-xs font-medium backdrop-blur-md shadow-inner">
            <Sparkles className="w-3.5 h-3.5 text-pink-500 dark:text-pink-400 animate-spin" />
            <span>Next-Gen AI Assessment Engine</span>
          </div>
          <ThemeToggle />
        </div>

        <h1 className="text-3xl sm:text-4xl font-extrabold tracking-tight">
          <span className="gradient-text">Talhelix Authoring AI</span>
        </h1>

        <p className="text-xs sm:text-sm text-faint max-w-xl mx-auto leading-relaxed">
          Transform natural language specifications into validated, platform-compliant assessment packages with unit tests & starter code.
        </p>

        <div className="flex items-center justify-center gap-1.5 pt-1">
          <button
            type="button"
            onClick={() => setV2Mode(false)}
            className={`inline-flex items-center gap-1.5 px-4 py-2 rounded-full text-xs font-medium border transition-all ${
              !v2Mode
                ? "border-violet-500/50 bg-violet-500/15 text-violet-600 dark:text-violet-300"
                : "border line bg-surface-2 text-muted hover:text-strong"
            }`}
          >
            <Braces className="w-3.5 h-3.5" /> Platform V1
          </button>
          <button
            type="button"
            onClick={() => setV2Mode(true)}
            className={`inline-flex items-center gap-1.5 px-4 py-2 rounded-full text-xs font-medium border transition-all ${
              v2Mode
                ? "border-violet-500/50 bg-violet-500/15 text-violet-600 dark:text-violet-300"
                : "border line bg-surface-2 text-muted hover:text-strong"
            }`}
          >
            <Layers className="w-3.5 h-3.5" /> Engineering V2
          </button>
        </div>
      </header>

      {/* 21st Gradient Chat Input Box */}
      <section>
        <GradientChatInput onSubmit={handleGenerate} isLoading={loading} />
      </section>

      {/* AI Processing Stepper when loading */}
      {loading && (
        <section className="reveal-in">
          <AgentProcessingStates currentStepIndex={processingStep} />
        </section>
      )}

      {/* Error Banner */}
      {error && (
        <div className="max-w-4xl mx-auto rounded-2xl border border-red-500/30 bg-red-500/10 dark:bg-red-950/40 p-4 text-sm text-red-500 dark:text-red-300 flex items-start gap-3 backdrop-blur-lg">
          <AlertTriangle className="w-5 h-5 text-red-400 shrink-0 mt-0.5" />
          <div>
            <h4 className="font-semibold text-red-600 dark:text-red-200">Assessment Generation Error</h4>
            <p className="mt-1 text-xs text-red-500/80 dark:text-red-300/80">{error}</p>
          </div>
        </div>
      )}

      {/* LeetCode Style IDE Workspace */}
      {assessment && (
        <section className="reveal-in">
          <LeetCodeWorkspace
            assessment={assessment}
            validation={validation}
            onCopyJson={handleCopyJson}
            copied={copied}
          />
        </section>
      )}

      {/* V2 Engineering Package Panel */}
      {v2Mode && engineeringPkg && (
        <section className="reveal-in max-w-4xl mx-auto">
          <EngineeringPanel pkg={engineeringPkg} validation={engineeringValidation} />
        </section>
      )}
    </main>
  );
}