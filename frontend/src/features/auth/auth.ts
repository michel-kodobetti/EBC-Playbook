import AsyncStorage from "@react-native-async-storage/async-storage";

import { BACKEND_URL } from "../../lib/api";
import { IS_DEMO } from "../demo/mode";

export type AuthUser = {
  _id: string;
  email: string;
  display_name: string;
  role: "player" | "coach" | "admin";
  team_id: string | null;
};

export type AuthSession = {
  token: string;
  user: AuthUser;
};

const SESSION_KEY = "playbook_auth_session_v1";

async function saveValue(key: string, value: string) {
  await AsyncStorage.setItem(key, value);
}

async function loadValue(key: string) {
  return AsyncStorage.getItem(key);
}

async function removeValue(key: string) {
  await AsyncStorage.removeItem(key);
}

export async function getStoredSession(): Promise<AuthSession | null> {
  const value = await loadValue(SESSION_KEY);
  return value ? (JSON.parse(value) as AuthSession) : null;
}

export async function saveSession(session: AuthSession) {
  await saveValue(SESSION_KEY, JSON.stringify(session));
}

export async function clearSession() {
  await removeValue(SESSION_KEY);
}

async function authRequest(path: string, body: Record<string, unknown>) {
  if (IS_DEMO) throw new Error("Les comptes ne sont pas disponibles dans la démo");
  const res = await fetch(`${BACKEND_URL}/api/auth/${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const text = await res.text();
  const data = text ? JSON.parse(text) : {};
  if (!res.ok) {
    throw new Error(data.detail || "Impossible de continuer");
  }
  return data as AuthSession;
}

export function login(email: string, password: string) {
  return authRequest("login", { email, password });
}

export function register(input: {
  email: string;
  password: string;
  display_name: string;
  role: "player" | "coach" | "admin";
  team_code?: string;
}) {
  return authRequest("register", input);
}
