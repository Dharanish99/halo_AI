"use client";

import { motion } from "framer-motion";
import {
  CheckCircle2, XCircle, ShieldAlert, ArrowRight,
  GitBranch, Check, Layers, Cpu, Scale, FileText,
  AlertTriangle, ExternalLink, Activity
} from "lucide-react";
import type { ArchitectureDecisionRecord } from "@/types/halo";
import { MarkdownViewer } from "@/components/markdown/MarkdownViewer";

interface ADRDetailViewProps {
  adr: ArchitectureDecisionRecord;
}

export function ADRDetailView({ adr }: ADRDetailViewProps) {
  return (
    <motion.div
      key={adr.metadata.decision_id}
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.22 }}
      style={{
        display: "flex",
        flexDirection: "column",
        gap: 24,
        padding: "28px 32px",
        background: "#181410",
        borderRadius: 16,
        border: "1px solid rgba(255,255,255,0.08)",
      }}
    >
      {/* ── Top Header ────────────────────────────────────────────────────── */}
      <div style={{ display: "flex", flexDirection: "column", gap: 12, borderBottom: "1px solid rgba(255,255,255,0.07)", paddingBottom: 20 }}>
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: 12 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
            <span
              style={{
                fontSize: 12,
                fontWeight: 700,
                fontFamily: "monospace",
                color: "#E8B769",
                background: "rgba(232,183,105,0.12)",
                border: "1px solid rgba(232,183,105,0.3)",
                padding: "3px 10px",
                borderRadius: 6,
              }}
            >
              ADR-{String(adr.adr_number).padStart(3, "0")}
            </span>
            <span
              style={{
                fontSize: 11,
                fontWeight: 700,
                color: "#34d399",
                background: "rgba(52,211,153,0.1)",
                border: "1px solid rgba(52,211,153,0.25)",
                padding: "3px 10px",
                borderRadius: 6,
                letterSpacing: "0.04em",
              }}
            >
              {adr.status}
            </span>
            <span
              style={{
                fontSize: 11,
                fontWeight: 600,
                color: "#A9C4D1",
                background: "rgba(169,196,209,0.1)",
                border: "1px solid rgba(169,196,209,0.2)",
                padding: "3px 10px",
                borderRadius: 6,
              }}
            >
              {adr.category}
            </span>
          </div>

          <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
            <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
              <span style={{ fontSize: 11, color: "#8C8377" }}>Confidence</span>
              <span style={{ fontSize: 13, fontWeight: 700, fontFamily: "monospace", color: "#E8B769" }}>
                {Math.round(adr.confidence * 100)}%
              </span>
            </div>
            <div style={{ width: 1, height: 16, background: "rgba(255,255,255,0.1)" }} />
            <span style={{ fontSize: 11, color: "#8C8377", fontFamily: "monospace" }}>
              v{adr.metadata.decision_version}
            </span>
          </div>
        </div>

        <h2 style={{ fontSize: 20, fontWeight: 700, color: "#F0EAE1", lineHeight: 1.35, margin: 0, letterSpacing: "-0.01em" }}>
          {adr.title}
        </h2>

        {/* Intent & Constraints */}
        <div style={{ display: "flex", flexDirection: "column", gap: 8, marginTop: 4 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
            <span style={{ fontSize: 11.5, color: "#8C8377", fontWeight: 500 }}>Decision Intent:</span>
            <span style={{ fontSize: 12, fontWeight: 600, color: "#E8B769", background: "rgba(232,183,105,0.08)", padding: "2px 8px", borderRadius: 4, border: "1px solid rgba(232,183,105,0.15)" }}>
              {adr.decision_intent}
            </span>
          </div>

          {adr.constraints_satisfied && adr.constraints_satisfied.length > 0 && (
            <div style={{ display: "flex", alignItems: "flex-start", gap: 8 }}>
              <span style={{ fontSize: 11.5, color: "#8C8377", fontWeight: 500, paddingTop: 2 }}>Constraints Met:</span>
              <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
                {adr.constraints_satisfied.map((c, i) => (
                  <span
                    key={i}
                    style={{
                      fontSize: 11,
                      color: "#A9C4D1",
                      background: "rgba(169,196,209,0.07)",
                      border: "1px solid rgba(169,196,209,0.18)",
                      padding: "2px 8px",
                      borderRadius: 4,
                    }}
                  >
                    ✓ {c}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* ── Context & Decision Statement ──────────────────────────────────── */}
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16 }}>
        <div
          style={{
            padding: 20,
            borderRadius: 12,
            background: "#1A1612",
            border: "1px solid rgba(255,255,255,0.07)",
            display: "flex",
            flexDirection: "column",
            gap: 8,
          }}
        >
          <div style={{ fontSize: 11, fontWeight: 700, color: "#8C8377", letterSpacing: "0.08em", textTransform: "uppercase" }}>
            Context & Problem Driver
          </div>
          <MarkdownViewer content={adr.context} allowModeSwitching={false} />
        </div>

        <div
          style={{
            padding: 20,
            borderRadius: 12,
            background: "linear-gradient(135deg, rgba(232,183,105,0.07) 0%, rgba(232,183,105,0.02) 100%)",
            border: "1px solid rgba(232,183,105,0.2)",
            display: "flex",
            flexDirection: "column",
            gap: 8,
          }}
        >
          <div style={{ fontSize: 11, fontWeight: 700, color: "#E8B769", letterSpacing: "0.08em", textTransform: "uppercase" }}>
            Decision Statement
          </div>
          <MarkdownViewer content={adr.decision} allowModeSwitching={false} />
        </div>
      </div>

      {/* Rationale */}
      <div
        style={{
          padding: 20,
          borderRadius: 12,
          background: "#1A1612",
          border: "1px solid rgba(255,255,255,0.07)",
          display: "flex",
          flexDirection: "column",
          gap: 8,
        }}
      >
        <div style={{ fontSize: 11, fontWeight: 700, color: "#8C8377", letterSpacing: "0.08em", textTransform: "uppercase" }}>
          Architectural Rationale
        </div>
        <MarkdownViewer content={adr.rationale} allowModeSwitching={false} />
      </div>

      {/* ── Alternatives Evaluated ────────────────────────────────────────── */}
      <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
          <span style={{ fontSize: 11, fontWeight: 700, color: "#8C8377", letterSpacing: "0.08em", textTransform: "uppercase" }}>
            Evaluated Alternatives ({adr.alternatives_considered.length})
          </span>
          <span style={{ fontSize: 11, color: "#8C8377" }}>
            Selected: <span style={{ color: "#34d399", fontWeight: 600 }}>{adr.selected_alternative}</span>
          </span>
        </div>

        <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
          {adr.alternatives_considered.map((alt, idx) => {
            const isSelectedAlt = alt.title === adr.selected_alternative;
            return (
              <div
                key={idx}
                style={{
                  padding: 20,
                  borderRadius: 12,
                  background: isSelectedAlt ? "rgba(52,211,153,0.03)" : "#1A1612",
                  border: isSelectedAlt ? "1px solid rgba(52,211,153,0.25)" : "1px solid rgba(255,255,255,0.07)",
                  display: "flex",
                  flexDirection: "column",
                  gap: 12,
                }}
              >
                <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 12 }}>
                  <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                    {isSelectedAlt ? (
                      <CheckCircle2 size={16} color="#34d399" />
                    ) : (
                      <XCircle size={16} color="#8C8377" />
                    )}
                    <span style={{ fontSize: 14, fontWeight: 600, color: isSelectedAlt ? "#F0EAE1" : "#8C8377" }}>
                      {alt.title}
                    </span>
                    {isSelectedAlt && (
                      <span style={{ fontSize: 10, fontWeight: 700, color: "#34d399", background: "rgba(52,211,153,0.12)", padding: "2px 7px", borderRadius: 4 }}>
                        SELECTED
                      </span>
                    )}
                  </div>

                  {/* Suitability score bar */}
                  <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                    <span style={{ fontSize: 11, color: "#8C8377" }}>Suitability</span>
                    <div style={{ width: 80, height: 5, background: "rgba(255,255,255,0.08)", borderRadius: 3, overflow: "hidden" }}>
                      <div
                        style={{
                          width: `${Math.round(alt.suitability_score * 100)}%`,
                          height: "100%",
                          background: isSelectedAlt ? "#34d399" : "#8C8377",
                          borderRadius: 3,
                        }}
                      />
                    </div>
                    <span style={{ fontSize: 11, fontWeight: 700, fontFamily: "monospace", color: isSelectedAlt ? "#34d399" : "#8C8377" }}>
                      {Math.round(alt.suitability_score * 100)}%
                    </span>
                  </div>
                </div>

                <p style={{ fontSize: 12.5, color: "#8C8377", margin: 0 }}>
                  {alt.description}
                </p>

                {/* Pros & Cons */}
                <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12, marginTop: 4 }}>
                  {alt.pros.length > 0 && (
                    <div style={{ display: "flex", flexDirection: "column", gap: 4 }}>
                      <span style={{ fontSize: 10.5, fontWeight: 700, color: "#34d399" }}>PROS</span>
                      {alt.pros.map((p, i) => (
                        <span key={i} style={{ fontSize: 11.5, color: "rgba(240,234,225,0.8)" }}>+ {p}</span>
                      ))}
                    </div>
                  )}

                  {alt.cons.length > 0 && (
                    <div style={{ display: "flex", flexDirection: "column", gap: 4 }}>
                      <span style={{ fontSize: 10.5, fontWeight: 700, color: "#f87171" }}>CONS</span>
                      {alt.cons.map((c, i) => (
                        <span key={i} style={{ fontSize: 11.5, color: "rgba(240,234,225,0.8)" }}>- {c}</span>
                      ))}
                    </div>
                  )}
                </div>

                {alt.reason_for_rejection && (
                  <div style={{ marginTop: 4, padding: "8px 12px", borderRadius: 6, background: "rgba(248,113,113,0.06)", border: "1px solid rgba(248,113,113,0.15)", fontSize: 11.5, color: "#f87171" }}>
                    <strong>Rejection Rationale:</strong> {alt.reason_for_rejection}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>

      {/* ── Trade-off Analysis Matrix ─────────────────────────────────────── */}
      <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
        <span style={{ fontSize: 11, fontWeight: 700, color: "#8C8377", letterSpacing: "0.08em", textTransform: "uppercase" }}>
          Trade-off & Quality Impact Matrix
        </span>

        <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 12 }}>
          {[
            { label: "Complexity", value: adr.tradeoffs.complexity_impact, color: "#E8B769" },
            { label: "Maintainability", value: adr.tradeoffs.maintainability_impact, color: "#34d399" },
            { label: "Scalability", value: adr.tradeoffs.scalability_impact, color: "#A9C4D1" },
            { label: "Operational", value: adr.tradeoffs.operational_impact, color: "#8C8377" },
          ].map(({ label, value, color }) => (
            <div
              key={label}
              style={{
                padding: "12px 14px",
                borderRadius: 10,
                background: "#1A1612",
                border: "1px solid rgba(255,255,255,0.07)",
                display: "flex",
                flexDirection: "column",
                gap: 4,
              }}
            >
              <span style={{ fontSize: 11, color: "#8C8377" }}>{label}</span>
              <span style={{ fontSize: 13, fontWeight: 600, color }}>{value}</span>
            </div>
          ))}
        </div>
      </div>
    </motion.div>
  );
}
