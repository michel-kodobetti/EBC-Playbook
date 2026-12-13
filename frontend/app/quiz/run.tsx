import React, { useMemo, useState } from "react";
import {
  ActivityIndicator,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  View,
} from "react-native";
import { Stack, useRouter } from "expo-router";
import { Ionicons } from "@expo/vector-icons";

import { Screen } from "../../src/components/Screen";
import { colors } from "../../src/theme/colors";
import { useQuizStore } from "../../src/features/quiz/store";
import type { AnswerValue, QuestionPublic } from "../../src/features/quiz/types";
import { revealQuestion } from "../../src/features/quiz/reveal";
import { showAlert } from "../../src/lib/alert";
import { IS_DEMO } from "../../src/features/demo/mode";

function ChoiceButton({
  label,
  onPress,
  state,
}: {
  label: string;
  onPress: () => void;
  state: "idle" | "selected" | "correct" | "wrong";
}) {
  return (
    <Pressable
      onPress={onPress}
      style={[
        styles.choice,
        state === "selected" ? styles.choiceSelected : null,
        state === "correct" ? styles.choiceCorrect : null,
        state === "wrong" ? styles.choiceWrong : null,
      ]}
      accessibilityRole="button"
    >
      <Text style={styles.choiceText}>{label}</Text>
    </Pressable>
  );
}

function isAnswered(q: QuestionPublic, value: AnswerValue | undefined) {
  if (q.type === "true_false") return typeof value === "boolean";
  return typeof value === "string" && value.length > 0;
}

export default function QuizRun() {
  const router = useRouter();
  const {
    level,
    questions,
    index,
    answers,
    revealed,
    next,
    prev,
    reveal,
    reset,
  } = useQuizStore();

  const [revealLoading, setRevealLoading] = useState(false);
  const [revealError, setRevealError] = useState<string | null>(null);
  const [revealAnswer, setRevealAnswer] = useState<AnswerValue | null>(null);
  const [revealExplanation, setRevealExplanation] = useState<string | null>(null);

  const q = questions[index];
  const qid = q?._id;
  const userValue = qid ? answers[qid] : undefined;
  const isRevealed = qid ? !!revealed[qid] : false;

  // Reset reveal UI when question changes
  React.useEffect(() => {
    let active = true;
    setRevealError(null);
    setRevealAnswer(null);
    setRevealExplanation(null);
    setRevealLoading(false);
    if (IS_DEMO && qid && useQuizStore.getState().revealed[qid]) {
      revealQuestion(qid).then((response) => {
        if (!active) return;
        setRevealAnswer(response.correct_answer);
        setRevealExplanation(response.explanation || null);
      }).catch((error: unknown) => {
        if (active) setRevealError(error instanceof Error ? error.message : String(error));
      });
    }
    return () => { active = false; };
  }, [qid]);

  const progressLabel = useMemo(() => {
    if (!questions.length) return "";
    return `${index + 1} / ${questions.length}`;
  }, [index, questions.length]);

  if (!level || !questions.length || !q) {
    return (
      <Screen>
        <Stack.Screen options={{ title: "Quiz" }} />
        <View style={styles.center}>
          <Text style={styles.title}>Aucun quiz en cours</Text>
          <Pressable
            style={styles.primaryBtn}
            onPress={() => {
              reset();
              router.replace("/quiz");
            }}
          >
            <Text style={styles.primaryText}>Retour</Text>
          </Pressable>
        </View>
      </Screen>
    );
  }

  return (
    <Screen>
      <Stack.Screen
        options={{
          title: `Niveau ${level}`,
          headerRight: () => (
            <Text style={styles.headerRight}>{progressLabel}</Text>
          ),
        }}
      />

      <View style={styles.wrap}>
        <ScrollView
          style={styles.scroll}
          contentContainerStyle={styles.scrollContent}
          showsVerticalScrollIndicator={false}
        >
          <View style={styles.card}>
          <View style={styles.metaRow}>
            <View style={styles.metaChip}>
              <Text style={styles.metaChipText}>
                {q.type === "mcq" ? "QCM" : "Vrai / Faux"}
              </Text>
            </View>
            <Text style={styles.metaText}>{q.play_name}</Text>
          </View>

          <Text style={styles.prompt}>{q.prompt}</Text>

          {q.type === "true_false" ? (
            <View style={styles.choices}>
              <ChoiceButton
                label="Vrai"
                onPress={() => useQuizStore.getState().answer(q._id, true)}
                state={
                  userValue === true
                    ? "selected"
                    : "idle"
                }
              />
              <ChoiceButton
                label="Faux"
                onPress={() => useQuizStore.getState().answer(q._id, false)}
                state={
                  userValue === false
                    ? "selected"
                    : "idle"
                }
              />
            </View>
          ) : (
            <View style={styles.choices}>
              {(q.choices || []).map((c, idx) => {
                const letter = String.fromCharCode(65 + idx) as AnswerValue;
                const selected = userValue === letter;
                return (
                  <ChoiceButton
                    key={c}
                    label={`${String.fromCharCode(65 + idx)}. ${c}`}
                    onPress={() => useQuizStore.getState().answer(q._id, letter)}
                    state={selected ? "selected" : "idle"}
                  />
                );
              })}
            </View>
          )}

          {!isRevealed ? (
            <Pressable
              style={[
                styles.revealBtn,
                !isAnswered(q, userValue) || revealLoading ? styles.revealBtnDisabled : null,
              ]}
              disabled={!isAnswered(q, userValue) || revealLoading}
              onPress={async () => {
                if (!isAnswered(q, userValue)) return;
                setRevealError(null);
                setRevealLoading(true);
                try {
                  const res = await revealQuestion(q._id);
                  setRevealAnswer(res.correct_answer as AnswerValue);
                  setRevealExplanation(res.explanation || null);
                  reveal(q._id);
                } catch (e: any) {
                  setRevealError(e?.message || String(e));
                } finally {
                  setRevealLoading(false);
                }
              }}
            >
              {revealLoading ? (
                <ActivityIndicator color={colors.bg} />
              ) : (
                <Ionicons name="eye" size={18} color={colors.bg} />
              )}
              <Text style={styles.revealText}>
                {revealLoading ? "Correction…" : "Voir la correction"}
              </Text>
            </Pressable>
          ) : (
            <View style={styles.revealedBox}>
              <Text style={styles.revealedTitle}>Correction</Text>

              <Text style={styles.revealedText}>
                Ta réponse: {typeof userValue === "boolean" ? (userValue ? "Vrai" : "Faux") : String(userValue || "-")}
              </Text>
              <Text style={styles.revealedText}>
                Bonne réponse: {typeof revealAnswer === "boolean" ? (revealAnswer ? "Vrai" : "Faux") : String(revealAnswer || "-")}
              </Text>

              {revealError ? <Text style={styles.errorText}>{revealError}</Text> : null}
              {revealExplanation ? (
                <Text style={styles.explanation}>{revealExplanation}</Text>
              ) : null}
            </View>
          )}
        </View>
        </ScrollView>

        <View style={styles.navRow}>
          <Pressable
            style={[styles.navBtn, index === 0 ? styles.navBtnDisabled : null]}
            disabled={index === 0}
            onPress={prev}
          >
            <Ionicons name="chevron-back" size={18} color={colors.text} />
            <Text style={styles.navText}>Précédent</Text>
          </Pressable>

          {index < questions.length - 1 ? (
            <Pressable
              style={styles.navBtn}
              onPress={() => {
                if (!revealed[q._id]) {
                  showAlert(
                    "Attends",
                    "Regarde la correction avant de passer à la question suivante."
                  );
                  return;
                }
                next();
              }}
            >
              <Text style={styles.navText}>Suivant</Text>
              <Ionicons name="chevron-forward" size={18} color={colors.text} />
            </Pressable>
          ) : (
            <Pressable
              style={styles.finishBtn}
              onPress={() => router.push("/quiz/finish")}
            >
              <Text style={styles.finishText}>Terminer</Text>
              <Ionicons name="checkmark" size={18} color={colors.bg} />
            </Pressable>
          )}
        </View>

      </View>
    </Screen>
  );
}

const styles = StyleSheet.create({
  headerRight: {
    color: colors.muted,
    fontWeight: "900",
    marginRight: 8,
  },
  wrap: {
    flex: 1,
    padding: 16,
    gap: 16,
  },
  scroll: {
    flex: 1,
  },
  scrollContent: {
    paddingBottom: 8,
  },
  card: {
    backgroundColor: colors.card,
    borderColor: colors.border,
    borderWidth: 1,
    borderRadius: 18,
    padding: 16,
    gap: 12,
  },
  metaRow: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
    gap: 12,
  },
  metaChip: {
    backgroundColor: colors.card2,
    borderColor: colors.border,
    borderWidth: 1,
    paddingHorizontal: 10,
    paddingVertical: 6,
    borderRadius: 999,
  },
  metaChipText: {
    color: colors.muted,
    fontWeight: "900",
    fontSize: 12,
  },
  metaText: {
    color: colors.primary2,
    fontWeight: "800",
    fontSize: 13,
    flex: 1,
    textAlign: "right",
  },
  prompt: {
    color: colors.text,
    fontSize: 18,
    fontWeight: "900",
    lineHeight: 24,
  },
  choices: {
    gap: 10,
  },
  choice: {
    backgroundColor: colors.card2,
    borderColor: colors.border,
    borderWidth: 1,
    borderRadius: 14,
    paddingHorizontal: 14,
    paddingVertical: 14,
    minHeight: 48,
    justifyContent: "center",
  },
  choiceSelected: {
    borderColor: colors.primary,
  },
  choiceCorrect: {
    borderColor: colors.primary2,
  },
  choiceWrong: {
    borderColor: colors.danger,
  },
  choiceText: {
    color: colors.text,
    fontWeight: "800",
    fontSize: 15,
    lineHeight: 20,
  },
  revealBtn: {
    marginTop: 6,
    backgroundColor: colors.primary,
    minHeight: 48,
    borderRadius: 14,
    paddingHorizontal: 14,
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    gap: 10,
  },
  revealBtnDisabled: {
    opacity: 0.5,
  },
  revealText: {
    color: colors.bg,
    fontWeight: "900",
    fontSize: 15,
  },
  revealedBox: {
    marginTop: 6,
    backgroundColor: "rgba(79,125,255,0.10)",
    borderColor: "rgba(79,125,255,0.35)",
    borderWidth: 1,
    borderRadius: 14,
    padding: 14,
    gap: 8,
  },
  revealedTitle: {
    color: colors.text,
    fontWeight: "900",
    fontSize: 14,
  },
  revealedText: {
    color: colors.muted,
    fontSize: 13,
  },
  revealedHint: {
    color: colors.muted,
    fontSize: 12,
  },
  explanation: {
    color: colors.text,
    fontSize: 13,
    lineHeight: 18,
    fontWeight: "700",
  },
  errorText: {
    color: colors.danger,
    fontWeight: "800",
    fontSize: 12,
  },
  navRow: {
    flexDirection: "row",
    gap: 12,
  },
  navBtn: {
    flex: 1,
    minHeight: 48,
    borderRadius: 14,
    borderWidth: 1,
    borderColor: colors.border,
    backgroundColor: colors.card,
    alignItems: "center",
    justifyContent: "center",
    flexDirection: "row",
    gap: 8,
  },
  navBtnDisabled: {
    opacity: 0.5,
  },
  navText: {
    color: colors.text,
    fontWeight: "900",
    fontSize: 14,
  },
  finishBtn: {
    flex: 1,
    minHeight: 48,
    borderRadius: 14,
    backgroundColor: colors.primary,
    alignItems: "center",
    justifyContent: "center",
    flexDirection: "row",
    gap: 10,
  },
  finishText: {
    color: colors.bg,
    fontWeight: "900",
    fontSize: 14,
  },
  submittingRow: {
    flexDirection: "row",
    alignItems: "center",
    gap: 10,
    justifyContent: "center",
  },
  submittingText: {
    color: colors.muted,
    fontWeight: "800",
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
    fontSize: 18,
    fontWeight: "900",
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
});
