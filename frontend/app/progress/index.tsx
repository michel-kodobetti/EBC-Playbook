import React, { useCallback, useEffect, useMemo, useState } from "react";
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
import { useIsFocused } from "@react-navigation/native";

import { Screen } from "../../src/components/Screen";
import { SectionHeader } from "../../src/components/SectionHeader";
import { colors } from "../../src/theme/colors";
import { getProgressOverview } from "../../src/features/progress/api";
import { getQuizAttempts } from "../../src/features/progress/history";
import type { QuizAttempt } from "../../src/features/progress/history";
import type { ProgressOverview } from "../../src/features/progress/api";
import { useAuth } from "../../src/features/auth/AuthProvider";
import { IS_DEMO } from "../../src/features/demo/mode";

function formatSec(sec: number) {
  const s = Math.round(sec);
  const m = Math.floor(s / 60);
  const r = s % 60;
  if (m <= 0) return `${s}s`;
  return `${m}m${String(r).padStart(2, "0")}`;
}

function StatCard({
  label,
  value,
  icon,
}: {
  label: string;
  value: string;
  icon: React.ComponentProps<typeof Ionicons>["name"];
}) {
  return (
    <View style={styles.statCard}>
      <Ionicons name={icon} size={18} color={colors.primary2} />
      <Text style={styles.statValue}>{value}</Text>
      <Text style={styles.statLabel}>{label}</Text>
    </View>
  );
}

export default function ProgressIndex() {
  const { user } = useAuth();
  const isFocused = useIsFocused();
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [overview, setOverview] = useState<ProgressOverview | null>(null);
  const [attempts, setAttempts] = useState<QuizAttempt[]>([]);

  const load = useCallback(async (mode: "init" | "refresh") => {
    if (mode === "refresh") setRefreshing(true);
    else setLoading(true);

    setError(null);
    try {
      if (!IS_DEMO && !user) throw new Error("Connecte-toi pour voir ta progression");
      const uid = user?._id ?? "demo";
      const [ov, at] = await Promise.all([
        getProgressOverview(uid),
        getQuizAttempts(uid, 30),
      ]);
      setOverview(ov);
      setAttempts(at.attempts || []);
    } catch (e: any) {
      setError(e?.message || String(e));
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }, [user]);

  useEffect(() => {
    if (isFocused) load("init");
  }, [load, isFocused]);

  const badgeList = (overview?.badges || []) as string[];

  const levelStats = useMemo(() => {
    const by = overview?.stats?.by_level;
    return {
      l1: by?.["1"],
      l2: by?.["2"],
      l3: by?.["3"],
    };
  }, [overview]);

  return (
    <Screen>
      <SectionHeader
        title="Ta progression"
        subtitle="Badges, stats et historique. Objectif: monter en niveau comme un boss."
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
          <View style={styles.row}>
            <StatCard
              icon="sparkles"
              label="Quiz faits"
              value={String(overview?.stats?.attempts ?? 0)}
            />
            <StatCard
              icon="flame"
              label="Série"
              value={String(overview?.streak?.current ?? 0)}
            />
            <StatCard
              icon="trophy"
              label="Meilleure série"
              value={String(overview?.streak?.best ?? 0)}
            />
          </View>

          <View style={styles.row}>
            <StatCard
              icon="stats-chart"
              label="Score moyen"
              value={(overview?.stats?.avg_score ?? 0).toFixed(1) + "/10"}
            />
            <StatCard
              icon="timer"
              label="Temps moyen"
              value={formatSec(overview?.stats?.avg_time_sec ?? 0)}
            />
            <StatCard
              icon="medal"
              label="Best score"
              value={String(Math.round((overview?.stats?.best_score ?? 0) * 10) / 10) + "/10"}
            />
          </View>

          <View style={styles.card}>
            <Text style={styles.cardTitle}>Badges</Text>
            {badgeList.length ? (
              <View style={styles.badgesWrap}>
                {badgeList.map((b) => (
                  <View key={b} style={styles.badgeChip}>
                    <Text style={styles.badgeText}>{b}</Text>
                  </View>
                ))}
              </View>
            ) : (
              <Text style={styles.muted}>
                Pas encore. Gagne des quiz pour débloquer des badges (ex: Victoires x3, Boss Défense…).
              </Text>
            )}
          </View>

          <View style={styles.card}>
            <Text style={styles.cardTitle}>Par niveau</Text>
            <View style={styles.levelRow}>
              <View style={styles.levelPill}>
                <Text style={styles.levelPillTitle}>N1</Text>
                <Text style={styles.levelPillSub}>
                  {(levelStats.l1?.attempts ?? 0)} quiz · {((levelStats.l1?.accuracy ?? 0) * 100).toFixed(0)}%
                </Text>
              </View>
              <View style={styles.levelPill}>
                <Text style={styles.levelPillTitle}>N2</Text>
                <Text style={styles.levelPillSub}>
                  {(levelStats.l2?.attempts ?? 0)} quiz · {((levelStats.l2?.accuracy ?? 0) * 100).toFixed(0)}%
                </Text>
              </View>
              <View style={styles.levelPill}>
                <Text style={styles.levelPillTitle}>N3</Text>
                <Text style={styles.levelPillSub}>
                  {(levelStats.l3?.attempts ?? 0)} quiz · {((levelStats.l3?.accuracy ?? 0) * 100).toFixed(0)}%
                </Text>
              </View>
            </View>
          </View>

          <View style={styles.card}>
            <Text style={styles.cardTitle}>Historique (30 derniers)</Text>
            {attempts.length ? (
              <View style={styles.history}>
                {attempts.map((a) => (
                  <View key={a._id} style={styles.historyItem}>
                    <View style={styles.historyTop}>
                      <Text style={styles.historyTitle}>Niveau {a.level}</Text>
                      <Text style={styles.historyScore}>{a.score}/{a.question_ids.length}</Text>
                    </View>
                    <Text style={styles.historyMeta}>
                      Temps: {formatSec(a.duration_sec)} · Série: {a.streak_after}
                    </Text>
                  </View>
                ))}
              </View>
            ) : (
              <Text style={styles.muted}>Fais ton premier quiz et reviens ici.</Text>
            )}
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
  row: {
    flexDirection: "row",
    gap: 10,
  },
  statCard: {
    flex: 1,
    backgroundColor: colors.card,
    borderColor: colors.border,
    borderWidth: 1,
    borderRadius: 16,
    padding: 12,
    minHeight: 92,
    gap: 6,
  },
  statValue: {
    color: colors.text,
    fontWeight: "900",
    fontSize: 22,
  },
  statLabel: {
    color: colors.muted,
    fontWeight: "700",
    fontSize: 12,
  },
  card: {
    backgroundColor: colors.card,
    borderColor: colors.border,
    borderWidth: 1,
    borderRadius: 18,
    padding: 16,
    gap: 10,
  },
  cardTitle: {
    color: colors.text,
    fontWeight: "900",
    fontSize: 16,
  },
  badgesWrap: {
    flexDirection: "row",
    flexWrap: "wrap",
    gap: 8,
  },
  badgeChip: {
    backgroundColor: colors.card2,
    borderColor: colors.border,
    borderWidth: 1,
    borderRadius: 999,
    paddingHorizontal: 10,
    paddingVertical: 8,
  },
  badgeText: {
    color: colors.text,
    fontWeight: "900",
    fontSize: 12,
  },
  levelRow: {
    flexDirection: "row",
    gap: 10,
  },
  levelPill: {
    flex: 1,
    backgroundColor: colors.card2,
    borderColor: colors.border,
    borderWidth: 1,
    borderRadius: 16,
    padding: 12,
    gap: 6,
  },
  levelPillTitle: {
    color: colors.text,
    fontWeight: "900",
  },
  levelPillSub: {
    color: colors.muted,
    fontWeight: "700",
    fontSize: 12,
  },
  history: {
    gap: 10,
  },
  historyItem: {
    backgroundColor: colors.card2,
    borderColor: colors.border,
    borderWidth: 1,
    borderRadius: 16,
    padding: 12,
    gap: 6,
  },
  historyTop: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
  },
  historyTitle: {
    color: colors.text,
    fontWeight: "900",
  },
  historyScore: {
    color: colors.primary2,
    fontWeight: "900",
  },
  historyMeta: {
    color: colors.muted,
    fontWeight: "700",
    fontSize: 12,
  },
});
