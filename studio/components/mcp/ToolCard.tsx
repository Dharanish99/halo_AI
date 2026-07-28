"use client";

import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Plug, Code2, ChevronDown, ChevronUp, CheckCircle2 } from "lucide-react";
import type { MCPToolData } from "@/hooks/useMCP";

interface ToolCardProps {
  tool: MCPToolData;
  index: number;
}

export function ToolCard({ tool, index }: ToolCardProps) {
  const [isExpanded, setIsExpanded] = useState<boolean>(false);

  return (
    <motion.div
      layout
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.2, delay: index * 0.04 }}
      style={{
        borderRadius: 12,
        background: "#181410",
        border: "1px solid rgba(255,255,255,0.07)",
        overflow: "hidden",
      }}
    >
      <div
        onClick={() => setIsExpanded(!isExpanded)}
        style={{
          padding: "16px 20px",
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          cursor: "pointer",
          gap: 12,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
          <div
            style={{
              width: 32,
              height: 32,
              borderRadius: 8,
              background: "rgba(169,196,209,0.1)",
              border: "1px solid rgba(169,196,209,0.2)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              color: "#A9C4D1",
              flexShrink: 0,
            }}
          >
            <Plug size={15} />
          </div>

          <div>
            <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
              <span style={{ fontSize: 13.5, fontWeight: 700, fontFamily: "monospace", color: "#F0EAE1" }}>
                {tool.name}
              </span>
              <span style={{ fontSize: 10, fontWeight: 600, color: "#34d399", background: "rgba(52,211,153,0.1)", padding: "1px 6px", borderRadius: 4 }}>
                MCP TOOL
              </span>
            </div>
            <p style={{ fontSize: 12, color: "#8C8377", marginTop: 2, margin: 0 }}>
              {tool.description}
            </p>
          </div>
        </div>

        <div style={{ color: "#8C8377" }}>
          {isExpanded ? <ChevronUp size={15} /> : <ChevronDown size={15} />}
        </div>
      </div>

      <AnimatePresence>
        {isExpanded && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: "auto", opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            style={{ overflow: "hidden" }}
          >
            <div
              style={{
                borderTop: "1px solid rgba(255,255,255,0.06)",
                padding: 16,
                background: "#111009",
                display: "flex",
                flexDirection: "column",
                gap: 8,
              }}
            >
              <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
                <Code2 size={12} color="#E8B769" />
                <span style={{ fontSize: 11, fontWeight: 600, color: "#E8B769", letterSpacing: "0.05em", textTransform: "uppercase" }}>
                  Input JSON Schema
                </span>
              </div>

              <pre
                style={{
                  fontSize: 11,
                  fontFamily: "monospace",
                  color: "#8C8377",
                  margin: 0,
                  whiteSpace: "pre-wrap",
                  lineHeight: 1.5,
                }}
              >
                {JSON.stringify(tool.input_schema, null, 2)}
              </pre>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
}
