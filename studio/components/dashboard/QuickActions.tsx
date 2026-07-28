"use client";

import Link from "next/link";
import { motion } from "framer-motion";
import { FlaskConical, BrainCircuit, GitBranch, ArrowUpRight } from "lucide-react";

const ACTIONS = [
  {
    id: "pipeline",
    label: "Start Engineering Pipeline",
    description: "Analyze a project idea and generate the full architecture stack.",
    href: "/pipeline",
    Icon: FlaskConical,
    accent: "#E8B769",
    accentBg: "rgba(232,183,105,0.08)",
    accentBorder: "rgba(232,183,105,0.2)",
  },
  {
    id: "memory",
    label: "Browse Engineering Memory",
    description: "Explore stored projects, architectural patterns, and lessons learned.",
    href: "/memory",
    Icon: BrainCircuit,
    accent: "#A9C4D1",
    accentBg: "rgba(169,196,209,0.08)",
    accentBorder: "rgba(169,196,209,0.18)",
  },
  {
    id: "decisions",
    label: "View Architecture Decisions",
    description: "Review ADRs with full traceability, priorities, and constraints.",
    href: "/decisions",
    Icon: GitBranch,
    accent: "#8C8377",
    accentBg: "rgba(140,131,119,0.08)",
    accentBorder: "rgba(140,131,119,0.18)",
  },
];

export function QuickActions() {
  return (
    <div className="flex flex-col gap-3">
      <div className="flex items-center gap-2 mb-1">
        <span style={{ fontSize: 11, fontWeight: 600, color: "#8C8377", letterSpacing: "0.1em", textTransform: "uppercase" }}>
          Quick Actions
        </span>
      </div>

      {ACTIONS.map(({ id, label, description, href, Icon, accent, accentBg, accentBorder }, i) => (
        <Link key={id} href={href}>
          <motion.div
            initial={{ opacity: 0, x: -12 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.25, delay: 0.12 + i * 0.07 }}
            className="group relative flex items-center gap-4 cursor-pointer overflow-hidden"
            style={{
              background: "#1A1612",
              border: "1px solid rgba(255,255,255,0.07)",
              borderRadius: 12,
              padding: "16px 20px",
              transition: "border-color 0.16s, background 0.16s",
            }}
            whileHover={{ y: -1 }}
            onMouseEnter={(e) => {
              (e.currentTarget as HTMLElement).style.borderColor = accentBorder;
              (e.currentTarget as HTMLElement).style.background = accentBg;
            }}
            onMouseLeave={(e) => {
              (e.currentTarget as HTMLElement).style.borderColor = "rgba(255,255,255,0.07)";
              (e.currentTarget as HTMLElement).style.background = "#1A1612";
            }}
          >
            <div
              className="flex items-center justify-center flex-shrink-0"
              style={{
                width: 36,
                height: 36,
                borderRadius: 9,
                background: accentBg,
                border: `1px solid ${accentBorder}`,
                color: accent,
              }}
            >
              <Icon size={15} />
            </div>

            <div className="flex-1 min-w-0">
              <div style={{ fontSize: 13, fontWeight: 500, color: "#F0EAE1" }}>{label}</div>
              <div style={{ fontSize: 12, color: "#8C8377", marginTop: 2 }}>{description}</div>
            </div>

            <ArrowUpRight
              size={14}
              style={{ color: "#8C8377", flexShrink: 0, opacity: 0.5, transition: "opacity 0.12s" }}
              className="group-hover:opacity-100"
            />
          </motion.div>
        </Link>
      ))}
    </div>
  );
}
