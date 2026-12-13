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
import type { QuizCategory } from "../../src/features/quiz/types";
import { IS_DEMO } from "../../src/features/demo/mode";

function LevelCard({
  level,
  title,
  subtitle,
  selected,
  onPress,
}: {
  level: 1 | 2 | 3;
  title: string;
  subtitle: string;
  selected: boolean;
  onPress: () => void;
}) {
  return (
    <Pressable
      style={[styles.levelCard, selected ? styles.levelCardSelected : null]}
      onPress={onPress}
      accessibilityRole="button"
    >
      <View style={styles.levelTop}>
        <View style={styles.levelChip}>
          <Text style={styles.levelChipText}>Niveau {level}</Text>
        </View>
        <Ionicons
          name={selected ? "chevron-up" : "chevron-down"}
          size={18}
          color={colors.muted}
        />
      </View>
      <Text style={styles.levelTitle}>{title}</Text>
      <Text style={styles.levelSub}>{subtitle}</Text>
    </Pressable>
  );
}

function ModeButton({
  title,
  subtitle,
  onPress,
  loading,
  variant,
  disabled,
}: {
  title: string;
  subtitle: string;
  onPress: () => void;
  loading: boolean;
  variant: "normal" | "boss";
  disabled: boolean;
}) {
  return (
    <Pressable
      style={[variant === "boss" ? styles.modeBtnBoss : styles.modeBtn, disabled ? styles.modeBtnDisabled : null]}
      onPress={onPress}
      disabled={disabled}
      accessibilityRole="button"
    >
      <View style={styles.modeBtnTop}>
        <Text style={styles.modeBtnTitle}>{title}</Text>
        {loading ? <ActivityIndicator color={colors.primary} /> : null}
      </View>
      <Text style={styles.modeBtnSub}>{subtitle}</Text>
    </Pressable>
  );
}

export default function QuizIndex() {
  const router = useRouter();
  const start = useQuizStore((s) => s.start);

  const [selectedLevel, setSelectedLevel] = useState<1 | 2 | 3 | null>(null);
  const [loadingLevel, setLoadingLevel] = useState<1 | 2 | 3 | null>(null);
  const [loadingModeKey, setLoadingModeKey] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const startQuiz = async (level: 1 | 2 | 3, category?: QuizCategory) => {
    setError(null);
    setLoadingLevel(level);
    setLoadingModeKey(`${level}-${category || "mix"}`);
    try {
      const res = await generateQuiz(level, category, category ? "theme" : undefined);
      start(level, res.quiz.questions, category || null);
      router.push("/quiz/run");
    } catch (e: any) {
      setError(e?.message || String(e));
    } finally {
      setLoadingLevel(null);
      setLoadingModeKey(null);
    }
  };

  return (
    <Screen>
      <SectionHeader
        title="Quiz"
        subtitle={IS_DEMO
          ? "Entraîne-toi avec les questions du playbook, en mix ou par thème."
          : "Choisis ton niveau, puis lance un quiz mix (mélangé) OU un quiz par thème (Défense/Attaque/Remises)."}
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

        <View style={styles.levelBlock}>
          <LevelCard
            level={1}
            title="Rookie"
            subtitle="Tu bosses les bases."
            selected={selectedLevel === 1}
            onPress={() => setSelectedLevel((cur) => (cur === 1 ? null : 1))}
          />
          {selectedLevel === 1 ? (
            <View style={styles.modeRow}>
              <ModeButton
                title="Mix"
                subtitle="Jusqu'à 10 questions"
                onPress={() => startQuiz(1)}
                loading={loadingModeKey === "1-mix"}
                variant="normal"
                disabled={loadingLevel !== null}
              />
              <ModeButton
                title="Défense"
                subtitle={IS_DEMO ? "Jusqu'à 10 questions" : "N1"}
                onPress={() => startQuiz(1, "defense")}
                loading={loadingModeKey === "1-defense"}
                variant="normal"
                disabled={loadingLevel !== null}
              />
              <ModeButton
                title="Attaque"
                subtitle={IS_DEMO ? "Jusqu'à 10 questions" : "N1"}
                onPress={() => startQuiz(1, "offense")}
                loading={loadingModeKey === "1-offense"}
                variant="normal"
                disabled={loadingLevel !== null}
              />
              <ModeButton
                title="Remises"
                subtitle={IS_DEMO ? "Jusqu'à 10 questions" : "N1"}
                onPress={() => startQuiz(1, "inbound")}
                loading={loadingModeKey === "1-inbound"}
                variant="normal"
                disabled={loadingLevel !== null}
              />
            </View>
          ) : null}
        </View>

        <View style={styles.levelBlock}>
          <LevelCard
            level={2}
            title="Confirmé"
            subtitle="Tu retiens les rôles et les consignes."
            selected={selectedLevel === 2}
            onPress={() => setSelectedLevel((cur) => (cur === 2 ? null : 2))}
          />
          {selectedLevel === 2 ? (
            <View style={styles.modeRow}>
              <ModeButton
                title="Mix"
                subtitle="Jusqu'à 10 questions"
                onPress={() => startQuiz(2)}
                loading={loadingModeKey === "2-mix"}
                variant="normal"
                disabled={loadingLevel !== null}
              />
              <ModeButton
                title="Défense"
                subtitle={IS_DEMO ? "Jusqu'à 10 questions" : "N2"}
                onPress={() => startQuiz(2, "defense")}
                loading={loadingModeKey === "2-defense"}
                variant="normal"
                disabled={loadingLevel !== null}
              />
              <ModeButton
                title="Attaque"
                subtitle={IS_DEMO ? "Jusqu'à 10 questions" : "N2"}
                onPress={() => startQuiz(2, "offense")}
                loading={loadingModeKey === "2-offense"}
                variant="normal"
                disabled={loadingLevel !== null}
              />
              <ModeButton
                title="Remises"
                subtitle={IS_DEMO ? "Jusqu'à 10 questions" : "N2"}
                onPress={() => startQuiz(2, "inbound")}
                loading={loadingModeKey === "2-inbound"}
                variant="normal"
                disabled={loadingLevel !== null}
              />
            </View>
          ) : null}
        </View>

        <View style={styles.levelBlock}>
          <LevelCard
            level={3}
            title="Boss"
            subtitle="Le mode qui débloque les badges de thème."
            selected={selectedLevel === 3}
            onPress={() => setSelectedLevel((cur) => (cur === 3 ? null : 3))}
          />
          {selectedLevel === 3 ? (
            <View style={styles.modeRow}>
              <ModeButton
                title="Mix"
                subtitle="Jusqu'à 10 questions"
                onPress={() => startQuiz(3)}
                loading={loadingModeKey === "3-mix"}
                variant="boss"
                disabled={loadingLevel !== null}
              />
              <ModeButton
                title="Défense"
                subtitle={IS_DEMO ? "Jusqu'à 10 questions" : "Boss"}
                onPress={() => startQuiz(3, "defense")}
                loading={loadingModeKey === "3-defense"}
                variant="boss"
                disabled={loadingLevel !== null}
              />
              <ModeButton
                title="Attaque"
                subtitle={IS_DEMO ? "Jusqu'à 10 questions" : "Boss"}
                onPress={() => startQuiz(3, "offense")}
                loading={loadingModeKey === "3-offense"}
                variant="boss"
                disabled={loadingLevel !== null}
              />
              <ModeButton
                title="Remises"
                subtitle={IS_DEMO ? "Jusqu'à 10 questions" : "Boss"}
                onPress={() => startQuiz(3, "inbound")}
                loading={loadingModeKey === "3-inbound"}
                variant="boss"
                disabled={loadingLevel !== null}
              />
            </View>
          ) : null}
        </View>

        <View style={styles.tipBox}>
          <Ionicons name="bulb" size={18} color={colors.primary2} />
          <Text style={styles.tipText}>
            Astuce: sélectionne un niveau, puis choisis ton mode. Pour les badges “Boss Défense/Attaque/Remises”, réussis 2 quiz Boss sur le même thème.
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
  levelBlock: {
    gap: 10,
  },
  modeRow: {
    flexDirection: "row",
    flexWrap: "wrap",
    gap: 10,
  },
  modeBtn: {
    flexBasis: "48%",
    flexGrow: 1,
    backgroundColor: colors.card2,
    borderColor: colors.border,
    borderWidth: 1,
    borderRadius: 16,
    padding: 12,
    minHeight: 70,
    justifyContent: "center",
    gap: 4,
  },
  modeBtnBoss: {
    flexBasis: "48%",
    flexGrow: 1,
    backgroundColor: "rgba(245,107,60,0.12)",
    borderColor: "rgba(245,107,60,0.35)",
    borderWidth: 1,
    borderRadius: 16,
    padding: 12,
    minHeight: 70,
    justifyContent: "center",
    gap: 4,
  },
  modeBtnTitle: {
    color: colors.text,
    fontWeight: "900",
  },
  modeBtnSub: {
    color: colors.muted,
    fontWeight: "700",
    fontSize: 12,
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
  levelCardSelected: {
    borderColor: colors.primary,
  },
  modeBtnDisabled: {
    opacity: 0.55,
  },
  modeBtnTop: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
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
