"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import { FileText, Download, Layers, CheckCircle2, Search, BookOpen } from "lucide-react";
import { useBlueprint } from "@/hooks/useBlueprint";
import { BlueprintSectionViewer } from "@/components/blueprint/BlueprintSectionViewer";
import { getBlueprintMarkdownUrl } from "@/lib/api";

export function BlueprintPage() {
  const { data: blueprint, isLoading, isError } = useBlueprint();
  const [activeSectionIndex, setActiveSectionIndex] = useState<number>(0);
  const [searchQuery, setSearchQuery] = useState<string>("");

  if (isLoading) {
    return (
      <div style={{ padding: 40, textAlign: "center", color: "#8C8377", fontSize: 14 }}>
        Loading project implementation blueprint…
      </div>
    );
  }

  if (isError || !blueprint) {
    return (
      <div style={{ padding: 40, textAlign: "center", color: "#f87171", fontSize: 14 }}>
        Failed to load Project Blueprint. Ensure backend is running on port 8000.
      </div>
    );
  }

  const sections = blueprint.sections || [];
  const filteredSections = searchQuery.trim()
    ? sections.filter(
        (s) =>
          s.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
          s.content.toLowerCase().includes(searchQuery.toLowerCase())
      )
    : sections;

  const scrollToSection = (idx: number) => {
    setActiveSectionIndex(idx);
    const el = document.getElementById(`section-${idx}`);
    if (el) {
      el.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  };

  const markdownExportUrl = getBlueprintMarkdownUrl();

  return (
    <div style={{ display: "flex", flexDirection: "column", height: "100%", overflow: "hidden" }}>

      {/* ── Top Header ────────────────────────────────────────────────────── */}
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
              <FileText size={16} color="#E8B769" />
            </div>
            <div>
              <h1 style={{ fontSize: 16, fontWeight: 700, color: "#F0EAE1", letterSpacing: "-0.01em", margin: 0 }}>
                Project Implementation Blueprint
              </h1>
              <p style={{ fontSize: 12, color: "#8C8377", marginTop: 2, margin: 0 }}>
                Single source of truth synthesized from validated context, C4 architecture plan, ADRs, and tech stack.
              </p>
            </div>
          </div>

          {/* Export Controls & Metrics */}
          <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
            <div style={{ textAlign: "right" }}>
              <div style={{ fontSize: 16, fontWeight: 700, color: "#34d399", fontFamily: "monospace" }}>
                {Math.round(blueprint.blueprint_completeness * 100)}%
              </div>
              <div style={{ fontSize: 10.5, color: "#8C8377" }}>completeness</div>
            </div>
            <div style={{ width: 1, height: 24, background: "rgba(255,255,255,0.08)" }} />
            <div style={{ textAlign: "right" }}>
              <div style={{ fontSize: 16, fontWeight: 700, color: "#E8B769", fontFamily: "monospace" }}>
                {Math.round(blueprint.overall_confidence * 100)}%
              </div>
              <div style={{ fontSize: 10.5, color: "#8C8377" }}>confidence</div>
            </div>

            <a
              href={markdownExportUrl}
              download
              style={{
                display: "flex",
                alignItems: "center",
                gap: 7,
                padding: "8px 16px",
                borderRadius: 9,
                background: "linear-gradient(135deg, rgba(232,183,105,0.9), rgba(232,183,105,0.7))",
                border: "1px solid rgba(232,183,105,0.5)",
                color: "#14110F",
                fontSize: 12,
                fontWeight: 600,
                textDecoration: "none",
                transition: "opacity 0.14s",
              }}
            >
              <Download size={14} />
              Export Markdown
            </a>
          </div>
        </div>

        {/* Executive Summary Bar */}
        {blueprint.executive_summary && (
          <div
            style={{
              padding: "12px 16px",
              borderRadius: 10,
              background: "#1A1612",
              border: "1px solid rgba(255,255,255,0.07)",
              fontSize: 12.5,
              color: "#F0EAE1",
              lineHeight: 1.5,
            }}
          >
            {blueprint.executive_summary}
          </div>
        )}
      </div>

      {/* ── Main Split View ───────────────────────────────────────────────── */}
      <div style={{ flex: 1, display: "grid", gridTemplateColumns: "300px 1fr", overflow: "hidden" }}>

        {/* Table of Contents Navigation */}
        <div style={{ borderRight: "1px solid rgba(255,255,255,0.06)", overflowY: "auto", padding: 16, display: "flex", flexDirection: "column", gap: 12 }}>
          {/* Search Bar */}
          <div style={{ position: "relative" }}>
            <Search size={13} style={{ position: "absolute", left: 10, top: "50%", transform: "translateY(-50%)", color: "#8C8377" }} />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search sections…"
              style={{
                width: "100%",
                background: "#1A1612",
                border: "1px solid rgba(255,255,255,0.09)",
                borderRadius: 8,
                padding: "6px 10px 6px 30px",
                fontSize: 11.5,
                color: "#F0EAE1",
                outline: "none",
                fontFamily: "inherit",
              }}
            />
          </div>

          <span style={{ fontSize: 10, fontWeight: 700, color: "rgba(140,131,119,0.6)", letterSpacing: "0.1em", textTransform: "uppercase" }}>
            Table of Contents ({sections.length})
          </span>

          <div style={{ display: "flex", flexDirection: "column", gap: 3 }}>
            {sections.map((s, idx) => {
              const isActive = activeSectionIndex === idx;
              return (
                <button
                  key={idx}
                  onClick={() => scrollToSection(idx)}
                  style={{
                    display: "flex",
                    alignItems: "center",
                    gap: 10,
                    padding: "8px 12px",
                    borderRadius: 8,
                    border: "none",
                    background: isActive
                      ? "rgba(232,183,105,0.12)"
                      : "transparent",
                    color: isActive ? "#E8B769" : "#8C8377",
                    fontSize: 12,
                    fontWeight: isActive ? 600 : 400,
                    cursor: "pointer",
                    textAlign: "left",
                    transition: "all 0.12s",
                  }}
                >
                  <BookOpen size={13} style={{ flexShrink: 0, opacity: isActive ? 1 : 0.6 }} />
                  <span style={{ whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>
                    {s.title}
                  </span>
                </button>
              );
            })}
          </div>
        </div>

        {/* Section Document Scroll View */}
        <div style={{ overflowY: "auto", padding: "24px 32px", display: "flex", flexDirection: "column", gap: 24 }}>
          {filteredSections.map((s, idx) => (
            <BlueprintSectionViewer key={idx} section={s} index={idx} />
          ))}
        </div>

      </div>
    </div>
  );
}
