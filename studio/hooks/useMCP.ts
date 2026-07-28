"use client";

import { useQuery } from "@tanstack/react-query";
import { fetchJson } from "@/lib/api";

export interface MCPToolData {
  name: string;
  description: string;
  input_schema: Record<string, unknown>;
}

export interface MCPSessionData {
  session_id: string;
  project_id: string;
  active_stage: string;
  created_at: string;
  updated_at: string;
  artifacts: Record<string, unknown>;
}

export interface MCPStatusData {
  status: string;
  protocol_version: string;
  server_name: string;
  tools_registered_count: number;
  active_sessions_count: number;
  tools: MCPToolData[];
  active_sessions: MCPSessionData[];
}

export function useMCP() {
  return useQuery({
    queryKey: ["mcp"],
    queryFn: () => fetchJson<MCPStatusData>("/api/v1/mcp"),
    staleTime: 1000 * 15,
    refetchInterval: 1000 * 15,
  });
}
