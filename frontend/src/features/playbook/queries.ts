import { useQuery } from "@tanstack/react-query";
import AsyncStorage from "@react-native-async-storage/async-storage";
import { apiGet } from "../../lib/api";
import type { Play, PlayCategory } from "./types";

async function readCached<T>(key: string): Promise<T | undefined> {
  try {
    const raw = await AsyncStorage.getItem(key);
    return raw ? (JSON.parse(raw) as T) : undefined;
  } catch {
    return undefined;
  }
}

async function writeCached<T>(key: string, value: T) {
  try {
    await AsyncStorage.setItem(key, JSON.stringify(value));
  } catch {
    // The app can continue without a cache.
  }
}

export function usePlays(category?: PlayCategory) {
  return useQuery({
    queryKey: ["plays", category || "all"],
    queryFn: async () => {
      const qs = category ? `?category=${encodeURIComponent(category)}` : "";
      const cacheKey = `playbook_plays_${category || "all"}`;
      try {
        const result = await apiGet<{ plays: Play[] }>(`/api/plays${qs}`);
        await writeCached(cacheKey, result);
        return result;
      } catch (error) {
        const cached = await readCached<{ plays: Play[] }>(cacheKey);
        if (cached) return cached;
        throw error;
      }
    },
  });
}

export function usePlay(playId: string) {
  return useQuery({
    queryKey: ["play", playId],
    enabled: !!playId,
    queryFn: async () => {
      const cacheKey = `playbook_play_${playId}`;
      try {
        const result = await apiGet<{ play: Play }>(`/api/plays/${encodeURIComponent(playId)}`);
        await writeCached(cacheKey, result);
        return result;
      } catch (error) {
        const cached = await readCached<{ play: Play }>(cacheKey);
        if (cached) return cached;
        throw error;
      }
    },
  });
}
