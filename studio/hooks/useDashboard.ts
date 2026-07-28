"use client";

/**
 * TanStack Query hook for Dashboard summary data.
 * Polls every 15 seconds — data changes when projects are ingested into Memory.
 */

import { useQuery } from "@tanstack/react-query";
import { fetchDashboardSummary } from "@/lib/api";

export function useDashboard() {
  return useQuery({
    queryKey: ["dashboard", "summary"],
    queryFn: fetchDashboardSummary,
    staleTime: 1000 * 15,        // 15 s
    refetchInterval: 1000 * 15,  // auto-refresh every 15 s
    retry: 2,
  });
}
