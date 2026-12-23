"use client";

import { keepPreviousData, useQuery } from "@tanstack/react-query";

import { type CodeSearchParams, getCategories, getTables, searchCodes } from "@/lib/api/dictionary";

export const useTables = () => useQuery({ queryKey: ["dictionary", "tables"], queryFn: getTables });

export const useGfsCategories = () =>
  useQuery({ queryKey: ["dictionary", "categories"], queryFn: getCategories });

export const useCodeSearch = (params: CodeSearchParams) =>
  useQuery({
    queryKey: ["dictionary", "codes", params],
    queryFn: () => searchCodes(params),
    placeholderData: keepPreviousData,
  });
