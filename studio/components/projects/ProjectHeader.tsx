"use client";

import { motion } from "framer-motion";
import { FolderGit2, CheckCircle2, AlertTriangle, Layers, Brain, RefreshCw, ChevronRight } from "lucide-react";
import type { Project } from "@/hooks/useProjects";

interface ProjectHeaderProps {
  project: Project;
  activeTab?: string;
  onTabChange?: (tab: string) => void;
}

const TABS = [
  { id: "overview", label: "Overview" },
  { id: "pipeline", label: "Pipeline" },
  { id: "decisions", label: "Decisions" },
  { id: "technology", label: "Technology" },
  { id: "blueprint", label: "Blueprint" },
  { id: "reflection", label: "Reflection" },
  { id: "iterations", label: "Iterations" },
];

export function ProjectHeader({ project, activeTab = "overview", onTabChange }: ProjectHeaderProps) {
  return (
    <div
      style={{
        borderBottom: "1px solid rgba(255,255,255,0.06)",
        background: "rgba(20,17,15,0.7)",
        display: "flex",
        flexDirection: "column",
        gap: 16,
        padding: "20px 32px 0",
        flexShrink: 0,
      }}
    >
      {/* ── Breadcrumb & Title Row ─────────────────────────────────────────── */}
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: 16 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
          <div
            style={{
              width: 40,
              height: 40,
              borderRadius: 10,
              background: "linear-gradient(135deg, rgba(232,183,105,0.2), rgba(232,183,105,0.06))",
              border: "1px solid rgba(232,183,105,0.3)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              color: "#E8B769",
            }}
          >
            <FolderGit2 size={18} />
          </div>

          <div>
            <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
              <span style={{ fontSize: 11, color: "#8C8377", fontWeight: 500 }}>Projects</span>
              <ChevronRight size={12} color="#8C8377" />
              <span style={{ fontSize: 11, color: "#E8B769", fontWeight: 600 }}>{project.domain}</span>
            </div>
            <h1 style={{ fontSize: 18, fontWeight: 700, color: "#F0EAE1", letterSpacing: "-0.01em", margin: "2px 0 0" }}>
              {project.name}
            </h1>
          </div>
        </div>

        {/* ── Persistent Metadata Badges ───────────────────────────────────── */}
        <div style={{ display: "flex", alignItems: "center", gap: 16, flexWrap: "wrap" }}>
          {/* Pipeline Status */}
          <div style={{ display: "flex", flexDirection: "column", alignItems: "flex-end" }}>
            <span style={{ fontSize: 10, color: "#8C8377", textTransform: "uppercase", letterSpacing: "0.06em" }}>Pipeline Status</span>
            <div style={{ display: "flex", alignItems: "center", gap: 6, marginTop: 2 }}>
              <CheckCircle2 size={13} color="#34d399" />
              <span style={{ fontSize: 12, fontWeight: 600, color: "#34d399" }}>
                {project.status.replace("_", " ")}
              </span>
            </div>
          </div>

          <div style={{ width: 1, height: 24, background: "rgba(255,255,255,0.08)" }} />

          {/* Current Iteration */}
          <div style={{ display: "flex", flexDirection: "column", alignItems: "flex-end" }}>
            <span style={{ fontSize: 10, color: "#8C8377", textTransform: "uppercase", letterSpacing: "0.06em" }}>Iteration</span>
            <span style={{ fontSize: 12, fontWeight: 700, color: "#E8B769", fontFamily: "monospace", marginTop: 2 }}>
              Iteration {project.current_iteration_number}
            </span>
          </div>

          <div style={{ width: 1, height: 24, background: "rgba(255,255,255,0.08)" }} />

          {/* Generated Artifacts */}
          <div style={{ display: "flex", flexDirection: "column", alignItems: "flex-end" }}>
            <span style={{ fontSize: 10, color: "#8C8377", textTransform: "uppercase", letterSpacing: "0.06em" }}>Artifacts</span>
            <span style={{ fontSize: 12, fontWeight: 700, color: "#F0EAE1", fontFamily: "monospace", marginTop: 2 }}>
              {project.artifacts_count} Generated
            </span>
          </div>

          <div style={{ width: 1, height: 24, background: "rgba(255,255,255,0.08)" }} />

          {/* Reflection Score */}
          <div style={{ display: "flex", flexDirection: "column", alignItems: "flex-end" }}>
            <span style={{ fontSize: 10, color: "#8C8377", textTransform: "uppercase", letterSpacing: "0.06em" }}>Reflection</span>
            <span style={{ fontSize: 12, fontWeight: 700, color: "#34d399", fontFamily: "monospace", marginTop: 2 }}>
              {project.reflection_score ? `${Math.round(project.reflection_score * 100)}% Quality` : "Pending"}
            </span>
          </div>
        </div>
      </div>

      {/* ── Sub-Navigation Tabs ───────────────────────────────────────────── */}
      <div style={{ display: "flex", gap: 4, marginTop: 8 }}>
        {TABS.map((tab) => {
          const isActive = activeTab === tab.id;
          return (
            <button
              key={tab.id}
              onClick={() => onTabChange?.(tab.id)}
              style={{
                padding: "8px 16px",
                border: "none",
                background: "transparent",
                color: isActive ? "#E8B769" : "#8C8377",
                fontSize: 12.5,
                fontWeight: isActive ? 600 : 400,
                cursor: "pointer",
                position: "relative",
                transition: "color 0.12s",
              }}
            >
              {tab.label}
              {isActive && (
                <motion.div
                  layoutId="project-tab-indicator"
                  style={{
                    position: "absolute",
                    bottom: 0,
                    left: 0,
                    right: 0,
                    height: 2,
                    background: "#E8B769",
                    borderRadius: "2px 2px 0 0",
                    boxShadow: "0 -2px 8px rgba(232,183,105,0.5)",
                  }}
                />
              )}
            </button>
          );
        })}
      </div>
    </div>
  );
}
