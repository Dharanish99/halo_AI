"use client";

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { fetchJson } from "@/lib/api";

export interface EngineeringGoal {
  name: string;
  domain: string;
  description: string;
  target_users?: string[];
  expected_scale?: string;
  latency_sla?: string;
  security_requirements?: string[];
  deployment_preference?: string;
  offline_support?: boolean;
}

export interface ProjectIteration {
  iteration_id: string;
  iteration_number: number;
  run_id: string;
  prompt_idea: string;
  status: string;
  total_duration_seconds: number;
  created_at: string;
  artifacts: Record<string, unknown>;
  summary: string;
}

export interface Project {
  project_id: string;
  name: string;
  domain: string;
  description: string;
  goal: EngineeringGoal;
  status: string;
  current_stage: string;
  completion_percentage: number;
  created_at: string;
  updated_at: string;
  current_iteration_number: number;
  iterations: ProjectIteration[];
  reflection_status: string;
  reflection_score?: number;
  memory_status: string;
  artifacts_count: number;
}

export interface ProjectWorkspaceSummary {
  project: Project;
  latest_iteration?: ProjectIteration;
  architecture_overview?: Record<string, unknown>;
  technology_stack?: Record<string, unknown>[];
  decisions_summary?: Record<string, unknown>[];
  blueprint_summary?: Record<string, unknown>;
  reflection_summary?: Record<string, unknown>;
  recent_activity?: { timestamp: string; title: string; description: string }[];
}

export function useProjects() {
  return useQuery({
    queryKey: ["projects"],
    queryFn: () => fetchJson<Project[]>("/api/v1/projects"),
    staleTime: 1000 * 15,
    refetchInterval: 1000 * 15,
  });
}

export function useProjectWorkspace(projectId: string) {
  return useQuery({
    queryKey: ["projects", projectId],
    queryFn: () => fetchJson<ProjectWorkspaceSummary>(`/api/v1/projects/${projectId}`),
    enabled: Boolean(projectId),
    staleTime: 1000 * 15,
  });
}

export function useCreateProject() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (goal: EngineeringGoal) =>
      fetch(`${process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000"}/api/v1/projects`, {
        method: "POST",
        headers: { "Content-Type": "application/json", Accept: "application/json" },
        body: JSON.stringify(goal),
      }).then((r) => r.json() as Promise<Project>),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["projects"] });
    },
  });
}
