"use client";

import { motion } from "framer-motion";
import { FileText, Layers, Hash, CheckCircle2 } from "lucide-react";
import type { BlueprintSection } from "@/types/halo";
import { MarkdownViewer } from "@/components/markdown/MarkdownViewer";

interface BlueprintSectionViewerProps {
  section: BlueprintSection;
  index: number;
}

export function BlueprintSectionViewer({ section, index }: BlueprintSectionViewerProps) {
  return (
    <motion.section
      id={`section-${index}`}
      initial={{ opacity: 0, y: 14 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.22, delay: index * 0.05 }}
      style={{
        padding: "28px 32px",
        background: "#181410",
        borderRadius: 16,
        border: "1px solid rgba(255,255,255,0.08)",
        display: "flex",
        flexDirection: "column",
        gap: 16,
      }}
    >
      {/* Section Header */}
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: 12, borderBottom: "1px solid rgba(255,255,255,0.06)", paddingBottom: 16 }}>
        <h2 style={{ fontSize: 18, fontWeight: 700, color: "#F0EAE1", margin: 0, letterSpacing: "-0.01em" }}>
          {section.title}
        </h2>

        <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
          {/* Source artifacts */}
          <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
            <Layers size={12} color="#8C8377" />
            <span style={{ fontSize: 11, color: "#8C8377" }}>Derived from:</span>
            {section.source_artifacts.map((art, i) => (
              <span
                key={i}
                style={{
                  fontSize: 10.5,
                  color: "#A9C4D1",
                  background: "rgba(169,196,209,0.08)",
                  border: "1px solid rgba(169,196,209,0.2)",
                  padding: "2px 7px",
                  borderRadius: 4,
                }}
              >
                {art}
              </span>
            ))}
          </div>

          <div style={{ width: 1, height: 16, background: "rgba(255,255,255,0.1)" }} />

          <div style={{ display: "flex", alignItems: "center", gap: 5 }}>
            <span style={{ fontSize: 11, color: "#8C8377" }}>Confidence</span>
            <span style={{ fontSize: 12, fontWeight: 700, fontFamily: "monospace", color: "#E8B769" }}>
              {Math.round(section.confidence * 100)}%
            </span>
          </div>
        </div>
      </div>

      {/* Native Markdown Section Content */}
      <MarkdownViewer content={section.content} />

      {/* Traceability links */}
      {section.traceability && section.traceability.length > 0 && (
        <div style={{ display: "flex", alignItems: "center", gap: 8, borderTop: "1px solid rgba(255,255,255,0.05)", paddingTop: 14 }}>
          <Hash size={12} color="#8C8377" />
          <span style={{ fontSize: 11, color: "#8C8377", fontWeight: 500 }}>Traceability:</span>
          <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
            {section.traceability.map((t, i) => (
              <span
                key={i}
                style={{
                  fontSize: 11,
                  fontFamily: "monospace",
                  color: "#E8B769",
                  background: "rgba(232,183,105,0.08)",
                  border: "1px solid rgba(232,183,105,0.2)",
                  padding: "2px 7px",
                  borderRadius: 4,
                }}
              >
                {t}
              </span>
            ))}
          </div>
        </div>
      )}
    </motion.section>
  );
}
