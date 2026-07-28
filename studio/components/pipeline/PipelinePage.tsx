"use client";

import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { FlaskConical, Send, RotateCcw, CheckCircle2, AlertTriangle, Zap, Clock } from "lucide-react";
import { usePipeline } from "@/hooks/usePipeline";
import { StageRow } from "@/components/pipeline/StageRow";
import { PIPELINE_STAGES } from "@/types/halo";

const EXAMPLE_IDEAS = [
  "A real-time collaborative document editing platform like Notion with offline support and conflict resolution.",
  "An AI-powered code review system that integrates with GitHub, detects security vulnerabilities, and suggests improvements.",
  "A multi-tenant SaaS analytics platform processing millions of events per second with real-time dashboards.",
];

export function PipelinePage() {
  const [input, setInput] = useState("");
  const {
    phase, stages, currentStage, globalError,
    totalDuration, idea, activeTab, stageData,
    setActiveTab, run, reset,
  } = usePipeline();

  const isIdle = phase === "idle";
  const isRunning = phase === "running";
  const isDone = phase === "complete";
  const isError = phase === "error";
  const canSubmit = input.trim().length >= 10 && isIdle;

  const completedCount = Object.values(stages).filter((s) => s.status === "success").length;

  return (
    <div style={{ display: "flex", flexDirection: "column", height: "100%", overflow: "hidden" }}>

      {/* ── Top input area ────────────────────────────────────────────────── */}
      <div
        style={{
          padding: "32px 36px 28px",
          borderBottom: "1px solid rgba(255,255,255,0.06)",
          background: "rgba(20,17,15,0.5)",
          flexShrink: 0,
        }}
      >
        {/* Header */}
        <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 20 }}>
          <div
            style={{
              width: 36,
              height: 36,
              borderRadius: 10,
              background: "linear-gradient(135deg, rgba(232,183,105,0.2), rgba(232,183,105,0.07))",
              border: "1px solid rgba(232,183,105,0.3)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            <FlaskConical size={16} color="#E8B769" />
          </div>
          <div>
            <h1 style={{ fontSize: 16, fontWeight: 700, color: "#F0EAE1", letterSpacing: "-0.01em" }}>
              Engineering Pipeline
            </h1>
            <p style={{ fontSize: 12, color: "#8C8377", marginTop: 2 }}>
              Describe your project idea. Halo will run the full 7-stage engineering stack.
            </p>
          </div>

          {/* Status badge */}
          {isRunning && (
            <div style={{ marginLeft: "auto", display: "flex", alignItems: "center", gap: 8, padding: "6px 12px", borderRadius: 20, background: "rgba(232,183,105,0.08)", border: "1px solid rgba(232,183,105,0.2)" }}>
              <div style={{ width: 6, height: 6, borderRadius: "50%", background: "#E8B769", boxShadow: "0 0 6px rgba(232,183,105,0.6)" }} className="animate-pulse" />
              <span style={{ fontSize: 12, color: "#E8B769", fontWeight: 500 }}>
                Running — Stage {completedCount + 1} of 7
              </span>
            </div>
          )}
          {isDone && (
            <div style={{ marginLeft: "auto", display: "flex", alignItems: "center", gap: 8, padding: "6px 12px", borderRadius: 20, background: "rgba(52,211,153,0.08)", border: "1px solid rgba(52,211,153,0.2)" }}>
              <CheckCircle2 size={13} style={{ color: "#34d399" }} />
              <span style={{ fontSize: 12, color: "#34d399", fontWeight: 500 }}>
                Complete — {totalDuration}s total
              </span>
            </div>
          )}
          {isError && (
            <div style={{ marginLeft: "auto", display: "flex", alignItems: "center", gap: 8, padding: "6px 12px", borderRadius: 20, background: "rgba(248,113,113,0.08)", border: "1px solid rgba(248,113,113,0.2)" }}>
              <AlertTriangle size={13} style={{ color: "#f87171" }} />
              <span style={{ fontSize: 12, color: "#f87171", fontWeight: 500 }}>Pipeline error</span>
            </div>
          )}
        </div>

        {/* Input or idea summary */}
        {isIdle ? (
          <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
            <div style={{ position: "relative" }}>
              <textarea
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder="Describe your project idea in detail…"
                rows={4}
                style={{
                  width: "100%",
                  background: "#1A1612",
                  border: "1px solid rgba(255,255,255,0.1)",
                  borderRadius: 12,
                  padding: "14px 16px",
                  fontSize: 14,
                  color: "#F0EAE1",
                  resize: "none",
                  outline: "none",
                  fontFamily: "inherit",
                  lineHeight: 1.6,
                  transition: "border-color 0.14s",
                  boxSizing: "border-box",
                }}
                onFocus={(e) => { e.target.style.borderColor = "rgba(232,183,105,0.4)"; }}
                onBlur={(e) => { e.target.style.borderColor = "rgba(255,255,255,0.1)"; }}
              />
              <div style={{ position: "absolute", bottom: 10, right: 12, fontSize: 11, color: "rgba(140,131,119,0.5)" }}>
                {input.length} chars {input.length < 10 && input.length > 0 ? "(min 10)" : ""}
              </div>
            </div>

            {/* Example ideas */}
            <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
              {EXAMPLE_IDEAS.map((ex, i) => (
                <button
                  key={i}
                  onClick={() => setInput(ex)}
                  style={{
                    padding: "5px 10px",
                    borderRadius: 6,
                    background: "rgba(255,255,255,0.04)",
                    border: "1px solid rgba(255,255,255,0.08)",
                    color: "#8C8377",
                    fontSize: 11,
                    cursor: "pointer",
                    textAlign: "left",
                    maxWidth: 260,
                    whiteSpace: "nowrap",
                    overflow: "hidden",
                    textOverflow: "ellipsis",
                    transition: "color 0.12s, border-color 0.12s",
                    fontFamily: "inherit",
                  }}
                  onMouseEnter={(e) => { e.currentTarget.style.color = "#F0EAE1"; e.currentTarget.style.borderColor = "rgba(255,255,255,0.14)"; }}
                  onMouseLeave={(e) => { e.currentTarget.style.color = "#8C8377"; e.currentTarget.style.borderColor = "rgba(255,255,255,0.08)"; }}
                  title={ex}
                >
                  {ex.slice(0, 55)}…
                </button>
              ))}
            </div>

            <div style={{ display: "flex", justifyContent: "flex-end" }}>
              <button
                disabled={!canSubmit}
                onClick={() => run(input.trim())}
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: 8,
                  padding: "10px 20px",
                  borderRadius: 10,
                  background: canSubmit
                    ? "linear-gradient(135deg, rgba(232,183,105,0.9), rgba(232,183,105,0.7))"
                    : "rgba(255,255,255,0.05)",
                  border: canSubmit ? "1px solid rgba(232,183,105,0.5)" : "1px solid rgba(255,255,255,0.08)",
                  color: canSubmit ? "#14110F" : "#8C8377",
                  fontSize: 13,
                  fontWeight: 600,
                  cursor: canSubmit ? "pointer" : "not-allowed",
                  transition: "all 0.14s",
                  fontFamily: "inherit",
                }}
              >
                <Zap size={14} />
                Run Pipeline
              </button>
            </div>
          </div>
        ) : (
          /* Active / done: idea summary bar */
          <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
            <div
              style={{
                flex: 1,
                background: "#1A1612",
                border: "1px solid rgba(255,255,255,0.07)",
                borderRadius: 10,
                padding: "10px 14px",
                fontSize: 13,
                color: "#F0EAE1",
                lineHeight: 1.5,
                display: "-webkit-box",
                WebkitLineClamp: 2,
                WebkitBoxOrient: "vertical",
                overflow: "hidden",
              }}
            >
              {idea}
            </div>
            {(isDone || isError) && (
              <button
                onClick={reset}
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: 7,
                  padding: "9px 16px",
                  borderRadius: 9,
                  background: "rgba(255,255,255,0.05)",
                  border: "1px solid rgba(255,255,255,0.09)",
                  color: "#8C8377",
                  fontSize: 12,
                  cursor: "pointer",
                  flexShrink: 0,
                  fontFamily: "inherit",
                  transition: "color 0.12s",
                }}
                onMouseEnter={(e) => { e.currentTarget.style.color = "#F0EAE1"; }}
                onMouseLeave={(e) => { e.currentTarget.style.color = "#8C8377"; }}
              >
                <RotateCcw size={13} />
                New Run
              </button>
            )}
          </div>
        )}

        {/* Global error */}
        {isError && globalError && (
          <div style={{ marginTop: 12, padding: "10px 14px", borderRadius: 9, background: "rgba(248,113,113,0.06)", border: "1px solid rgba(248,113,113,0.18)", fontSize: 12, color: "#f87171" }}>
            {globalError}
          </div>
        )}
      </div>

      {/* ── Stages list ───────────────────────────────────────────────────── */}
      <div style={{ flex: 1, overflowY: "auto", padding: "24px 36px", display: "flex", flexDirection: "column", gap: 8 }}>
        {!isIdle && (
          <>
            {/* Progress header */}
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 8 }}>
              <span style={{ fontSize: 11, fontWeight: 600, color: "rgba(140,131,119,0.6)", letterSpacing: "0.1em", textTransform: "uppercase" }}>
                Pipeline Stages
              </span>
              <span style={{ fontSize: 11, color: "#8C8377" }}>
                {completedCount} / 7 completed
              </span>
            </div>

            {/* Progress bar */}
            <div style={{ height: 2, background: "rgba(255,255,255,0.06)", borderRadius: 2, marginBottom: 16, overflow: "hidden" }}>
              <motion.div
                animate={{ width: `${(completedCount / 7) * 100}%` }}
                transition={{ duration: 0.4, ease: "easeOut" }}
                style={{ height: "100%", background: "linear-gradient(90deg, #E8B769, rgba(232,183,105,0.6))", borderRadius: 2 }}
              />
            </div>

            {PIPELINE_STAGES.map((stage, idx) => (
              <StageRow
                key={stage}
                stage={stage}
                index={idx}
                state={stages[stage]}
                isActive={currentStage === stage}
                isFocused={activeTab === stage}
                stageData={stageData[stage]}
                onClick={() => setActiveTab(activeTab === stage ? null : stage)}
              />
            ))}
          </>
        )}

        {/* Idle state */}
        {isIdle && (
          <AnimatePresence>
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              style={{ display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", height: 300, gap: 12 }}
            >
              <div
                style={{
                  width: 56,
                  height: 56,
                  borderRadius: 16,
                  background: "rgba(232,183,105,0.06)",
                  border: "1px solid rgba(232,183,105,0.12)",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                }}
              >
                <FlaskConical size={22} color="rgba(232,183,105,0.5)" />
              </div>
              <div style={{ textAlign: "center" }}>
                <div style={{ fontSize: 14, fontWeight: 500, color: "rgba(240,234,225,0.4)" }}>Ready to run</div>
                <div style={{ fontSize: 12, color: "rgba(140,131,119,0.5)", marginTop: 4 }}>
                  Enter a project idea above to start the 7-stage engineering pipeline.
                </div>
              </div>
              <div style={{ display: "flex", gap: 8, marginTop: 8 }}>
                {PIPELINE_STAGES.map((s, i) => (
                  <div
                    key={s}
                    style={{
                      width: 24,
                      height: 24,
                      borderRadius: 7,
                      display: "flex",
                      alignItems: "center",
                      justifyContent: "center",
                      background: "rgba(255,255,255,0.03)",
                      border: "1px solid rgba(255,255,255,0.07)",
                      fontSize: 10,
                      color: "rgba(140,131,119,0.4)",
                      fontWeight: 600,
                    }}
                  >
                    {i + 1}
                  </div>
                ))}
              </div>
            </motion.div>
          </AnimatePresence>
        )}
      </div>
    </div>
  );
}
