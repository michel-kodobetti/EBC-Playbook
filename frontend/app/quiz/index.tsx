import React, { useState } from "react";
import {
  ActivityIndicator,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  View,
} from "react-native";
import { useRouter } from "expo-router";
import { Ionicons } from "@expo/vector-icons";

import { Screen } from "../../src/components/Screen";
import { SectionHeader } from "../../src/components/SectionHeader";
import { colors } from "../../src/theme/colors";
import { generateQuiz } from "../../src/features/quiz/api";
import { useQuizStore } from "../../src/features/quiz/store";

function LevelCard({
  level,
  title,
  subtitle,
  onPress,
  loading,
}: {
  level: 1 | 2 | 3;
  title: string;
  subtitle: string;
  onPress: () => void;
  loading: boolean;
}) {
  return (
    <Pressable style={styles.levelCard} onPress={onPress} accessibilityRole="button">
      <View style={styles.levelTop}>
        <View style={styles.levelChip}>
          <Text style={styles.levelChipText}>Niveau {level}</Text>
        </View>
        {loading ? (
          <ActivityIndicator color={colors.primary} />
        ) : (
          <Ionicons name="chevron-forward" size={18} color={colors.muted} />
        )}
      </View>
      <Text style={styles.levelTitle}>{title}</Text>
      <Text style={styles.levelSub}>{subtitle}</Text>
    </Pressable>
  );
}

export default function QuizIndex() {
  const router = useRouter();
  const start = useQuizStore((s) => s.start);

  const [loadingLevel, setLoadingLevel] = useState<1 | 2 | 3 | null>(null);
  const [error, setError] = useState<string | null>(null);

  const startQuiz = async (level: 1 | 2 | 3) => {
    setError(null);
    setLoadingLevel(level);
    try {
      const res = await generateQuiz(level);
      start(level, res.quiz.questions);
      router.push("/quiz/run");
    } catch (e: any) {
      setError(e?.message || String(e));
    } finally {
      setLoadingLevel(null);
    }
  };

  return (
    <Screen>
      <SectionHeader
        title="Quiz"
        subtitle="10 questions. Mix QCM + Vrai/Faux. Et tu vois la correction question par question."
      />

      <ScrollView
        contentContainerStyle={styles.container}
        showsVerticalScrollIndicator={false}
      >
        {error ? (
          <View style={styles.errorBox}>
            <Text style={styles.errorTitle}>Oups</Text>
            <Text style={styles.errorText}>{error}</Text>
          </View>
        ) : null}

        <LevelCard
          level={1}
          title="Rookie"
          subtitle="Objectif: connaître les bases (noms, objectifs, mots-clés)."
          onPress={() => startQuiz(1)}
          loading={loadingLevel === 1}
        />
        <LevelCard
          level={2}
          title="Confirmé"
          subtitle="Objectif: retenir les rôles et les consignes importantes."
          onPress={() => startQuiz(2)}
          loading={loadingLevel === 2}
        />
        <LevelCard
          level={3}
          title="Boss"
          subtitle="Objectif: répondre comme un coach (détails + situations)."
          onPress={() => startQuiz(3)}
          loading={loadingLevel === 3}
        />

        <View style={styles.tipBox}>
          <Ionicons name="bulb" size={18} color={colors.primary2} />
          <Text style={styles.tipText}>
            Astuce: lis la correction à chaque question, c’est ça qui te fait progresser vite.
          </Text>
        </View>
      </ScrollView>
    </Screen>
  );
}

const styles = StyleSheet.create({
  container: {
    padding: 16,
    paddingBottom: 28,
    gap: 12,
  },
  levelCard: {
    backgroundColor: colors.card,
    borderColor: colors.border,
    borderWidth: 1,
    borderRadius: 18,
    padding: 16,
    gap: 8,
    minHeight: 110,
  },
  levelTop: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
  },
  levelChip: {
    backgroundColor: colors.card2,
    borderColor: colors.border,
    borderWidth: 1,
    paddingHorizontal: 10,
    paddingVertical: 6,
    borderRadius: 999,
  },
  levelChipText: {
    color: colors.muted,
    fontWeight: "900",
    fontSize: 12,
  },
  levelTitle: {
    color: colors.text,
    fontSize: 18,
    fontWeight: "900",
  },
  levelSub: {
    color: colors.muted,
    fontSize: 13,
    lineHeight: 18,
  },
  tipBox: {
    marginTop: 4,
    backgroundColor: colors.card,
    borderColor: colors.border,
    borderWidth: 1,
    borderRadius: 16,
    padding: 14,
    flexDirection: "row",
    alignItems: "flex-start",
    gap: 10,
  },
  tipText: {
    flex: 1,
    color: colors.muted,
    fontWeight: "700",
    lineHeight: 19,
  },
  errorBox: {
    backgroundColor: "rgba(255,90,106,0.12)",
    borderColor: "rgba(255,90,106,0.35)",
    borderWidth: 1,
    borderRadius: 14,
    padding: 12,
    gap: 6,
  },
  errorTitle: {
    color: colors.text,
    fontWeight: "900",
  },
  errorText: {
    color: colors.muted,
    fontSize: 12,
  },
});
