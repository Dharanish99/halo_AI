"use client";

import { usePathname } from "next/navigation";
import { Circle } from "lucide-react";
import { useQuery } from "@tanstack/react-query";
import { fetchHealth } from "@/lib/api";

const ROUTE_LABELS: Record<string, string[]> = {
  "/": ["Workspace", "Dashboard"],
  "/pipeline": ["Workspace", "Engineering Pipeline"],
  "/decisions": ["Workspace", "Architecture Decisions"],
  "/technology": ["Workspace", "Technology Selection"],
  "/blueprint": ["Workspace", "Project Blueprint"],
  "/memory": ["Workspace", "Engineering Memory"],
  "/mcp": ["Workspace", "MCP Platform"],
};

export function CommandBar() {
  const pathname = usePathname();
  const crumbs = ROUTE_LABELS[pathname] ?? ["Workspace"];

  const { data: health, isError } = useQuery({
    queryKey: ["health"],
    queryFn: fetchHealth,
    staleTime: 1000 * 30,
    refetchInterval: 1000 * 30,
    retry: 1,
  });

  const isOnline = !isError && health?.status === "ok";

  return (
    <header
      className="flex items-center justify-between flex-shrink-0"
      style={{
        height: 64,
        paddingLeft: 28,
        paddingRight: 28,
        borderBottom: "1px solid rgba(255,255,255,0.06)",
        background: "rgba(20,17,15,0.7)",
        backdropFilter: "blur(12px)",
        WebkitBackdropFilter: "blur(12px)",
      }}
    >
      {/* Breadcrumb */}
      <div className="flex items-center gap-2">
        {crumbs.map((crumb, i) => (
          <div key={i} className="flex items-center gap-2">
            {i > 0 && (
              <span style={{ color: "rgba(255,255,255,0.15)", fontSize: 12 }}>/</span>
            )}
            <span
              style={{
                fontSize: 13,
                color: i === crumbs.length - 1 ? "#F0EAE1" : "#8C8377",
                fontWeight: i === crumbs.length - 1 ? 500 : 400,
              }}
            >
              {crumb}
            </span>
          </div>
        ))}
      </div>

      {/* Right cluster */}
      <div className="flex items-center gap-5">
        {health && (
          <div className="flex items-center gap-3 hidden sm:flex">
            <span
              style={{
                fontSize: 11,
                color: "#8C8377",
                fontFamily: "monospace",
                background: "rgba(255,255,255,0.04)",
                border: "1px solid rgba(255,255,255,0.07)",
                padding: "3px 8px",
                borderRadius: 5,
              }}
            >
              {health.provider}
            </span>
            <span style={{ fontSize: 11, color: "#8C8377" }}>v{health.version}</span>
          </div>
        )}

        {/* Status dot */}
        <div className="flex items-center gap-2">
          <div
            style={{
              width: 7,
              height: 7,
              borderRadius: "50%",
              background: isOnline ? "#34d399" : "#f87171",
              boxShadow: isOnline ? "0 0 6px rgba(52,211,153,0.5)" : "0 0 6px rgba(248,113,113,0.5)",
            }}
          />
          <span style={{ fontSize: 12, color: isOnline ? "#8C8377" : "#f87171" }}>
            {isOnline ? "Online" : "Offline"}
          </span>
        </div>
      </div>
    </header>
  );
}
