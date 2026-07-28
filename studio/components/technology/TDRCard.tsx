"use client";

import { motion } from "framer-motion";
import { Cpu, Database, Server, MessageSquare, Activity, Layout, Layers, ShieldCheck, CheckCircle2 } from "lucide-react";
import type { TechnologyDecisionRecord, TechPriority, TechCategory } from "@/types/halo";

interface TDRCardProps {
  tdr: TechnologyDecisionRecord;
  isSelected: boolean;
  onSelect: () => void;
}

const PRIORITY_STYLE: Record<TechPriority, { label: string; color: string; bg: string; border: string }> = {
  CRITICAL: { label: "CRITICAL", color: "#f87171", bg: "rgba(248,113,113,0.1)", border: "rgba(248,113,113,0.25)" },
  HIGH:     { label: "HIGH",     color: "#E8B769", bg: "rgba(232,183,105,0.1)", border: "rgba(232,183,105,0.25)" },
  MEDIUM:   { label: "MEDIUM",   color: "#A9C4D1", bg: "rgba(169,196,209,0.1)", border: "rgba(169,196,209,0.25)" },
  LOW:      { label: "LOW",      color: "#8C8377", bg: "rgba(140,131,119,0.1)", border: "rgba(140,131,119,0.25)" },
};

const CATEGORY_ICON: Record<string, React.FC<{ size?: number; color?: string }>> = {
  BACKEND: Server,
  FRONTEND: Layout,
  DATABASE: Database,
  CACHE: ZapIcon,
  MESSAGE_BROKER: MessageSquare,
  OBSERVABILITY: Activity,
};

function ZapIcon({ size = 12, color = "#8C8377" }: { size?: number; color?: string }) {
  return <Cpu size={size} color={color} />;
}

export function TDRCard({ tdr, isSelected, onSelect }: TDRCardProps) {
  const pri = PRIORITY_STYLE[tdr.priority] || PRIORITY_STYLE.HIGH;
  const CategoryIcon = CATEGORY_ICON[tdr.category] || Layers;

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
      {/* Active indicator */}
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
            TDR-{String(tdr.tdr_number).padStart(3, "0")}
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
            <span>{tdr.category}</span>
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

      {/* Technology Name & Version Strategy */}
      <div>
        <h3
          style={{
            fontSize: 15,
            fontWeight: 700,
            color: "#F0EAE1",
            lineHeight: 1.3,
            margin: 0,
            display: "flex",
            alignItems: "center",
            gap: 8,
          }}
        >
          {tdr.recommendation.recommended_name}
        </h3>
        <p style={{ fontSize: 11.5, color: "#A9C4D1", marginTop: 4, margin: 0, fontFamily: "monospace" }}>
          Strategy: {tdr.recommendation.version_strategy}
        </p>
      </div>

      {/* Rationale Snippet */}
      <p
        style={{
          fontSize: 12,
          color: "#8C8377",
          lineHeight: 1.5,
          margin: 0,
          display: "-webkit-box",
          WebkitLineClamp: 2,
          WebkitBoxOrient: "vertical",
          overflow: "hidden",
        }}
      >
        {tdr.recommendation.rationale}
      </p>

      {/* Footer */}
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", borderTop: "1px solid rgba(255,255,255,0.05)", paddingTop: 10 }}>
        <span style={{ fontSize: 11, color: "rgba(240,234,225,0.7)" }}>
          {tdr.recommendation.profile.licensing}
        </span>

        <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
          <span style={{ fontSize: 10.5, color: "#8C8377" }}>Confidence</span>
          <span style={{ fontSize: 11, fontWeight: 700, fontFamily: "monospace", color: "#E8B769" }}>
            {Math.round(tdr.confidence * 100)}%
          </span>
        </div>
      </div>
    </motion.div>
  );
}
