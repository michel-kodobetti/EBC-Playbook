import React, { useState } from "react";
import {
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  View,
} from "react-native";
import { Ionicons } from "@expo/vector-icons";
import { Redirect } from "expo-router";

import { Screen } from "../src/components/Screen";
import { colors } from "../src/theme/colors";
import { useAuth } from "../src/features/auth/AuthProvider";
import { login, register } from "../src/features/auth/auth";
import { showAlert } from "../src/lib/alert";
import { IS_DEMO } from "../src/features/demo/mode";

export default function AccountScreen() {
  const { session, user, setSession, signOut } = useAuth();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [displayName, setDisplayName] = useState("");
  const [teamCode, setTeamCode] = useState("");
  const [role, setRole] = useState<"player" | "coach">("player");
  const [loading, setLoading] = useState(false);

  if (IS_DEMO) return <Redirect href="/learn" />;

  if (session && user) {
    return (
      <Screen>
        <ScrollView contentContainerStyle={styles.container}>
          <View style={styles.profileCard}>
            <View style={styles.avatar}>
              <Ionicons name="person" size={30} color={colors.primary} />
            </View>
            <Text style={styles.title}>{user.display_name}</Text>
            <Text style={styles.muted}>{user.email}</Text>
            <Text style={styles.role}>{user.role === "coach" ? "Entraineur" : "Joueur"}</Text>
          </View>
          <Pressable style={styles.secondaryBtn} onPress={() => signOut()}>
            <Text style={styles.secondaryText}>Se deconnecter</Text>
          </Pressable>
        </ScrollView>
      </Screen>
    );
  }

  const submit = async () => {
    setLoading(true);
    try {
      const next =
        mode === "login"
          ? await login(email, password)
          : await register({
              email,
              password,
              display_name: displayName,
              role,
              team_code: teamCode || undefined,
            });
      await setSession(next);
    } catch (error: unknown) {
      showAlert("Erreur", error instanceof Error ? error.message : "Connexion impossible");
    } finally {
      setLoading(false);
    }
  };

  return (
    <Screen>
      <ScrollView contentContainerStyle={styles.container}>
        <Text style={styles.title}>{mode === "login" ? "Connexion" : "Creer mon compte"}</Text>
        {mode === "register" ? (
          <TextInput
            value={displayName}
            onChangeText={setDisplayName}
            placeholder="Prenom"
            placeholderTextColor={colors.muted}
            style={styles.input}
          />
        ) : null}
        <TextInput
          value={email}
          onChangeText={setEmail}
          placeholder="Email"
          autoCapitalize="none"
          keyboardType="email-address"
          placeholderTextColor={colors.muted}
          style={styles.input}
        />
        <TextInput
          value={password}
          onChangeText={setPassword}
          placeholder="Mot de passe"
          secureTextEntry
          placeholderTextColor={colors.muted}
          style={styles.input}
        />
        {mode === "register" ? (
          <>
            <TextInput
              value={teamCode}
              onChangeText={setTeamCode}
              placeholder="Code equipe (facultatif)"
              autoCapitalize="characters"
              placeholderTextColor={colors.muted}
              style={styles.input}
            />
            <View style={styles.roles}>
              <Pressable
                style={[styles.roleBtn, role === "player" ? styles.roleActive : null]}
                onPress={() => setRole("player")}
              >
                <Text style={styles.roleText}>Joueur</Text>
              </Pressable>
              <Pressable
                style={[styles.roleBtn, role === "coach" ? styles.roleActive : null]}
                onPress={() => setRole("coach")}
              >
                <Text style={styles.roleText}>Entraineur</Text>
              </Pressable>
            </View>
          </>
        ) : null}
        <Pressable style={styles.primaryBtn} onPress={submit} disabled={loading}>
          <Text style={styles.primaryText}>
            {loading ? "Veuillez patienter..." : mode === "login" ? "Se connecter" : "Creer mon compte"}
          </Text>
        </Pressable>
        <Pressable
          style={styles.link}
          onPress={() => setMode((current) => (current === "login" ? "register" : "login"))}
        >
          <Text style={styles.linkText}>
            {mode === "login" ? "Pas encore de compte ?" : "J'ai deja un compte"}
          </Text>
        </Pressable>
      </ScrollView>
    </Screen>
  );
}

const styles = StyleSheet.create({
  container: { padding: 16, gap: 12 },
  profileCard: {
    alignItems: "center",
    backgroundColor: colors.card,
    borderColor: colors.border,
    borderWidth: 1,
    borderRadius: 18,
    padding: 20,
    gap: 8,
  },
  avatar: {
    width: 64,
    height: 64,
    borderRadius: 32,
    backgroundColor: colors.card2,
    alignItems: "center",
    justifyContent: "center",
  },
  title: { color: colors.text, fontSize: 22, fontWeight: "900", textAlign: "center" },
  muted: { color: colors.muted },
  role: { color: colors.primary2, fontWeight: "800" },
  input: {
    minHeight: 52,
    borderRadius: 14,
    borderWidth: 1,
    borderColor: colors.border,
    backgroundColor: colors.card,
    color: colors.text,
    paddingHorizontal: 14,
  },
  roles: { flexDirection: "row", gap: 10 },
  roleBtn: {
    flex: 1,
    minHeight: 48,
    borderRadius: 14,
    borderWidth: 1,
    borderColor: colors.border,
    backgroundColor: colors.card,
    alignItems: "center",
    justifyContent: "center",
  },
  roleActive: { borderColor: colors.primary },
  roleText: { color: colors.text, fontWeight: "800" },
  primaryBtn: {
    minHeight: 52,
    borderRadius: 14,
    backgroundColor: colors.primary,
    alignItems: "center",
    justifyContent: "center",
  },
  primaryText: { color: colors.bg, fontWeight: "900" },
  secondaryBtn: {
    minHeight: 52,
    borderRadius: 14,
    borderWidth: 1,
    borderColor: colors.border,
    backgroundColor: colors.card,
    alignItems: "center",
    justifyContent: "center",
  },
  secondaryText: { color: colors.text, fontWeight: "900" },
  link: { minHeight: 44, alignItems: "center", justifyContent: "center" },
  linkText: { color: colors.primary2, fontWeight: "800" },
});
