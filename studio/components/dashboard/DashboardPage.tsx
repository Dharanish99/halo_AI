"use client";

import { motion } from "framer-motion";
import {
  BrainCircuit,
  GitBranch,
  Cpu,
  FolderKanban,
  AlertTriangle,
  HardDrive,
} from "lucide-react";
import { useDashboard } from "@/hooks/useDashboard";
import { StatCard } from "./StatCard";
import { MCPStatusBadge } from "./MCPStatusBadge";
import { QuickActions } from "./QuickActions";
import { truncatePath } from "@/lib/utils";

export function DashboardPage() {
  const { data, isLoading, isError } = useDashboard();

  return (
    <div style={{ maxWidth: 1100, margin: "0 auto", padding: "40px 32px", display: "flex", flexDirection: "column", gap: 32 }}>

      {/* Page header */}
      <motion.div
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.25 }}
        style={{ display: "flex", flexDirection: "column", gap: 6 }}
      >
        <h1 style={{ fontSize: 22, fontWeight: 700, color: "#F0EAE1", letterSpacing: "-0.02em" }}>
          Dashboard
        </h1>
        <p style={{ fontSize: 13, color: "#8C8377" }}>
          Engineering platform status and memory overview.
        </p>
      </motion.div>

      {/* Offline warning */}
      {isError && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          style={{
            display: "flex",
            alignItems: "center",
            gap: 12,
            padding: "14px 18px",
            borderRadius: 12,
            background: "rgba(248,113,113,0.06)",
            border: "1px solid rgba(248,113,113,0.2)",
            color: "#f87171",
          }}
        >
          <AlertTriangle size={14} />
          <span style={{ fontSize: 13 }}>
            Cannot reach Halo API.{" "}
            <span style={{ color: "#8C8377" }}>
              Start the server:{" "}
              <code style={{ fontFamily: "monospace", fontSize: 12, background: "rgba(255,255,255,0.06)", padding: "2px 6px", borderRadius: 4 }}>
                uv run uvicorn app.api.server:app --reload
              </code>
            </span>
          </span>
        </motion.div>
      )}

      {/* Stat cards — 4 col grid */}
      <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 16 }}>
        <StatCard
          label="Projects"
          value={data?.total_projects ?? 0}
          description="In Engineering Memory"
          Icon={FolderKanban}
          variant="gold"
          loading={isLoading}
          index={0}
        />
        <StatCard
          label="Graph Nodes"
          value={data?.total_nodes ?? 0}
          description="Knowledge Graph"
          Icon={GitBranch}
          variant="corona"
          loading={isLoading}
          index={1}
        />
        <StatCard
          label="Patterns"
          value={data?.total_patterns ?? 0}
          description="Reusable architectures"
          Icon={Cpu}
          variant="default"
          loading={isLoading}
          index={2}
        />
        <StatCard
          label="Lessons"
          value={data?.total_lessons ?? 0}
          description="Lessons learned"
          Icon={BrainCircuit}
          variant="default"
          loading={isLoading}
          index={3}
        />
      </div>

      {/* MCP Platform status bar */}
      <MCPStatusBadge
        toolsRegistered={data?.mcp_tools_registered ?? 0}
        sessionsActive={data?.mcp_sessions_active ?? 0}
        loading={isLoading}
      />

      {/* Quick actions + storage info */}
      <div style={{ display: "grid", gridTemplateColumns: "1fr 320px", gap: 20 }}>
        <QuickActions />

        {/* Storage card */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.28, delay: 0.32 }}
          style={{
            background: "#1A1612",
            border: "1px solid rgba(255,255,255,0.07)",
            borderRadius: 14,
            padding: "20px 22px",
            display: "flex",
            flexDirection: "column",
            gap: 16,
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
            <div
              style={{
                width: 32,
                height: 32,
                borderRadius: 8,
                background: "rgba(255,255,255,0.05)",
                border: "1px solid rgba(255,255,255,0.09)",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                color: "#8C8377",
              }}
            >
              <HardDrive size={14} />
            </div>
            <span style={{ fontSize: 13, fontWeight: 500, color: "#F0EAE1" }}>Storage</span>
          </div>

          <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
            {[
              {
                label: "Status",
                value: isLoading ? "—" : data?.memory_storage_exists ? "Initialized" : "Empty",
                valueColor: data?.memory_storage_exists ? "#34d399" : "#8C8377",
              },
              {
                label: "Graph edges",
                value: isLoading ? "—" : String(data?.total_edges ?? 0),
                valueColor: "#F0EAE1",
              },
            ].map(({ label, value, valueColor }) => (
              <div key={label} style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <span style={{ fontSize: 12, color: "#8C8377" }}>{label}</span>
                <span style={{ fontSize: 12, color: valueColor, fontWeight: 500 }}>{value}</span>
              </div>
            ))}

            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: 8 }}>
              <span style={{ fontSize: 12, color: "#8C8377", flexShrink: 0 }}>Path</span>
              <span
                style={{
                  fontSize: 11,
                  color: "#8C8377",
                  fontFamily: "monospace",
                  textAlign: "right",
                  wordBreak: "break-all",
                }}
                title={data?.memory_storage_path}
              >
                {isLoading ? "—" : data?.memory_storage_path ? truncatePath(data.memory_storage_path, 3) : "—"}
              </span>
            </div>
          </div>
        </motion.div>
      </div>
    </div>
  );
}
