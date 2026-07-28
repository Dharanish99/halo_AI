"use client";

import { motion, AnimatePresence } from "framer-motion";
import {
  CheckCircle2, Loader2, Circle, XCircle,
  ChevronDown, ChevronUp, Clock, Hash,
} from "lucide-react";
import { STAGE_META, PipelineStage } from "@/types/halo";
import type { StageState } from "@/hooks/usePipeline";

interface StageRowProps {
  stage: PipelineStage;
  index: number;
  state: StageState;
  isActive: boolean;
  isFocused: boolean;
  stageData?: unknown;
  onClick: () => void;
}

const STATUS_ICON = {
  idle: <Circle size={15} style={{ color: "rgba(140,131,119,0.4)" }} />,
  running: <Loader2 size={15} style={{ color: "#E8B769" }} className="animate-spin" />,
  success: <CheckCircle2 size={15} style={{ color: "#34d399" }} />,
  error: <XCircle size={15} style={{ color: "#f87171" }} />,
};

const STATUS_LABEL_COLOR = {
  idle: "#8C8377",
  running: "#E8B769",
  success: "#34d399",
  error: "#f87171",
};

export function StageRow({ stage, index, state, isActive, isFocused, stageData, onClick }: StageRowProps) {
  const meta = STAGE_META[stage];
  const canExpand = state.status === "success" && stageData != null;

  return (
    <motion.div
      layout
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.2, delay: index * 0.04 }}
      style={{
        borderRadius: 12,
        overflow: "hidden",
        border: isFocused
          ? "1px solid rgba(232,183,105,0.22)"
          : isActive
          ? "1px solid rgba(232,183,105,0.12)"
          : "1px solid rgba(255,255,255,0.06)",
        background: isFocused
          ? "rgba(232,183,105,0.04)"
          : isActive
          ? "rgba(232,183,105,0.03)"
          : "#1A1612",
        transition: "border-color 0.18s, background 0.18s",
      }}
    >
      {/* Row header */}
      <div
        onClick={canExpand ? onClick : undefined}
        style={{
          display: "flex",
          alignItems: "center",
          gap: 14,
          padding: "14px 18px",
          cursor: canExpand ? "pointer" : "default",
        }}
      >
        {/* Index badge */}
        <div
          style={{
            width: 26,
            height: 26,
            borderRadius: 7,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            fontSize: 11,
            fontWeight: 700,
            flexShrink: 0,
            color: state.status === "idle" ? "#8C8377" : STATUS_LABEL_COLOR[state.status],
            background: state.status === "idle"
              ? "rgba(255,255,255,0.04)"
              : state.status === "running"
              ? "rgba(232,183,105,0.12)"
              : state.status === "success"
              ? "rgba(52,211,153,0.1)"
              : "rgba(248,113,113,0.1)",
            border: `1px solid ${
              state.status === "idle"
                ? "rgba(255,255,255,0.07)"
                : state.status === "running"
                ? "rgba(232,183,105,0.25)"
                : state.status === "success"
                ? "rgba(52,211,153,0.2)"
                : "rgba(248,113,113,0.2)"
            }`,
          }}
        >
          {index + 1}
        </div>

        {/* Status icon */}
        <div style={{ flexShrink: 0 }}>{STATUS_ICON[state.status]}</div>

        {/* Labels */}
        <div style={{ flex: 1, minWidth: 0 }}>
          <div style={{ fontSize: 13, fontWeight: 500, color: state.status === "idle" ? "#8C8377" : "#F0EAE1" }}>
            {meta.label}
          </div>
          {state.status === "success" && state.summary ? (
            <div style={{ fontSize: 12, color: "#8C8377", marginTop: 2 }}>{state.summary}</div>
          ) : (
            <div style={{ fontSize: 12, color: "rgba(140,131,119,0.6)", marginTop: 2 }}>{meta.description}</div>
          )}
        </div>

        {/* Duration */}
        {state.status === "success" && (
          <div style={{ display: "flex", alignItems: "center", gap: 4, flexShrink: 0 }}>
            <Clock size={11} style={{ color: "#8C8377" }} />
            <span style={{ fontSize: 11, color: "#8C8377", fontFamily: "monospace" }}>
              {state.duration.toFixed(1)}s
            </span>
          </div>
        )}

        {/* Running spinner label */}
        {state.status === "running" && (
          <span style={{ fontSize: 11, color: "#E8B769", fontFamily: "monospace" }}>Running…</span>
        )}

        {/* Expand chevron */}
        {canExpand && (
          <div style={{ color: "#8C8377", flexShrink: 0 }}>
            {isFocused ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
          </div>
        )}
      </div>

      {/* Expanded payload — only when focused */}
      <AnimatePresence>
        {isFocused && canExpand && (
          <motion.div
            key="payload"
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: "auto", opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.2 }}
            style={{ overflow: "hidden" }}
          >
            <div
              style={{
                borderTop: "1px solid rgba(255,255,255,0.06)",
                padding: "16px 18px",
                display: "flex",
                flexDirection: "column",
                gap: 10,
              }}
            >
              {/* Provenance */}
              {Object.entries(state.provenance).length > 0 && (
                <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
                  {Object.entries(state.provenance).map(([k, v]) => (
                    <div
                      key={k}
                      style={{
                        display: "flex",
                        alignItems: "center",
                        gap: 5,
                        padding: "3px 8px",
                        borderRadius: 5,
                        background: "rgba(255,255,255,0.04)",
                        border: "1px solid rgba(255,255,255,0.07)",
                      }}
                    >
                      <Hash size={9} style={{ color: "#8C8377" }} />
                      <span style={{ fontSize: 10, color: "#8C8377" }}>{k}</span>
                      <span style={{ fontSize: 10, color: "#A9C4D1", fontFamily: "monospace" }}>
                        {String(v).slice(0, 32)}
                      </span>
                    </div>
                  ))}
                </div>
              )}

              {/* JSON output */}
              <div
                style={{
                  background: "#111009",
                  border: "1px solid rgba(255,255,255,0.07)",
                  borderRadius: 8,
                  padding: "12px 14px",
                  maxHeight: 300,
                  overflowY: "auto",
                }}
              >
                <pre style={{ fontSize: 11, color: "#8C8377", margin: 0, whiteSpace: "pre-wrap", wordBreak: "break-word", lineHeight: 1.6 }}>
                  {JSON.stringify(stageData, null, 2).slice(0, 4000)}
                  {JSON.stringify(stageData, null, 2).length > 4000 ? "\n… (truncated)" : ""}
                </pre>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
}
