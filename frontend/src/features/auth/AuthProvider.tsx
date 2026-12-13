import React, { createContext, useContext, useEffect, useMemo, useState } from "react";
import { ActivityIndicator, View } from "react-native";

import {
  AuthSession,
  AuthUser,
  clearSession,
  getStoredSession,
  saveSession,
} from "./auth";
import { flushPendingAttempts } from "../quiz/offline";
import { IS_DEMO } from "../demo/mode";

type AuthContextValue = {
  session: AuthSession | null;
  user: AuthUser | null;
  setSession: (session: AuthSession | null) => Promise<void>;
  signOut: () => Promise<void>;
};

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [session, setSessionState] = useState<AuthSession | null>(null);
  const [loading, setLoading] = useState(!IS_DEMO);

  useEffect(() => {
    if (IS_DEMO) return;
    getStoredSession()
      .then(setSessionState)
      .finally(() => setLoading(false));
    flushPendingAttempts().catch(() => undefined);
  }, []);

  const setSession = async (next: AuthSession | null) => {
    if (next) await saveSession(next);
    else await clearSession();
    setSessionState(next);
  };

  const value = useMemo<AuthContextValue>(
    () => ({
      session,
      user: session?.user ?? null,
      setSession,
      signOut: () => setSession(null),
    }),
    [session]
  );

  if (loading) {
    return (
      <View style={{ flex: 1, alignItems: "center", justifyContent: "center" }}>
        <ActivityIndicator />
      </View>
    );
  }

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error("useAuth doit etre utilise dans AuthProvider");
  return context;
}
