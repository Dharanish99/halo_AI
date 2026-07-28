"use client";

import { motion } from "framer-motion";
import { formatCount } from "@/lib/utils";
import type { LucideIcon } from "lucide-react";

interface StatCardProps {
  label: string;
  value: number | string;
  description?: string;
  Icon: LucideIcon;
  variant?: "gold" | "corona" | "default";
  loading?: boolean;
  index?: number;
}

const VARIANTS = {
  gold: {
    iconBg: "rgba(232,183,105,0.12)",
    iconBorder: "rgba(232,183,105,0.3)",
    iconColor: "#E8B769",
    valuColor: "#E8B769",
    glow: "radial-gradient(ellipse 60% 40% at 50% 0%, rgba(232,183,105,0.08) 0%, transparent 70%)",
    border: "rgba(232,183,105,0.18)",
  },
  corona: {
    iconBg: "rgba(169,196,209,0.12)",
    iconBorder: "rgba(169,196,209,0.3)",
    iconColor: "#A9C4D1",
    valuColor: "#A9C4D1",
    glow: "radial-gradient(ellipse 60% 40% at 50% 0%, rgba(169,196,209,0.06) 0%, transparent 70%)",
    border: "rgba(169,196,209,0.15)",
  },
  default: {
    iconBg: "rgba(255,255,255,0.06)",
    iconBorder: "rgba(255,255,255,0.1)",
    iconColor: "#8C8377",
    valuColor: "#F0EAE1",
    glow: "none",
    border: "rgba(255,255,255,0.07)",
  },
};

export function StatCard({
  label,
  value,
  description,
  Icon,
  variant = "default",
  loading = false,
  index = 0,
}: StatCardProps) {
  const v = VARIANTS[variant];

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3, delay: index * 0.07, ease: [0.4, 0, 0.2, 1] }}
      whileHover={{ y: -2, transition: { duration: 0.15 } }}
      className="relative flex flex-col overflow-hidden cursor-default"
      style={{
        background: "#1A1612",
        border: `1px solid ${v.border}`,
        borderRadius: 14,
        padding: "24px 24px 20px",
      }}
    >
      {/* Top glow accent */}
      {v.glow !== "none" && (
        <div className="absolute inset-0 pointer-events-none" style={{ background: v.glow }} />
      )}

      {/* Icon */}
      <div
        className="flex items-center justify-center flex-shrink-0 mb-5"
        style={{
          width: 38,
          height: 38,
          borderRadius: 10,
          background: v.iconBg,
          border: `1px solid ${v.iconBorder}`,
          color: v.iconColor,
        }}
      >
        <Icon size={16} />
      </div>

      {/* Value */}
      {loading ? (
        <div className="mb-3" style={{ height: 48, width: 80, borderRadius: 8, background: "rgba(255,255,255,0.05)" }} />
      ) : (
        <div
          className="mb-3 tabular-nums"
          style={{
            fontSize: 42,
            fontWeight: 700,
            color: v.valuColor,
            lineHeight: 1,
            letterSpacing: "-0.04em",
          }}
        >
          {typeof value === "number" ? formatCount(value) : value}
        </div>
      )}

      {/* Labels */}
      <div className="flex flex-col gap-0.5">
        <span style={{ fontSize: 13, color: "#F0EAE1", fontWeight: 500 }}>{label}</span>
        {description && (
          <span style={{ fontSize: 12, color: "#8C8377" }}>{description}</span>
        )}
      </div>
    </motion.div>
  );
}
