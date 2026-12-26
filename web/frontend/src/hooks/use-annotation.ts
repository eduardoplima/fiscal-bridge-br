"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { getItem, getQueue, getScheme, postLabel } from "@/lib/api/annotation";
import type { LabelInput } from "@/schemas/annotation";

const ALL = ["annotation"];
const itemKey = (item: number) => [...ALL, "item", item];

export const useScheme = () => useQuery({ queryKey: [...ALL, "scheme"], queryFn: getScheme });

export const useQueue = () => useQuery({ queryKey: [...ALL, "queue"], queryFn: getQueue });

export const useItem = (item: number) =>
  useQuery({ queryKey: itemKey(item), queryFn: () => getItem(item) });

export function useSaveLabel(item: number) {
  const client = useQueryClient();
  return useMutation({
    mutationFn: (label: LabelInput) => postLabel(item, label),
    onSuccess: (saved) => {
      client.setQueryData(itemKey(item), saved);
      // The counts and the next pending item of every other screen have changed.
      void client.invalidateQueries({ queryKey: ALL });
    },
  });
}
