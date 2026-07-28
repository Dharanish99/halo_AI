"use client";

import { motion } from "framer-motion";
import {
  CheckCircle2, XCircle, ExternalLink, ShieldCheck, Zap,
  Activity, Layers, AlertTriangle, ArrowRight, BookOpen, HardDrive
} from "lucide-react";
import type { TechnologyDecisionRecord } from "@/types/halo";
import { MarkdownViewer } from "@/components/markdown/MarkdownViewer";

interface TDRDetailViewProps {
  tdr: TechnologyDecisionRecord;
}

export function TDRDetailView({ tdr }: TDRDetailViewProps) {
  const rec = tdr.recommendation;
  const prof = rec.profile;
  const ev = tdr.selection_evidence;
  const ops = tdr.operational_assessment;

  return (
    <motion.div
      key={tdr.metadata.tdr_id}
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
              TDR-{String(tdr.tdr_number).padStart(3, "0")}
            </span>
            <span
              style={{
                fontSize: 11,
                fontWeight: 700,
                color: "#A9C4D1",
                background: "rgba(169,196,209,0.1)",
                border: "1px solid rgba(169,196,209,0.25)",
                padding: "3px 10px",
                borderRadius: 6,
              }}
            >
              {tdr.category}
            </span>
            <span
              style={{
                fontSize: 11,
                fontWeight: 600,
                color: "#34d399",
                background: "rgba(52,211,153,0.1)",
                border: "1px solid rgba(52,211,153,0.2)",
                padding: "3px 10px",
                borderRadius: 6,
              }}
            >
              RECOMMENDED
            </span>
          </div>

          <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
            <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
              <span style={{ fontSize: 11, color: "#8C8377" }}>Recommendation Confidence</span>
              <span style={{ fontSize: 13, fontWeight: 700, fontFamily: "monospace", color: "#E8B769" }}>
                {Math.round(tdr.confidence * 100)}%
              </span>
            </div>
            {prof.official_docs_url && (
              <a
                href={prof.official_docs_url}
                target="_blank"
                rel="noreferrer"
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: 5,
                  fontSize: 11.5,
                  color: "#A9C4D1",
                  textDecoration: "none",
                  background: "rgba(169,196,209,0.08)",
                  padding: "4px 10px",
                  borderRadius: 6,
                  border: "1px solid rgba(169,196,209,0.2)",
                }}
              >
                <BookOpen size={13} />
                <span>Docs</span>
                <ExternalLink size={11} />
              </a>
            )}
          </div>
        </div>

        <div>
          <h2 style={{ fontSize: 22, fontWeight: 700, color: "#F0EAE1", lineHeight: 1.3, margin: 0, letterSpacing: "-0.01em" }}>
            {rec.recommended_name}
          </h2>
          <div style={{ display: "flex", alignItems: "center", gap: 12, marginTop: 6, flexWrap: "wrap" }}>
            <span style={{ fontSize: 12, color: "#A9C4D1", fontFamily: "monospace" }}>
              Strategy: {rec.version_strategy}
            </span>
            <span style={{ fontSize: 12, color: "#8C8377" }}>•</span>
            <span style={{ fontSize: 12, color: "#8C8377" }}>{prof.licensing}</span>
            <span style={{ fontSize: 12, color: "#8C8377" }}>•</span>
            <span style={{ fontSize: 12, color: "#8C8377" }}>Maturity: {prof.maturity}</span>
          </div>
        </div>
      </div>

      {/* ── Recommendation Rationale ──────────────────────────────────────── */}
      <div
        style={{
          padding: 20,
          borderRadius: 12,
          background: "linear-gradient(135deg, rgba(232,183,105,0.08) 0%, rgba(232,183,105,0.02) 100%)",
          border: "1px solid rgba(232,183,105,0.25)",
          display: "flex",
          flexDirection: "column",
          gap: 8,
        }}
      >
        <div style={{ fontSize: 11, fontWeight: 700, color: "#E8B769", letterSpacing: "0.08em", textTransform: "uppercase" }}>
          Architectural Selection Rationale
        </div>
        <MarkdownViewer content={rec.rationale} allowModeSwitching={false} />
      </div>

      {/* ── Selection Evidence & Traceability ─────────────────────────────── */}
      <div
        style={{
          padding: 20,
          borderRadius: 12,
          background: "#1A1612",
          border: "1px solid rgba(255,255,255,0.07)",
          display: "flex",
          flexDirection: "column",
          gap: 12,
        }}
      >
        <div style={{ fontSize: 11, fontWeight: 700, color: "#8C8377", letterSpacing: "0.08em", textTransform: "uppercase" }}>
          Traceability Evidence
        </div>

        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16 }}>
          {ev.adr_refs && ev.adr_refs.length > 0 && (
            <div>
              <span style={{ fontSize: 11, color: "#8C8377", fontWeight: 500 }}>Originating ADRs:</span>
              <div style={{ display: "flex", flexWrap: "wrap", gap: 6, marginTop: 6 }}>
                {ev.adr_refs.map((adr, i) => (
                  <span key={i} style={{ fontSize: 11, color: "#E8B769", background: "rgba(232,183,105,0.1)", border: "1px solid rgba(232,183,105,0.2)", padding: "2px 8px", borderRadius: 4, fontFamily: "monospace" }}>
                    {adr}
                  </span>
                ))}
              </div>
            </div>
          )}

          {ev.quality_attributes_supported && ev.quality_attributes_supported.length > 0 && (
            <div>
              <span style={{ fontSize: 11, color: "#8C8377", fontWeight: 500 }}>Quality Attributes Supported:</span>
              <div style={{ display: "flex", flexWrap: "wrap", gap: 6, marginTop: 6 }}>
                {ev.quality_attributes_supported.map((qa, i) => (
                  <span key={i} style={{ fontSize: 11, color: "#34d399", background: "rgba(52,211,153,0.08)", border: "1px solid rgba(52,211,153,0.18)", padding: "2px 8px", borderRadius: 4 }}>
                    ✓ {qa}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* ── Evaluated Alternatives ────────────────────────────────────────── */}
      <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
          <span style={{ fontSize: 11, fontWeight: 700, color: "#8C8377", letterSpacing: "0.08em", textTransform: "uppercase" }}>
            Evaluated Technology Alternatives ({tdr.alternatives_considered.length})
          </span>
        </div>

        <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
          {tdr.alternatives_considered.map((alt, idx) => (
            <div
              key={idx}
              style={{
                padding: 20,
                borderRadius: 12,
                background: "#1A1612",
                border: "1px solid rgba(255,255,255,0.07)",
                display: "flex",
                flexDirection: "column",
                gap: 12,
              }}
            >
              <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 12 }}>
                <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                  <XCircle size={16} color="#8C8377" />
                  <span style={{ fontSize: 14, fontWeight: 600, color: "#8C8377" }}>
                    {alt.name} <span style={{ fontSize: 11, fontWeight: 400, fontFamily: "monospace", color: "#8C8377" }}>({alt.version_range})</span>
                  </span>
                </div>

                <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                  <span style={{ fontSize: 11, color: "#8C8377" }}>Suitability</span>
                  <div style={{ width: 80, height: 5, background: "rgba(255,255,255,0.08)", borderRadius: 3, overflow: "hidden" }}>
                    <div
                      style={{
                        width: `${Math.round(alt.suitability_score * 100)}%`,
                        height: "100%",
                        background: "#8C8377",
                        borderRadius: 3,
                      }}
                    />
                  </div>
                  <span style={{ fontSize: 11, fontWeight: 700, fontFamily: "monospace", color: "#8C8377" }}>
                    {Math.round(alt.suitability_score * 100)}%
                  </span>
                </div>
              </div>

              {/* Advantages & Disadvantages */}
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12, marginTop: 4 }}>
                {alt.advantages.length > 0 && (
                  <div style={{ display: "flex", flexDirection: "column", gap: 4 }}>
                    <span style={{ fontSize: 10.5, fontWeight: 700, color: "#34d399" }}>ADVANTAGES</span>
                    {alt.advantages.map((a, i) => (
                      <span key={i} style={{ fontSize: 11.5, color: "rgba(240,234,225,0.8)" }}>+ {a}</span>
                    ))}
                  </div>
                )}

                {alt.disadvantages.length > 0 && (
                  <div style={{ display: "flex", flexDirection: "column", gap: 4 }}>
                    <span style={{ fontSize: 10.5, fontWeight: 700, color: "#f87171" }}>DISADVANTAGES</span>
                    {alt.disadvantages.map((d, i) => (
                      <span key={i} style={{ fontSize: 11.5, color: "rgba(240,234,225,0.8)" }}>- {d}</span>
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
          ))}
        </div>
      </div>

      {/* ── Operational Assessment Dashboard ──────────────────────────────── */}
      <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
        <span style={{ fontSize: 11, fontWeight: 700, color: "#8C8377", letterSpacing: "0.08em", textTransform: "uppercase" }}>
          Operational Assessment & Metrics
        </span>

        <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 12 }}>
          {[
            { label: "Performance", value: ops.performance_rating, color: "#E8B769" },
            { label: "Scalability", value: ops.scalability_rating, color: "#34d399" },
            { label: "Observability", value: ops.observability_support, color: "#A9C4D1" },
            { label: "Security Posture", value: ops.security_posture, color: "#34d399" },
            { label: "Cost Impact", value: ops.cost_impact, color: "#F0EAE1" },
            { label: "Developer Experience", value: ops.developer_experience, color: "#E8B769" },
          ].map(({ label, value, color }) => (
            <div
              key={label}
              style={{
                padding: "14px 16px",
                borderRadius: 10,
                background: "#1A1612",
                border: "1px solid rgba(255,255,255,0.07)",
                display: "flex",
                flexDirection: "column",
                gap: 4,
              }}
            >
              <span style={{ fontSize: 11, color: "#8C8377" }}>{label}</span>
              <span style={{ fontSize: 12.5, fontWeight: 600, color }}>{value}</span>
            </div>
          ))}
        </div>
      </div>
    </motion.div>
  );
}
