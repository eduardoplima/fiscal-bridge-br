"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import {
  getCodeIssues,
  getOpenRules,
  getPaidExpenditure,
  postDecision,
} from "@/lib/api/divergences";

const RULES = ["divergences", "rules"];

export const useOpenRules = () => useQuery({ queryKey: RULES, queryFn: getOpenRules });

export const usePaidExpenditure = () =>
  useQuery({ queryKey: ["divergences", "paid"], queryFn: getPaidExpenditure });

export const useCodeIssues = () =>
  useQuery({ queryKey: ["divergences", "codes"], queryFn: getCodeIssues });

export function useRecordDecision() {
  const client = useQueryClient();
  return useMutation({
    mutationFn: postDecision,
    onSuccess: () => client.invalidateQueries({ queryKey: RULES }),
  });
}
