"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { motion, AnimatePresence } from "framer-motion";
import {
  FolderGit2, Plus, Sparkles, BrainCircuit, FileText,
  ArrowRight, CheckCircle2, Layers, Cpu, ShieldCheck
} from "lucide-react";
import { useProjects } from "@/hooks/useProjects";
import { IdeationWizard } from "@/components/projects/IdeationWizard";

export default function Home() {
  const router = useRouter();
  const { data: projects = [], isLoading } = useProjects();
  const [showWizard, setShowWizard] = useState<boolean>(false);

  return (
    <div style={{ display: "flex", flexDirection: "column", height: "100%", overflowY: "auto", background: "#14110F" }}>
      {/* ── Top Hero Banner ───────────────────────────────────────────────── */}
      <div
        style={{
          padding: "48px 48px 36px",
          borderBottom: "1px solid rgba(255,255,255,0.06)",
          background: "linear-gradient(180deg, rgba(232,183,105,0.04) 0%, transparent 100%)",
          display: "flex",
          flexDirection: "column",
          gap: 20,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
          <div
            style={{
              width: 44,
              height: 44,
              borderRadius: 12,
              background: "linear-gradient(135deg, rgba(232,183,105,0.25), rgba(232,183,105,0.08))",
              border: "1px solid rgba(232,183,105,0.35)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              color: "#E8B769",
              boxShadow: "0 0 20px rgba(232,183,105,0.2)",
            }}
          >
            <Sparkles size={22} />
          </div>
          <div>
            <h1 style={{ fontSize: 24, fontWeight: 800, color: "#F0EAE1", letterSpacing: "-0.02em", margin: 0 }}>
              Halo Studio
            </h1>
            <p style={{ fontSize: 13, color: "#8C8377", marginTop: 2, margin: 0 }}>
              AI Architecture & Software Systems Engineering Platform
            </p>
          </div>
        </div>

        {/* Action Buttons */}
        <div style={{ display: "flex", gap: 12, flexWrap: "wrap" }}>
          <button
            onClick={() => setShowWizard(true)}
            style={{
              display: "flex",
              alignItems: "center",
              gap: 8,
              padding: "10px 20px",
              borderRadius: 10,
              background: "linear-gradient(135deg, rgba(232,183,105,0.9), rgba(232,183,105,0.7))",
              border: "1px solid rgba(232,183,105,0.5)",
              color: "#14110F",
              fontSize: 13,
              fontWeight: 700,
              cursor: "pointer",
              boxShadow: "0 4px 15px rgba(232,183,105,0.2)",
            }}
          >
            <Plus size={16} />
            <span>New Engineering Project</span>
          </button>

          <button
            onClick={() => router.push("/memory")}
            style={{
              display: "flex",
              alignItems: "center",
              gap: 8,
              padding: "10px 18px",
              borderRadius: 10,
              background: "rgba(255,255,255,0.04)",
              border: "1px solid rgba(255,255,255,0.08)",
              color: "#F0EAE1",
              fontSize: 13,
              fontWeight: 500,
              cursor: "pointer",
            }}
          >
            <BrainCircuit size={16} color="#E8B769" />
            <span>Browse Engineering Memory</span>
          </button>

          <button
            onClick={() => router.push("/mcp")}
            style={{
              display: "flex",
              alignItems: "center",
              gap: 8,
              padding: "10px 18px",
              borderRadius: 10,
              background: "rgba(255,255,255,0.04)",
              border: "1px solid rgba(255,255,255,0.08)",
              color: "#F0EAE1",
              fontSize: 13,
              fontWeight: 500,
              cursor: "pointer",
            }}
          >
            <FileText size={16} color="#A9C4D1" />
            <span>MCP Tool Registry</span>
          </button>
        </div>
      </div>

      {/* ── Main Content Area ─────────────────────────────────────────────── */}
      <div style={{ flex: 1, padding: 48, display: "flex", flexDirection: "column", gap: 24 }}>
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
          <span style={{ fontSize: 11, fontWeight: 700, color: "#8C8377", letterSpacing: "0.08em", textTransform: "uppercase" }}>
            Active Engineering Projects ({projects.length})
          </span>
        </div>

        {/* Projects Grid */}
        {isLoading ? (
          <div style={{ padding: 40, color: "#8C8377", fontSize: 13 }}>Loading projects…</div>
        ) : projects.length === 0 ? (
          <div
            style={{
              padding: 48,
              borderRadius: 16,
              background: "#181410",
              border: "1px border rgba(255,255,255,0.08)",
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              gap: 16,
              textAlign: "center",
            }}
          >
            <FolderGit2 size={36} color="rgba(232,183,105,0.4)" />
            <div>
              <h3 style={{ fontSize: 16, fontWeight: 700, color: "#F0EAE1", margin: 0 }}>No engineering projects yet</h3>
              <p style={{ fontSize: 12.5, color: "#8C8377", marginTop: 4, margin: 0 }}>
                Create your first engineering project to start the 7-stage architectural synthesis engine.
              </p>
            </div>
            <button
              onClick={() => setShowWizard(true)}
              style={{
                display: "flex",
                alignItems: "center",
                gap: 6,
                padding: "10px 20px",
                borderRadius: 8,
                background: "rgba(232,183,105,0.15)",
                border: "1px solid rgba(232,183,105,0.4)",
                color: "#E8B769",
                fontSize: 13,
                fontWeight: 600,
                cursor: "pointer",
              }}
            >
              <Plus size={15} />
              <span>Create First Project</span>
            </button>
          </div>
        ) : (
          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(340px, 1fr))", gap: 16 }}>
            {projects.map((p) => (
              <motion.div
                key={p.project_id}
                whileHover={{ y: -2 }}
                onClick={() => router.push(`/projects/${p.project_id}`)}
                style={{
                  padding: 20,
                  borderRadius: 14,
                  background: "#181410",
                  border: "1px solid rgba(255,255,255,0.08)",
                  cursor: "pointer",
                  display: "flex",
                  flexDirection: "column",
                  gap: 14,
                  transition: "border-color 0.16s, background 0.16s",
                }}
              >
                <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
                  <span style={{ fontSize: 11, fontWeight: 600, color: "#E8B769", background: "rgba(232,183,105,0.1)", padding: "2px 8px", borderRadius: 4, border: "1px solid rgba(232,183,105,0.2)" }}>
                    {p.domain}
                  </span>
                  <span style={{ fontSize: 11, color: "#34d399", fontWeight: 500 }}>
                    Iteration {p.current_iteration_number}
                  </span>
                </div>

                <div>
                  <h3 style={{ fontSize: 16, fontWeight: 700, color: "#F0EAE1", margin: 0 }}>
                    {p.name}
                  </h3>
                  <p style={{ fontSize: 12, color: "#8C8377", marginTop: 4, margin: 0, display: "-webkit-box", WebkitLineClamp: 2, WebkitBoxOrient: "vertical", overflow: "hidden" }}>
                    {p.description}
                  </p>
                </div>

                <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", borderTop: "1px solid rgba(255,255,255,0.05)", paddingTop: 12 }}>
                  <div style={{ display: "flex", alignItems: "center", gap: 6, fontSize: 11, color: "#A9C4D1" }}>
                    <CheckCircle2 size={13} color="#34d399" />
                    <span>{p.artifacts_count} Artifacts</span>
                  </div>

                  <div style={{ display: "flex", alignItems: "center", gap: 4, fontSize: 11, color: "#E8B769" }}>
                    <span>Workspace</span>
                    <ArrowRight size={13} />
                  </div>
                </div>
              </motion.div>
            ))}
          </div>
        )}
      </div>

      {/* ── Wizard Modal Overlay ─────────────────────────────────────────── */}
      <AnimatePresence>
        {showWizard && (
          <div
            style={{
              position: "fixed",
              inset: 0,
              background: "rgba(0,0,0,0.75)",
              backdropFilter: "blur(6px)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              zIndex: 100,
              padding: 24,
            }}
          >
            <IdeationWizard
              onComplete={(id) => {
                setShowWizard(false);
                router.push(`/projects/${id}`);
              }}
              onCancel={() => setShowWizard(false)}
            />
          </div>
        )}
      </AnimatePresence>
    </div>
  );
}
