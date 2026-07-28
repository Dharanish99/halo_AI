"use client";

import { useQuery } from "@tanstack/react-query";
import { fetchBlueprint } from "@/lib/api";

export function useBlueprint() {
  return useQuery({
    queryKey: ["blueprint"],
    queryFn: fetchBlueprint,
    staleTime: 1000 * 30, // 30s
    refetchInterval: 1000 * 30,
  });
}
