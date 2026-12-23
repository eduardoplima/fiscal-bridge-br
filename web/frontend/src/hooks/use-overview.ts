"use client";

import { keepPreviousData, useQuery } from "@tanstack/react-query";

import { getOverview } from "@/lib/api/overview";

export function useOverview(years: number[]) {
  return useQuery({
    queryKey: ["overview", years],
    queryFn: () => getOverview(years),
    placeholderData: keepPreviousData,
  });
}
