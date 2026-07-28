"use client";

import { useState } from "react";
import { BrainCircuit, GitBranch, Cpu, BookOpen } from "lucide-react";
import { useMemory, type EngineeringPatternData, type LessonData } from "@/hooks/useMemory";
import { KnowledgeGraphView } from "@/components/memory/KnowledgeGraphView";

const TABS = [
  { id: "graph", label: "Knowledge Graph", Icon: GitBranch },
  { id: "patterns", label: "Reusable Patterns", Icon: Cpu },
  { id: "lessons", label: "Lessons Learned", Icon: BookOpen },
];

export function MemoryPage() {
  const { data: memory, isLoading, isError } = useMemory();
  const [activeTab, setActiveTab] = useState<string>("graph");

  if (isLoading) {
    return (
      <div style={{ padding: 40, textAlign: "center", color: "#8C8377", fontSize: 14 }}>
        Loading Engineering Memory & Knowledge Graph…
      </div>
    );
  }

  if (isError || !memory) {
    return (
      <div style={{ padding: 40, textAlign: "center", color: "#f87171", fontSize: 14 }}>
        Failed to load Engineering Memory. Ensure API server is running on port 8000.
      </div>
    );
  }

  const counts = memory.counts;

  return (
    <div style={{ display: "flex", flexDirection: "column", height: "100%", overflow: "hidden" }}>

      {/* Top Header */}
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
                background: "linear-gradient(135deg, rgba(232,183,105,0.2), rgba(232,183,105,0.07))",
                border: "1px solid rgba(232,183,105,0.3)",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
              }}
            >
              <BrainCircuit size={16} color="#E8B769" />
            </div>
            <div>
              <h1 style={{ fontSize: 16, fontWeight: 700, color: "#F0EAE1", letterSpacing: "-0.01em", margin: 0 }}>
                Persistent Memory & Knowledge Graph
              </h1>
              <p style={{ fontSize: 12, color: "#8C8377", marginTop: 2, margin: 0 }}>
                Cross-project architectural memory, reusable engineering patterns, and relationship graph.
              </p>
            </div>
          </div>

          {/* Counts */}
          <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
            <div style={{ textAlign: "right" }}>
              <div style={{ fontSize: 16, fontWeight: 700, color: "#F0EAE1", fontFamily: "monospace" }}>{counts.nodes}</div>
              <div style={{ fontSize: 10.5, color: "#8C8377" }}>graph nodes</div>
            </div>
            <div style={{ width: 1, height: 24, background: "rgba(255,255,255,0.08)" }} />
            <div style={{ textAlign: "right" }}>
              <div style={{ fontSize: 16, fontWeight: 700, color: "#A9C4D1", fontFamily: "monospace" }}>{counts.edges}</div>
              <div style={{ fontSize: 10.5, color: "#8C8377" }}>graph edges</div>
            </div>
            <div style={{ width: 1, height: 24, background: "rgba(255,255,255,0.08)" }} />
            <div style={{ textAlign: "right" }}>
              <div style={{ fontSize: 16, fontWeight: 700, color: "#E8B769", fontFamily: "monospace" }}>{counts.patterns}</div>
              <div style={{ fontSize: 10.5, color: "#8C8377" }}>patterns</div>
            </div>
          </div>
        </div>

        {/* Tab Controls */}
        <div style={{ display: "flex", gap: 8 }}>
          {TABS.map(({ id, label, Icon }) => {
            const isActive = activeTab === id;
            return (
              <button
                key={id}
                onClick={() => setActiveTab(id)}
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: 8,
                  padding: "7px 14px",
                  borderRadius: 8,
                  border: isActive ? "1px solid rgba(232,183,105,0.3)" : "1px solid rgba(255,255,255,0.08)",
                  background: isActive ? "rgba(232,183,105,0.12)" : "rgba(255,255,255,0.03)",
                  color: isActive ? "#E8B769" : "#8C8377",
                  fontSize: 12,
                  fontWeight: isActive ? 600 : 400,
                  cursor: "pointer",
                  transition: "all 0.12s",
                }}
              >
                <Icon size={14} />
                <span>{label}</span>
              </button>
            );
          })}
        </div>
      </div>

      {/* Main Tab Content */}
      <div style={{ flex: 1, overflow: "hidden", padding: 24 }}>
        {activeTab === "graph" && (
          <KnowledgeGraphView nodes={memory.graph.nodes} edges={memory.graph.edges} />
        )}

        {activeTab === "patterns" && (
          <div style={{ display: "flex", flexDirection: "column", gap: 16, overflowY: "auto", height: "100%" }}>
            {memory.patterns.map((pat: EngineeringPatternData) => (
              <div
                key={pat.pattern_id}
                style={{
                  padding: 20,
                  borderRadius: 14,
                  background: "#181410",
                  border: "1px solid rgba(255,255,255,0.08)",
                  display: "flex",
                  flexDirection: "column",
                  gap: 10,
                }}
              >
                <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
                  <h3 style={{ fontSize: 15, fontWeight: 700, color: "#F0EAE1", margin: 0 }}>{pat.title}</h3>
                  <span style={{ fontSize: 10.5, color: "#E8B769", background: "rgba(232,183,105,0.1)", border: "1px solid rgba(232,183,105,0.2)", padding: "2px 8px", borderRadius: 4 }}>
                    {pat.category}
                  </span>
                </div>
                <p style={{ fontSize: 12.5, color: "#8C8377", margin: 0 }}><strong>Problem:</strong> {pat.problem_statement}</p>
                <p style={{ fontSize: 12.5, color: "rgba(240,234,225,0.85)", margin: 0 }}><strong>Solution:</strong> {pat.solution_approach}</p>
              </div>
            ))}
          </div>
        )}

        {activeTab === "lessons" && (
          <div style={{ display: "flex", flexDirection: "column", gap: 16, overflowY: "auto", height: "100%" }}>
            {memory.lessons_learned.map((les: LessonData) => (
              <div
                key={les.lesson_id}
                style={{
                  padding: 20,
                  borderRadius: 14,
                  background: "#181410",
                  border: "1px solid rgba(255,255,255,0.08)",
                  display: "flex",
                  flexDirection: "column",
                  gap: 8,
                }}
              >
                <h3 style={{ fontSize: 14, fontWeight: 700, color: "#A9C4D1", margin: 0 }}>{les.topic}</h3>
                <p style={{ fontSize: 12.5, color: "#8C8377", margin: 0 }}><strong>Observation:</strong> {les.observation}</p>
                <p style={{ fontSize: 12.5, color: "#34d399", margin: 0 }}><strong>Takeaway:</strong> {les.takeaway}</p>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
