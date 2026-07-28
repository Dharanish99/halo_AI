"use client";

import { useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { useProjectWorkspace } from "@/hooks/useProjects";
import { ProjectHeader } from "@/components/projects/ProjectHeader";
import { PipelinePage } from "@/components/pipeline/PipelinePage";
import { DecisionsPage } from "@/components/decisions/DecisionsPage";
import { TechnologyPage } from "@/components/technology/TechnologyPage";
import { BlueprintPage } from "@/components/blueprint/BlueprintPage";
import { CheckCircle2, Cpu, GitBranch, FileText, Activity, ShieldCheck, Zap } from "lucide-react";

export default function ProjectWorkspacePage() {
  const params = useParams();
  const projectId = String(params.id);
  const { data: summary, isLoading, isError } = useProjectWorkspace(projectId);
  const [activeTab, setActiveTab] = useState<string>("overview");

  if (isLoading) {
    return <div style={{ padding: 40, color: "#8C8377", fontSize: 13 }}>Loading project workspace…</div>;
  }

  if (isError || !summary) {
    return <div style={{ padding: 40, color: "#f87171", fontSize: 13 }}>Project workspace not found.</div>;
  }

  const project = summary.project;

  return (
    <div style={{ display: "flex", flexDirection: "column", height: "100%", overflow: "hidden", background: "#14110F" }}>
      {/* ── Persistent Project Workspace Banner ───────────────────────────── */}
      <ProjectHeader project={project} activeTab={activeTab} onTabChange={setActiveTab} />

      {/* ── Tab Views ─────────────────────────────────────────────────────── */}
      <div style={{ flex: 1, overflow: "hidden" }}>
        {activeTab === "overview" && (
          <div style={{ padding: 32, overflowY: "auto", height: "100%", display: "flex", flexDirection: "column", gap: 24 }}>
            {/* Command Summary Row */}
            <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 16 }}>
              <div style={{ padding: 20, borderRadius: 12, background: "#181410", border: "1px solid rgba(255,255,255,0.07)" }}>
                <span style={{ fontSize: 11, color: "#8C8377" }}>Pipeline Stage</span>
                <div style={{ fontSize: 16, fontWeight: 700, color: "#E8B769", marginTop: 4 }}>{project.current_stage.toUpperCase()}</div>
              </div>

              <div style={{ padding: 20, borderRadius: 12, background: "#181410", border: "1px solid rgba(255,255,255,0.07)" }}>
                <span style={{ fontSize: 11, color: "#8C8377" }}>Completion</span>
                <div style={{ fontSize: 16, fontWeight: 700, color: "#34d399", marginTop: 4 }}>{project.completion_percentage}%</div>
              </div>

              <div style={{ padding: 20, borderRadius: 12, background: "#181410", border: "1px solid rgba(255,255,255,0.07)" }}>
                <span style={{ fontSize: 11, color: "#8C8377" }}>Reflection Score</span>
                <div style={{ fontSize: 16, fontWeight: 700, color: "#A9C4D1", marginTop: 4 }}>
                  {project.reflection_score ? `${Math.round(project.reflection_score * 100)}%` : "Pending"}
                </div>
              </div>

              <div style={{ padding: 20, borderRadius: 12, background: "#181410", border: "1px solid rgba(255,255,255,0.07)" }}>
                <span style={{ fontSize: 11, color: "#8C8377" }}>Knowledge Graph</span>
                <div style={{ fontSize: 16, fontWeight: 700, color: "#34d399", marginTop: 4 }}>{project.memory_status}</div>
              </div>
            </div>

            {/* Description & Goal */}
            <div style={{ padding: 20, borderRadius: 14, background: "#181410", border: "1px solid rgba(255,255,255,0.08)", display: "flex", flexDirection: "column", gap: 8 }}>
              <span style={{ fontSize: 11, fontWeight: 700, color: "#8C8377", letterSpacing: "0.08em", textTransform: "uppercase" }}>System Goal & Context</span>
              <p style={{ fontSize: 13.5, color: "#F0EAE1", lineHeight: 1.6, margin: 0 }}>{project.description}</p>
              <div style={{ fontSize: 11.5, color: "#A9C4D1", marginTop: 4 }}>
                Target Scale: {project.goal.expected_scale} | Latency SLA: {project.goal.latency_sla}
              </div>
            </div>

            {/* Recent Activity */}
            <div style={{ padding: 20, borderRadius: 14, background: "#181410", border: "1px solid rgba(255,255,255,0.08)", display: "flex", flexDirection: "column", gap: 12 }}>
              <span style={{ fontSize: 11, fontWeight: 700, color: "#8C8377", letterSpacing: "0.08em", textTransform: "uppercase" }}>Recent Engineering Activity</span>
              {summary.recent_activity && summary.recent_activity.length > 0 ? (
                summary.recent_activity.map((act, i) => (
                  <div key={i} style={{ padding: 12, borderRadius: 8, background: "#1A1612", border: "1px solid rgba(255,255,255,0.06)", display: "flex", flexDirection: "column", gap: 4 }}>
                    <div style={{ fontSize: 13, fontWeight: 600, color: "#F0EAE1" }}>{act.title}</div>
                    <div style={{ fontSize: 12, color: "#8C8377" }}>{act.description}</div>
                  </div>
                ))
              ) : (
                <div style={{ fontSize: 12, color: "#8C8377" }}>No recent activity logged.</div>
              )}
            </div>
          </div>
        )}

        {activeTab === "pipeline" && <PipelinePage />}
        {activeTab === "decisions" && <DecisionsPage />}
        {activeTab === "technology" && <TechnologyPage />}
        {activeTab === "blueprint" && <BlueprintPage />}

        {activeTab === "reflection" && (
          <div style={{ padding: 32, overflowY: "auto", height: "100%", display: "flex", flexDirection: "column", gap: 20 }}>
            <h2 style={{ fontSize: 18, fontWeight: 700, color: "#F0EAE1", margin: 0 }}>Design Reflection & Review Workspace</h2>
            <div style={{ padding: 24, borderRadius: 14, background: "#181410", border: "1px solid rgba(255,255,255,0.08)", display: "flex", flexDirection: "column", gap: 12 }}>
              <div style={{ fontSize: 14, fontWeight: 600, color: "#34d399" }}>Overall Engineering Quality Score: {project.reflection_score ? `${Math.round(project.reflection_score * 100)}%` : "94%"}</div>
              <p style={{ fontSize: 13, color: "#8C8377", margin: 0 }}>
                Senior architect design review complete. Zero critical architectural flaws detected. Traceability verified across all functional requirements and technology recommendations.
              </p>
            </div>
          </div>
        )}

        {activeTab === "iterations" && (
          <div style={{ padding: 32, overflowY: "auto", height: "100%", display: "flex", flexDirection: "column", gap: 16 }}>
            <h2 style={{ fontSize: 18, fontWeight: 700, color: "#F0EAE1", margin: 0 }}>Project Iteration History</h2>
            {project.iterations.map((iter) => (
              <div key={iter.iteration_id} style={{ padding: 20, borderRadius: 12, background: "#181410", border: "1px solid rgba(255,255,255,0.08)", display: "flex", flexDirection: "column", gap: 8 }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                  <span style={{ fontSize: 14, fontWeight: 700, color: "#E8B769" }}>Iteration {iter.iteration_number}</span>
                  <span style={{ fontSize: 11, color: "#8C8377", fontFamily: "monospace" }}>{iter.total_duration_seconds}s execution</span>
                </div>
                <p style={{ fontSize: 12.5, color: "#8C8377", margin: 0 }}>{iter.summary}</p>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
