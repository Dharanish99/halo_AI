"use client";

import { useQuery } from "@tanstack/react-query";
import { fetchDecisions } from "@/lib/api";

export interface DecisionFilters {
  category?: string;
  priority?: string;
  search?: string;
}

export function useDecisions(filters?: DecisionFilters) {
  return useQuery({
    queryKey: ["decisions", filters?.category, filters?.priority, filters?.search],
    queryFn: () => fetchDecisions(filters),
    staleTime: 1000 * 30, // 30s
    refetchInterval: 1000 * 30,
  });
}
