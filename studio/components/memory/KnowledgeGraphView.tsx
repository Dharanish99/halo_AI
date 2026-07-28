"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import { GitBranch, Box, Cpu, Layers, ArrowRight, Hash } from "lucide-react";
import type { GraphNodeData, GraphEdgeData } from "@/hooks/useMemory";

interface KnowledgeGraphViewProps {
  nodes: GraphNodeData[];
  edges: GraphEdgeData[];
}

const ENTITY_COLOR: Record<string, { bg: string; border: string; text: string }> = {
  PROJECT: { bg: "rgba(232,183,105,0.12)", border: "rgba(232,183,105,0.3)", text: "#E8B769" },
  ARCHITECTURE_DECISION: { bg: "rgba(169,196,209,0.12)", border: "rgba(169,196,209,0.3)", text: "#A9C4D1" },
  TECHNOLOGY: { bg: "rgba(52,211,153,0.12)", border: "rgba(52,211,153,0.3)", text: "#34d399" },
  PATTERN: { bg: "rgba(168,85,247,0.12)", border: "rgba(168,85,247,0.3)", text: "#c084fc" },
  DEFAULT: { bg: "rgba(255,255,255,0.06)", border: "rgba(255,255,255,0.12)", text: "#F0EAE1" },
};

export function KnowledgeGraphView({ nodes, edges }: KnowledgeGraphViewProps) {
  const [selectedNodeId, setSelectedNodeId] = useState<string | null>(nodes[0]?.node_id || null);

  const selectedNode = nodes.find((n) => n.node_id === selectedNodeId) || nodes[0] || null;

  const connectedEdges = selectedNode
    ? edges.filter((e) => e.source_id === selectedNode.node_id || e.target_id === selectedNode.node_id)
    : [];

  return (
    <div style={{ display: "grid", gridTemplateColumns: "1fr 340px", gap: 20, height: "100%" }}>
      {/* Node Grid View */}
      <div
        style={{
          background: "#181410",
          borderRadius: 16,
          border: "1px solid rgba(255,255,255,0.08)",
          padding: 24,
          display: "flex",
          flexDirection: "column",
          gap: 16,
          overflowY: "auto",
        }}
      >
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
          <span style={{ fontSize: 11, fontWeight: 700, color: "#8C8377", letterSpacing: "0.08em", textTransform: "uppercase" }}>
            Knowledge Graph Nodes ({nodes.length})
          </span>
          <span style={{ fontSize: 11, color: "#8C8377" }}>
            {edges.length} directed relationships
          </span>
        </div>

        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(240px, 1fr))", gap: 12 }}>
          {nodes.map((node) => {
            const isSelected = selectedNode?.node_id === node.node_id;
            const style = ENTITY_COLOR[node.entity_type] || ENTITY_COLOR.DEFAULT;

            return (
              <motion.div
                key={node.node_id}
                whileHover={{ scale: 1.02 }}
                onClick={() => setSelectedNodeId(node.node_id)}
                style={{
                  padding: "14px 16px",
                  borderRadius: 12,
                  cursor: "pointer",
                  background: isSelected ? style.bg : "#1A1612",
                  border: isSelected ? `1px solid ${style.text}` : "1px solid rgba(255,255,255,0.07)",
                  display: "flex",
                  flexDirection: "column",
                  gap: 8,
                  transition: "all 0.16s",
                }}
              >
                <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
                  <span
                    style={{
                      fontSize: 10,
                      fontWeight: 700,
                      color: style.text,
                      background: style.bg,
                      border: `1px solid ${style.border}`,
                      padding: "2px 6px",
                      borderRadius: 4,
                    }}
                  >
                    {node.entity_type}
                  </span>
                  <span style={{ fontSize: 10, color: "#8C8377", fontFamily: "monospace" }}>
                    {node.node_id}
                  </span>
                </div>

                <div style={{ fontSize: 13, fontWeight: 600, color: "#F0EAE1", lineHeight: 1.4 }}>
                  {node.label}
                </div>
              </motion.div>
            );
          })}
        </div>
      </div>

      {/* Node Inspector Sidebar */}
      <div
        style={{
          background: "#181410",
          borderRadius: 16,
          border: "1px solid rgba(255,255,255,0.08)",
          padding: 20,
          display: "flex",
          flexDirection: "column",
          gap: 16,
          overflowY: "auto",
        }}
      >
        <span style={{ fontSize: 11, fontWeight: 700, color: "#8C8377", letterSpacing: "0.08em", textTransform: "uppercase" }}>
          Node Details & Edges
        </span>

        {selectedNode ? (
          <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
            <div style={{ padding: 14, borderRadius: 10, background: "#1A1612", border: "1px solid rgba(255,255,255,0.07)" }}>
              <div style={{ fontSize: 11, color: "#8C8377", marginBottom: 4 }}>Label</div>
              <div style={{ fontSize: 14, fontWeight: 700, color: "#F0EAE1" }}>{selectedNode.label}</div>
              <div style={{ fontSize: 11, color: "#E8B769", marginTop: 4, fontFamily: "monospace" }}>
                Type: {selectedNode.entity_type}
              </div>
            </div>

            {/* Properties */}
            {Object.keys(selectedNode.properties || {}).length > 0 && (
              <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
                <span style={{ fontSize: 11, color: "#8C8377", fontWeight: 500 }}>Properties:</span>
                {Object.entries(selectedNode.properties).map(([k, v]) => (
                  <div key={k} style={{ display: "flex", justifyContent: "space-between", fontSize: 11.5, padding: "4px 8px", background: "rgba(255,255,255,0.03)", borderRadius: 4 }}>
                    <span style={{ color: "#8C8377" }}>{k}</span>
                    <span style={{ color: "#A9C4D1", fontFamily: "monospace" }}>{String(v)}</span>
                  </div>
                ))}
              </div>
            )}

            {/* Connected Edges */}
            <div style={{ display: "flex", flexDirection: "column", gap: 8, marginTop: 4 }}>
              <span style={{ fontSize: 11, color: "#8C8377", fontWeight: 500 }}>
                Connected Relationships ({connectedEdges.length}):
              </span>
              {connectedEdges.map((e) => {
                const targetNode = nodes.find((n) => n.node_id === (e.source_id === selectedNode.node_id ? e.target_id : e.source_id));
                return (
                  <div
                    key={e.edge_id}
                    style={{
                      padding: "8px 10px",
                      borderRadius: 8,
                      background: "#1A1612",
                      border: "1px solid rgba(255,255,255,0.06)",
                      display: "flex",
                      flexDirection: "column",
                      gap: 4,
                    }}
                  >
                    <div style={{ display: "flex", alignItems: "center", gap: 6, fontSize: 11 }}>
                      <span style={{ color: "#E8B769", fontWeight: 600 }}>{e.relation_type}</span>
                      <ArrowRight size={11} color="#8C8377" />
                      <span style={{ color: "#F0EAE1" }}>{targetNode?.label || e.target_id}</span>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        ) : (
          <div style={{ color: "#8C8377", fontSize: 12 }}>Select a node to view properties.</div>
        )}
      </div>
    </div>
  );
}
