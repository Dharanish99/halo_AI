"use client";

import { useState } from "react";
import { Plug, Search, CheckCircle2 } from "lucide-react";
import { useMCP, type MCPToolData } from "@/hooks/useMCP";
import { ToolCard } from "@/components/mcp/ToolCard";

export function MCPPage() {
  const { data: mcp, isLoading, isError } = useMCP();
  const [searchQuery, setSearchQuery] = useState<string>("");

  if (isLoading) {
    return (
      <div style={{ padding: 40, textAlign: "center", color: "#8C8377", fontSize: 14 }}>
        Connecting to Halo MCP Ecosystem server…
      </div>
    );
  }

  if (isError || !mcp) {
    return (
      <div style={{ padding: 40, textAlign: "center", color: "#f87171", fontSize: 14 }}>
        Failed to connect to MCP server. Ensure backend is running on port 8000.
      </div>
    );
  }

  const tools: MCPToolData[] = mcp.tools || [];
  const filteredTools = searchQuery.trim()
    ? tools.filter(
        (t: MCPToolData) =>
          t.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
          t.description.toLowerCase().includes(searchQuery.toLowerCase())
      )
    : tools;

  return (
    <div style={{ display: "flex", flexDirection: "column", height: "100%", overflow: "hidden" }}>

      {/* Top Banner */}
      <div
        style={{
          padding: "24px 32px 20px",
          borderBottom: "1px solid rgba(255,255,255,0.06)",
          background: "rgba(20,17,15,0.5)",
          display: "flex",
          flexDirection: "column",
          gap: 16,
          flexShrink: 0,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
          <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
            <div
              style={{
                width: 36,
                height: 36,
                borderRadius: 10,
                background: "linear-gradient(135deg, rgba(169,196,209,0.2), rgba(169,196,209,0.07))",
                border: "1px solid rgba(169,196,209,0.3)",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
              }}
            >
              <Plug size={16} color="#A9C4D1" />
            </div>
            <div>
              <h1 style={{ fontSize: 16, fontWeight: 700, color: "#F0EAE1", letterSpacing: "-0.01em", margin: 0 }}>
                MCP Platform & Tool Registry
              </h1>
              <p style={{ fontSize: 12, color: "#8C8377", marginTop: 2, margin: 0 }}>
                Model Context Protocol server interface exposing 10 validated engineering tools to IDEs & external agents.
              </p>
            </div>
          </div>

          {/* Metrics */}
          <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
            <div style={{ textAlign: "right" }}>
              <div style={{ fontSize: 16, fontWeight: 700, color: "#A9C4D1", fontFamily: "monospace" }}>{mcp.tools_registered_count}</div>
              <div style={{ fontSize: 10.5, color: "#8C8377" }}>tools registered</div>
            </div>
            <div style={{ width: 1, height: 24, background: "rgba(255,255,255,0.08)" }} />
            <div style={{ textAlign: "right" }}>
              <div style={{ fontSize: 16, fontWeight: 700, color: "#F0EAE1", fontFamily: "monospace" }}>{mcp.active_sessions_count}</div>
              <div style={{ fontSize: 10.5, color: "#8C8377" }}>active sessions</div>
            </div>
            <div style={{ width: 1, height: 24, background: "rgba(255,255,255,0.08)" }} />
            <div style={{ display: "flex", alignItems: "center", gap: 6, padding: "5px 12px", borderRadius: 20, background: "rgba(52,211,153,0.08)", border: "1px solid rgba(52,211,153,0.2)" }}>
              <div style={{ width: 6, height: 6, borderRadius: "50%", background: "#34d399", boxShadow: "0 0 6px rgba(52,211,153,0.6)" }} />
              <span style={{ fontSize: 12, color: "#34d399", fontWeight: 500 }}>
                {mcp.status} ({mcp.protocol_version})
              </span>
            </div>
          </div>
        </div>

        {/* Search */}
        <div style={{ position: "relative", width: 320 }}>
          <Search size={14} style={{ position: "absolute", left: 12, top: "50%", transform: "translateY(-50%)", color: "#8C8377" }} />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search MCP tools & capabilities…"
            style={{
              width: "100%",
              background: "#1A1612",
              border: "1px solid rgba(255,255,255,0.1)",
              borderRadius: 8,
              padding: "7px 12px 7px 34px",
              fontSize: 12,
              color: "#F0EAE1",
              outline: "none",
              fontFamily: "inherit",
            }}
          />
        </div>
      </div>

      {/* Main Tools Grid */}
      <div style={{ flex: 1, overflowY: "auto", padding: 32, display: "flex", flexDirection: "column", gap: 12 }}>
        <span style={{ fontSize: 10, fontWeight: 700, color: "rgba(140,131,119,0.6)", letterSpacing: "0.1em", textTransform: "uppercase" }}>
          Registered MCP Capabilities ({filteredTools.length})
        </span>

        {filteredTools.map((tool: MCPToolData, idx: number) => (
          <ToolCard key={tool.name} tool={tool} index={idx} />
        ))}
      </div>
    </div>
  );
}
