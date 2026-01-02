import { useQuery } from "@tanstack/react-query";
import { apiGet } from "../../lib/api";
import type { Play, PlayCategory } from "./types";

export function usePlays(category?: PlayCategory) {
  return useQuery({
    queryKey: ["plays", category || "all"],
    queryFn: async () => {
      const qs = category ? `?category=${encodeURIComponent(category)}` : "";
      return apiGet<{ plays: Play[] }>(`/api/plays${qs}`);
    },
  });
}

export function usePlay(playId: string) {
  return useQuery({
    queryKey: ["play", playId],
    enabled: !!playId,
    queryFn: async () => {
      return apiGet<{ play: Play }>(`/api/plays/${encodeURIComponent(playId)}`);
    },
  });
}
