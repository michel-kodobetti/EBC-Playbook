import Constants from "expo-constants";

function getBackendUrl(): string {
  // Prefer env, fallback to expo config extra if present.
  const envUrl = process.env.EXPO_PUBLIC_BACKEND_URL;
  const extraUrl = (Constants.expoConfig as any)?.extra?.EXPO_PUBLIC_BACKEND_URL as
    | string
    | undefined;

  const url = (envUrl || extraUrl || "").trim();
  if (!url) {
    throw new Error("EXPO_PUBLIC_BACKEND_URL manquant");
  }
  return url;
}

export const BACKEND_URL = getBackendUrl();

export async function apiGet<T>(path: string): Promise<T> {
  const res = await fetch(`${BACKEND_URL}${path}`);
  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(`API ${res.status}: ${text || "Erreur"}`);
  }
  return (await res.json()) as T;
}
