"use client";

import { motion } from "framer-motion";
import { Plug, Zap } from "lucide-react";

interface MCPStatusBadgeProps {
  toolsRegistered: number;
  sessionsActive: number;
  loading?: boolean;
}

export function MCPStatusBadge({ toolsRegistered, sessionsActive, loading = false }: MCPStatusBadgeProps) {
  const isActive = toolsRegistered > 0;

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3, delay: 0.32 }}
      className="relative overflow-hidden flex items-center justify-between"
      style={{
        background: "linear-gradient(90deg, rgba(169,196,209,0.07) 0%, rgba(169,196,209,0.02) 100%)",
        border: "1px solid rgba(169,196,209,0.15)",
        borderRadius: 14,
        padding: "20px 24px",
      }}
    >
      {/* Left: icon + label */}
      <div className="flex items-center gap-4">
        <div
          className="flex items-center justify-center"
          style={{
            width: 42,
            height: 42,
            borderRadius: 11,
            background: "rgba(169,196,209,0.12)",
            border: "1px solid rgba(169,196,209,0.25)",
            color: "#A9C4D1",
            flexShrink: 0,
          }}
        >
          <Plug size={17} />
        </div>
        <div>
          <div style={{ fontSize: 14, fontWeight: 600, color: "#F0EAE1" }}>MCP Platform</div>
          <div style={{ fontSize: 12, color: "#8C8377", marginTop: 2 }}>Model Context Protocol — Transport Layer</div>
        </div>
      </div>

      {/* Right: stats + status */}
      <div className="flex items-center gap-8">
        <div className="text-center">
          {loading ? (
            <div style={{ height: 28, width: 32, borderRadius: 6, background: "rgba(255,255,255,0.05)" }} />
          ) : (
            <div style={{ fontSize: 26, fontWeight: 700, color: "#A9C4D1", lineHeight: 1, letterSpacing: "-0.03em" }}>
              {toolsRegistered}
            </div>
          )}
          <div style={{ fontSize: 11, color: "#8C8377", marginTop: 3 }}>tools registered</div>
        </div>

        <div className="text-center">
          {loading ? (
            <div style={{ height: 28, width: 32, borderRadius: 6, background: "rgba(255,255,255,0.05)" }} />
          ) : (
            <div style={{ fontSize: 26, fontWeight: 700, color: "#F0EAE1", lineHeight: 1, letterSpacing: "-0.03em" }}>
              {sessionsActive}
            </div>
          )}
          <div style={{ fontSize: 11, color: "#8C8377", marginTop: 3 }}>active sessions</div>
        </div>

        {/* Status badge */}
        <div
          className="flex items-center gap-2"
          style={{
            padding: "6px 12px",
            borderRadius: 20,
            background: isActive ? "rgba(52,211,153,0.1)" : "rgba(140,131,119,0.1)",
            border: `1px solid ${isActive ? "rgba(52,211,153,0.25)" : "rgba(140,131,119,0.2)"}`,
          }}
        >
          <div
            style={{
              width: 6,
              height: 6,
              borderRadius: "50%",
              background: isActive ? "#34d399" : "#8C8377",
              boxShadow: isActive ? "0 0 6px rgba(52,211,153,0.6)" : "none",
            }}
          />
          <span style={{ fontSize: 12, fontWeight: 500, color: isActive ? "#34d399" : "#8C8377" }}>
            {isActive ? "Ready" : "Idle"}
          </span>
        </div>
      </div>
    </motion.div>
  );
}
