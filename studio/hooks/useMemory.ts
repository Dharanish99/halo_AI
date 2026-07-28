"use client";

import { useQuery } from "@tanstack/react-query";
import { fetchJson } from "@/lib/api";

export interface GraphNodeData {
  node_id: string;
  entity_type: string;
  label: string;
  properties: Record<string, unknown>;
  provenance?: Record<string, unknown>;
}

export interface GraphEdgeData {
  edge_id: string;
  source_id: string;
  target_id: string;
  relation_type: string;
  properties: Record<string, unknown>;
}

export interface EngineeringPatternData {
  pattern_id: string;
  title: string;
  category: string;
  problem_statement: string;
  solution_approach: string;
  reusable_subsystems: string[];
  recommended_tech_stack: string[];
}

export interface LessonData {
  lesson_id: string;
  topic: string;
  observation: string;
  takeaway: string;
}

export interface MemoryOverviewData {
  storage_path: string;
  file_exists: boolean;
  counts: {
    projects: number;
    patterns: number;
    lessons: number;
    nodes: number;
    edges: number;
  };
  patterns: EngineeringPatternData[];
  lessons_learned: LessonData[];
  graph: {
    nodes: GraphNodeData[];
    edges: GraphEdgeData[];
  };
}

export function useMemory() {
  return useQuery({
    queryKey: ["memory"],
    queryFn: () => fetchJson<MemoryOverviewData>("/api/v1/memory"),
    staleTime: 1000 * 30,
    refetchInterval: 1000 * 30,
  });
}
