"use client";

import { useState } from "react";
import { Cpu, Search, Layers, Server, Database, MessageSquare, Activity, Layout } from "lucide-react";
import { useTechnology } from "@/hooks/useTechnology";
import { TDRCard } from "@/components/technology/TDRCard";
import { TDRDetailView } from "@/components/technology/TDRDetailView";
import type { TechCategory, TechPriority, TechnologyDecisionRecord } from "@/types/halo";

const PRIORITIES: { id: string; label: string }[] = [
  { id: "ALL", label: "All Priorities" },
  { id: "CRITICAL", label: "Critical" },
  { id: "HIGH", label: "High" },
  { id: "MEDIUM", label: "Medium" },
];

const CATEGORIES: { id: string; label: string }[] = [
  { id: "ALL", label: "All Categories" },
  { id: "BACKEND", label: "Backend" },
  { id: "DATABASE", label: "Database" },
  { id: "CACHE", label: "Cache" },
  { id: "MESSAGE_BROKER", label: "Message Broker" },
  { id: "OBSERVABILITY", label: "Observability" },
];

export function TechnologyPage() {
  const [selectedPriority, setSelectedPriority] = useState<string>("ALL");
  const [selectedCategory, setSelectedCategory] = useState<string>("ALL");
  const [searchQuery, setSearchQuery] = useState<string>("");
  const [selectedTdrId, setSelectedTdrId] = useState<string | null>(null);

  const { data: technologies = [], isLoading, isError } = useTechnology({
    priority: selectedPriority === "ALL" ? undefined : selectedPriority,
    category: selectedCategory === "ALL" ? undefined : selectedCategory,
    search: searchQuery.trim() || undefined,
  });

  const activeTdr = technologies.find((t) => t.metadata.tdr_id === selectedTdrId) || technologies[0] || null;

  const totalCount = technologies.length;
  const criticalCount = technologies.filter((t) => t.priority === "CRITICAL").length;
  const avgConfidence = technologies.length
    ? Math.round((technologies.reduce((acc, t) => acc + t.confidence, 0) / technologies.length) * 100)
    : 0;

  return (
    <div style={{ display: "flex", flexDirection: "column", height: "100%", overflow: "hidden" }}>

      {/* ── Top Bar ───────────────────────────────────────────────────────── */}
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
              <Cpu size={16} color="#E8B769" />
            </div>
            <div>
              <h1 style={{ fontSize: 16, fontWeight: 700, color: "#F0EAE1", letterSpacing: "-0.01em", margin: 0 }}>
                Technology Selection (TDRs)
              </h1>
              <p style={{ fontSize: 12, color: "#8C8377", marginTop: 2, margin: 0 }}>
                Concrete framework & tool selections backed by comparative suitability scores and operational evidence.
              </p>
            </div>
          </div>

          {/* Metrics */}
          <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
            <div style={{ textAlign: "right" }}>
              <div style={{ fontSize: 16, fontWeight: 700, color: "#F0EAE1", fontFamily: "monospace" }}>{totalCount}</div>
              <div style={{ fontSize: 10.5, color: "#8C8377" }}>technologies</div>
            </div>
            <div style={{ width: 1, height: 24, background: "rgba(255,255,255,0.08)" }} />
            <div style={{ textAlign: "right" }}>
              <div style={{ fontSize: 16, fontWeight: 700, color: "#f87171", fontFamily: "monospace" }}>{criticalCount}</div>
              <div style={{ fontSize: 10.5, color: "#8C8377" }}>critical core</div>
            </div>
            <div style={{ width: 1, height: 24, background: "rgba(255,255,255,0.08)" }} />
            <div style={{ textAlign: "right" }}>
              <div style={{ fontSize: 16, fontWeight: 700, color: "#E8B769", fontFamily: "monospace" }}>{avgConfidence}%</div>
              <div style={{ fontSize: 10.5, color: "#8C8377" }}>avg suitability</div>
            </div>
          </div>
        </div>

        {/* Filter Controls */}
        <div style={{ display: "flex", alignItems: "center", gap: 12, flexWrap: "wrap" }}>
          {/* Search */}
          <div style={{ position: "relative", width: 260 }}>
            <Search size={14} style={{ position: "absolute", left: 12, top: "50%", transform: "translateY(-50%)", color: "#8C8377" }} />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search technologies, rationale…"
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

          {/* Priority pills */}
          <div style={{ display: "flex", alignItems: "center", gap: 4, background: "#1A1612", padding: 3, borderRadius: 8, border: "1px solid rgba(255,255,255,0.08)" }}>
            {PRIORITIES.map((p) => (
              <button
                key={p.id}
                onClick={() => setSelectedPriority(p.id)}
                style={{
                  padding: "4px 10px",
                  borderRadius: 6,
                  border: "none",
                  background: selectedPriority === p.id ? "rgba(232,183,105,0.15)" : "transparent",
                  color: selectedPriority === p.id ? "#E8B769" : "#8C8377",
                  fontSize: 11,
                  fontWeight: selectedPriority === p.id ? 600 : 400,
                  cursor: "pointer",
                  transition: "all 0.12s",
                }}
              >
                {p.label}
              </button>
            ))}
          </div>

          {/* Category pills */}
          <div style={{ display: "flex", alignItems: "center", gap: 4, background: "#1A1612", padding: 3, borderRadius: 8, border: "1px solid rgba(255,255,255,0.08)" }}>
            {CATEGORIES.map((c) => (
              <button
                key={c.id}
                onClick={() => setSelectedCategory(c.id)}
                style={{
                  padding: "4px 10px",
                  borderRadius: 6,
                  border: "none",
                  background: selectedCategory === c.id ? "rgba(169,196,209,0.15)" : "transparent",
                  color: selectedCategory === c.id ? "#A9C4D1" : "#8C8377",
                  fontSize: 11,
                  fontWeight: selectedCategory === c.id ? 600 : 400,
                  cursor: "pointer",
                  transition: "all 0.12s",
                }}
              >
                {c.label}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* ── Main Split View ───────────────────────────────────────────────── */}
      <div style={{ flex: 1, display: "grid", gridTemplateColumns: "360px 1fr", overflow: "hidden" }}>

        {/* Master List */}
        <div style={{ borderRight: "1px solid rgba(255,255,255,0.06)", overflowY: "auto", padding: 16, display: "flex", flexDirection: "column", gap: 10 }}>
          {isLoading ? (
            <div style={{ padding: 24, textAlign: "center", color: "#8C8377", fontSize: 13 }}>
              Loading technology recommendations…
            </div>
          ) : technologies.length === 0 ? (
            <div style={{ padding: 24, textAlign: "center", color: "#8C8377", fontSize: 13 }}>
              No technologies found matching filter.
            </div>
          ) : (
            technologies.map((tdr) => (
              <TDRCard
                key={tdr.metadata.tdr_id}
                tdr={tdr}
                isSelected={activeTdr?.metadata.tdr_id === tdr.metadata.tdr_id}
                onSelect={() => setSelectedTdrId(tdr.metadata.tdr_id)}
              />
            ))
          )}
        </div>

        {/* Detail View */}
        <div style={{ overflowY: "auto", padding: 24 }}>
          {activeTdr ? (
            <TDRDetailView tdr={activeTdr} />
          ) : (
            <div style={{ padding: 40, textAlign: "center", color: "#8C8377", fontSize: 13 }}>
              Select a technology from the list to inspect operational metrics and suitability scores.
            </div>
          )}
        </div>

      </div>
    </div>
  );
}
