"use client";

import { motion } from "framer-motion";
import { ShieldAlert, Zap, Layers, Lock, CheckCircle2, ArrowRight } from "lucide-react";
import type { ArchitectureDecisionRecord, DecisionPriority, DecisionCategory } from "@/types/halo";

interface ADRCardProps {
  adr: ArchitectureDecisionRecord;
  isSelected: boolean;
  onSelect: () => void;
}

const PRIORITY_STYLE: Record<DecisionPriority, { label: string; color: string; bg: string; border: string }> = {
  CRITICAL: { label: "CRITICAL", color: "#f87171", bg: "rgba(248,113,113,0.1)", border: "rgba(248,113,113,0.25)" },
  HIGH:     { label: "HIGH",     color: "#E8B769", bg: "rgba(232,183,105,0.1)", border: "rgba(232,183,105,0.25)" },
  MEDIUM:   { label: "MEDIUM",   color: "#A9C4D1", bg: "rgba(169,196,209,0.1)", border: "rgba(169,196,209,0.25)" },
  LOW:      { label: "LOW",      color: "#8C8377", bg: "rgba(140,131,119,0.1)", border: "rgba(140,131,119,0.25)" },
};

const CATEGORY_ICON: Record<string, React.FC<{ size?: number; color?: string }>> = {
  STRUCTURE: Layers,
  DATA: Zap,
  SECURITY: Lock,
  COMMUNICATION: ShieldAlert,
};

export function ADRCard({ adr, isSelected, onSelect }: ADRCardProps) {
  const pri = PRIORITY_STYLE[adr.priority] || PRIORITY_STYLE.HIGH;
  const CategoryIcon = CATEGORY_ICON[adr.category] || Layers;

  return (
    <motion.div
      whileHover={{ y: -1 }}
      onClick={onSelect}
      style={{
        padding: "16px 18px",
        borderRadius: 12,
        cursor: "pointer",
        background: isSelected
          ? "linear-gradient(135deg, rgba(232,183,105,0.08) 0%, rgba(232,183,105,0.02) 100%)"
          : "#1A1612",
        border: isSelected
          ? "1px solid rgba(232,183,105,0.3)"
          : "1px solid rgba(255,255,255,0.07)",
        boxShadow: isSelected ? "0 4px 20px rgba(0,0,0,0.4)" : "none",
        transition: "border-color 0.16s, background 0.16s, box-shadow 0.16s",
        display: "flex",
        flexDirection: "column",
        gap: 12,
        position: "relative",
      }}
    >
      {/* Active left indicator */}
      {isSelected && (
        <div
          style={{
            position: "absolute",
            left: 0,
            top: 16,
            bottom: 16,
            width: 3,
            borderRadius: "0 3px 3px 0",
            background: "#E8B769",
            boxShadow: "0 0 10px rgba(232,183,105,0.5)",
          }}
        />
      )}

      {/* Top Header */}
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 8 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
          <span
            style={{
              fontSize: 11,
              fontWeight: 700,
              fontFamily: "monospace",
              color: "#E8B769",
              background: "rgba(232,183,105,0.12)",
              border: "1px solid rgba(232,183,105,0.25)",
              padding: "2px 7px",
              borderRadius: 5,
            }}
          >
            ADR-{String(adr.adr_number).padStart(3, "0")}
          </span>

          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: 4,
              fontSize: 10.5,
              color: "#8C8377",
              background: "rgba(255,255,255,0.04)",
              padding: "2px 7px",
              borderRadius: 5,
              border: "1px solid rgba(255,255,255,0.07)",
            }}
          >
            <CategoryIcon size={11} color="#8C8377" />
            <span>{adr.category}</span>
          </div>
        </div>

        {/* Priority Badge */}
        <span
          style={{
            fontSize: 10,
            fontWeight: 700,
            color: pri.color,
            background: pri.bg,
            border: `1px solid ${pri.border}`,
            padding: "2px 7px",
            borderRadius: 5,
            letterSpacing: "0.02em",
          }}
        >
          {pri.label}
        </span>
      </div>

      {/* Title & Intent */}
      <div>
        <h3
          style={{
            fontSize: 13.5,
            fontWeight: 600,
            color: isSelected ? "#F0EAE1" : "#F0EAE1",
            lineHeight: 1.45,
            margin: 0,
            display: "-webkit-box",
            WebkitLineClamp: 2,
            WebkitBoxOrient: "vertical",
            overflow: "hidden",
          }}
        >
          {adr.title}
        </h3>
        <p style={{ fontSize: 11.5, color: "#8C8377", marginTop: 4, margin: 0 }}>
          Optimized for: <span style={{ color: "#A9C4D1" }}>{adr.decision_intent}</span>
        </p>
      </div>

      {/* Footer: Selected Alternative & Confidence */}
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", borderTop: "1px solid rgba(255,255,255,0.05)", paddingTop: 10 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 6, flex: 1, minWidth: 0 }}>
          <CheckCircle2 size={12} color="#34d399" />
          <span style={{ fontSize: 11, color: "rgba(240,234,225,0.8)", whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>
            {adr.selected_alternative}
          </span>
        </div>

        <div style={{ display: "flex", alignItems: "center", gap: 6, flexShrink: 0 }}>
          <span style={{ fontSize: 10.5, color: "#8C8377" }}>Confidence</span>
          <span style={{ fontSize: 11, fontWeight: 700, fontFamily: "monospace", color: "#E8B769" }}>
            {Math.round(adr.confidence * 100)}%
          </span>
        </div>
      </div>
    </motion.div>
  );
}
