import Constants from "expo-constants";
import AsyncStorage from "@react-native-async-storage/async-storage";
import { IS_DEMO } from "../features/demo/mode";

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

export const BACKEND_URL = IS_DEMO ? "" : getBackendUrl();

async function getStoredToken(): Promise<string | null> {
  const key = "playbook_auth_session_v1";
  const value = await AsyncStorage.getItem(key);
  if (!value) return null;
  try {
    return (JSON.parse(value) as { token?: string }).token ?? null;
  } catch {
    return null;
  }
}

async function authorizedHeaders(extra?: Record<string, string>) {
  const token = await getStoredToken();
  return {
    ...(extra || {}),
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
  };
}

export async function apiGet<T>(path: string): Promise<T> {
  if (IS_DEMO) throw new Error("L'API n'est pas disponible dans la démo");
  const res = await fetch(`${BACKEND_URL}${path}`, {
    headers: await authorizedHeaders(),
  });
  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(`API ${res.status}: ${text || "Erreur"}`);
  }
  return (await res.json()) as T;
}

export async function apiPost<T>(path: string, body: unknown): Promise<T> {
  if (IS_DEMO) throw new Error("L'API n'est pas disponible dans la démo");
  const res = await fetch(`${BACKEND_URL}${path}`, {
    method: "POST",
    headers: await authorizedHeaders({ "Content-Type": "application/json" }),
    body: JSON.stringify(body),
  });
  const text = await res.text();
  const data = text ? JSON.parse(text) : {};
  if (!res.ok) {
    throw new Error(data.detail || `API ${res.status}: Erreur`);
  }
  return data as T;
}
