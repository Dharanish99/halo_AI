"use client";

import { useQuery } from "@tanstack/react-query";
import { fetchTechnologies } from "@/lib/api";

export interface TechnologyFilters {
  category?: string;
  priority?: string;
  search?: string;
}

export function useTechnology(filters?: TechnologyFilters) {
  return useQuery({
    queryKey: ["technology", filters?.category, filters?.priority, filters?.search],
    queryFn: () => fetchTechnologies(filters),
    staleTime: 1000 * 30, // 30s
    refetchInterval: 1000 * 30,
  });
}
