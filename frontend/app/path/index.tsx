import React, { useEffect, useMemo, useState } from "react";
import {
  ActivityIndicator,
  Pressable,
  RefreshControl,
  ScrollView,
  StyleSheet,
  Text,
  View,
} from "react-native";
import { Ionicons } from "@expo/vector-icons";
import { Redirect, useRouter } from "expo-router";

import { Screen } from "../../src/components/Screen";
import { SectionHeader } from "../../src/components/SectionHeader";
import { colors } from "../../src/theme/colors";
import { getLearningPath } from "../../src/features/path/api";
import { generateQuiz } from "../../src/features/quiz/api";
import { useQuizStore } from "../../src/features/quiz/store";
import type { LearningPathResponse, LearningStep } from "../../src/features/path/api";
import { useAuth } from "../../src/features/auth/AuthProvider";
import { IS_DEMO } from "../../src/features/demo/mode";

function catLabel(cat?: string) {
  if (cat === "defense") return "Défense";
  if (cat === "offense") return "Attaque";
  if (cat === "inbound") return "Remises";
  return "Mix";
}

export default function PathIndex() {
  const router = useRouter();
  const { user } = useAuth();
  const start = useQuizStore((s) => s.start);

  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [data, setData] = useState<LearningPathResponse | null>(null);

  const load = async (mode: "init" | "refresh") => {
    if (mode === "refresh") setRefreshing(true);
    else setLoading(true);
    setError(null);

    try {
      if (!user) throw new Error("Connecte-toi pour afficher ton parcours");
      const uid = user._id;
      const res = await getLearningPath(uid);
      setData(res);
    } catch (e: any) {
      setError(e?.message || String(e));
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => {
    load("init");
  }, [user]);

  const steps = useMemo(() => data?.next_steps || [], [data]);

  if (IS_DEMO) return <Redirect href="/learn" />;

  return (
    <Screen>
      <SectionHeader
        title="Parcours"
        subtitle="Des missions adaptées à ton niveau. Fais-les dans l’ordre et tu vas progresser vite."
      />

      {loading ? (
        <View style={styles.center}>
          <ActivityIndicator color={colors.primary} />
          <Text style={styles.muted}>Chargement…</Text>
        </View>
      ) : error ? (
        <View style={styles.center}>
          <Text style={styles.title}>Oups</Text>
          <Text style={styles.muted}>{error}</Text>
          <Pressable style={styles.primaryBtn} onPress={() => load("refresh")}>
            <Text style={styles.primaryText}>Réessayer</Text>
          </Pressable>
        </View>
      ) : (
        <ScrollView
          contentContainerStyle={styles.content}
          refreshControl={
            <RefreshControl
              refreshing={refreshing}
              onRefresh={() => load("refresh")}
              tintColor={colors.primary}
            />
          }
        >
          <View style={styles.card}>
            <View style={styles.cardTop}>
              <Text style={styles.cardTitle}>Ton niveau actuel</Text>
              <View style={styles.pill}>
                <Text style={styles.pillText}>N{data?.current_level ?? 1}</Text>
              </View>
            </View>
            <Text style={styles.muted}>
              Tu montes de niveau quand tu es solide (et régulier) sur le niveau d’en dessous.
            </Text>
          </View>

          <View style={styles.card}>
            <Text style={styles.cardTitle}>Prochaines missions</Text>
            <View style={styles.steps}>
              {steps.map((s: LearningStep, idx: number) => {
                if (s.type === "learn") {
                  return (
                    <View key={`${idx}-${s.title}`} style={styles.stepItem}>
                      <View style={styles.stepTop}>
                        <View style={styles.stepIcon}>
                          <Ionicons name="book" size={18} color={colors.primary2} />
                        </View>
                        <Text style={styles.stepTitle}>{s.title}</Text>
                      </View>
                      <Text style={styles.stepReason}>{s.reason}</Text>
                      <Pressable
                        style={styles.stepBtn}
                        onPress={() => router.push({ pathname: "/learn/[id]", params: { id: s.play_id } })}
                      >
                        <Ionicons name="open" size={18} color={colors.text} />
                        <Text style={styles.stepBtnText}>Ouvrir la fiche</Text>
                      </Pressable>
                    </View>
                  );
                }

                // quiz
                return (
                  <View key={`${idx}-${s.title}`} style={styles.stepItem}>
                    <View style={styles.stepTop}>
                      <View style={styles.stepIcon}>
                        <Ionicons name="help-circle" size={18} color={colors.primary2} />
                      </View>
                      <Text style={styles.stepTitle}>{s.title}</Text>
                    </View>
                    <Text style={styles.stepReason}>{s.reason}</Text>

                    <Pressable
                      style={styles.stepBtnPrimary}
                      onPress={async () => {
                        const level = (s.level ?? 1) as 1 | 2 | 3;
                        const category = s.category;
                        const mode = s.mode === "theme" ? "theme" : undefined;
                        const res = await generateQuiz(level, category, mode);
                        start(level, res.quiz.questions, category || null);
                        router.push("/quiz/run");
                      }}
                    >
                      <Ionicons name="play" size={18} color={colors.bg} />
                      <Text style={styles.stepBtnPrimaryText}>
                        Lancer le quiz ({catLabel(s.category)} · N{s.level})
                      </Text>
                    </Pressable>
                  </View>
                );
              })}
            </View>
          </View>
        </ScrollView>
      )}
    </Screen>
  );
}

const styles = StyleSheet.create({
  content: {
    padding: 16,
    paddingBottom: 28,
    gap: 12,
  },
  center: {
    flex: 1,
    padding: 16,
    alignItems: "center",
    justifyContent: "center",
    gap: 12,
  },
  title: {
    color: colors.text,
    fontWeight: "900",
    fontSize: 18,
  },
  muted: {
    color: colors.muted,
    textAlign: "center",
  },
  primaryBtn: {
    marginTop: 8,
    backgroundColor: colors.primary,
    borderRadius: 12,
    minHeight: 44,
    paddingHorizontal: 16,
    alignItems: "center",
    justifyContent: "center",
  },
  primaryText: {
    color: colors.bg,
    fontWeight: "900",
  },
  card: {
    backgroundColor: colors.card,
    borderColor: colors.border,
    borderWidth: 1,
    borderRadius: 18,
    padding: 16,
    gap: 10,
  },
  cardTop: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
    gap: 10,
  },
  cardTitle: {
    color: colors.text,
    fontWeight: "900",
    fontSize: 16,
  },
  pill: {
    backgroundColor: colors.card2,
    borderColor: colors.border,
    borderWidth: 1,
    borderRadius: 999,
    paddingHorizontal: 10,
    paddingVertical: 6,
  },
  pillText: {
    color: colors.text,
    fontWeight: "900",
    fontSize: 12,
  },
  steps: {
    gap: 12,
  },
  stepItem: {
    backgroundColor: colors.card2,
    borderColor: colors.border,
    borderWidth: 1,
    borderRadius: 16,
    padding: 12,
    gap: 8,
  },
  stepTop: {
    flexDirection: "row",
    alignItems: "center",
    gap: 10,
  },
  stepIcon: {
    width: 36,
    height: 36,
    borderRadius: 18,
    backgroundColor: "rgba(103,209,181,0.12)",
    borderWidth: 1,
    borderColor: "rgba(103,209,181,0.25)",
    alignItems: "center",
    justifyContent: "center",
  },
  stepTitle: {
    flex: 1,
    color: colors.text,
    fontWeight: "900",
    fontSize: 14,
  },
  stepReason: {
    color: colors.muted,
    fontWeight: "700",
    lineHeight: 18,
  },
  stepBtn: {
    marginTop: 2,
    minHeight: 44,
    borderRadius: 14,
    borderWidth: 1,
    borderColor: colors.border,
    backgroundColor: colors.card,
    paddingHorizontal: 12,
    alignItems: "center",
    justifyContent: "center",
    flexDirection: "row",
    gap: 10,
  },
  stepBtnText: {
    color: colors.text,
    fontWeight: "900",
  },
  stepBtnPrimary: {
    marginTop: 2,
    minHeight: 48,
    borderRadius: 14,
    backgroundColor: colors.primary,
    paddingHorizontal: 12,
    alignItems: "center",
    justifyContent: "center",
    flexDirection: "row",
    gap: 10,
  },
  stepBtnPrimaryText: {
    color: colors.bg,
    fontWeight: "900",
  },
});
