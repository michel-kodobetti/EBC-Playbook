import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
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
import { submitAttempt } from "../../src/features/quiz/api";
import { useQuizStore } from "../../src/features/quiz/store";
import type { AnswerIn } from "../../src/features/quiz/types";
import { useAuth } from "../../src/features/auth/AuthProvider";
import { showAlert } from "../../src/lib/alert";
import { IS_DEMO } from "../../src/features/demo/mode";
import { formatPlayerNotation } from "../../src/features/playbook/player-notation";

export default function QuizFinish() {
  const router = useRouter();
  const { user } = useAuth();
  const { level, category, questions, answers, startedAtMs, result, finish, reset } = useQuizStore();
  const [loading, setLoading] = useState(false);
  const [saveError, setSaveError] = useState<string | null>(null);
  const submitting = useRef(false);
  const autoSubmitted = useRef(false);

  const answeredCount = useMemo(() => {
    return questions.filter((q) => answers[q._id] !== undefined).length;
  }, [questions, answers]);

  const durationSec = useMemo(() => {
    if (!startedAtMs) return 0;
    return Math.max(0, Math.round((Date.now() - startedAtMs) / 1000));
  }, [startedAtMs]);

  const submit = useCallback(async () => {
    if (!level || result || submitting.current) return;
    if (answeredCount < questions.length) {
      showAlert(
        "Pas fini",
        `Il te manque ${questions.length - answeredCount} réponse(s).`
      );
      return;
    }

    submitting.current = true;
    setSaveError(null);
    setLoading(true);
    try {
      if (!IS_DEMO && !user) throw new Error("Connecte-toi avant d'envoyer le quiz");
      const userId = user?._id ?? "demo";
      const question_ids = questions.map((q) => q._id);
      const payloadAnswers: AnswerIn[] = question_ids.map((qid) => ({
        question_id: qid,
        value: answers[qid],
      }));

      const res = await submitAttempt({
        user_id: userId,
        level,
        category: category || undefined,
        question_ids,
        answers: payloadAnswers,
        duration_sec: durationSec,
      });

      finish(res.result);
    } catch (e: unknown) {
      const message = e instanceof Error ? e.message : String(e);
      setSaveError(message);
      if (!IS_DEMO) showAlert("Erreur", message);
    } finally {
      submitting.current = false;
      setLoading(false);
    }
  }, [answeredCount, answers, category, durationSec, finish, level, questions, result, user]);

  useEffect(() => {
    if (IS_DEMO && level && !result && answeredCount === questions.length && !autoSubmitted.current) {
      autoSubmitted.current = true;
      void submit();
    }
  }, [answeredCount, level, questions.length, result, submit]);

  const title = result ? "Résultats" : "Terminer";

  return (
    <Screen>
      <Stack.Screen options={{ title }} />

      <ScrollView contentContainerStyle={styles.content}>
        <View style={styles.card}>
          <Text style={styles.big}>Ton quiz</Text>
          <Text style={styles.line}>Questions: {questions.length}</Text>
          <Text style={styles.line}>Répondu: {answeredCount}</Text>
          <Text style={styles.line}>Temps: {durationSec}s</Text>

          {!result ? (
            <>
            {saveError ? <Text style={styles.muted}>Enregistrement impossible : {saveError}</Text> : null}
            <Pressable style={styles.primaryBtn} onPress={submit} disabled={loading}>
              {loading ? (
                <View style={styles.loadingRow}>
                  <ActivityIndicator color={colors.bg} />
                  <Text style={styles.primaryText}>Envoi…</Text>
                </View>
              ) : (
                <View style={styles.loadingRow}>
                  <Ionicons name="paper-plane" size={18} color={colors.bg} />
                  <Text style={styles.primaryText}>{IS_DEMO ? "Enregistrer et voir le score" : "Envoyer et voir le score"}</Text>
                </View>
              )}
            </Pressable>
            </>
          ) : (
            <View style={styles.resultBox}>
              <Text style={styles.score}>
                {result.score} / {result.total}
              </Text>
              {IS_DEMO ? (
                <Text style={styles.muted}>Résultat enregistré uniquement dans ce navigateur. Série : {result.streak}</Text>
              ) : (
                <Text style={styles.sub}>Série: {result.streak}</Text>
              )}
              {result.new_badges?.length ? (
                <View style={styles.badgesRow}>
                  {result.new_badges.map((b) => (
                    <View key={b} style={styles.badgeChip}>
                      <Text style={styles.badgeText}>{b}</Text>
                    </View>
                  ))}
                </View>
              ) : !IS_DEMO ? (
                <Text style={styles.muted}>Pas de nouveau badge cette fois.</Text>
              ) : null}

              <Pressable
                style={styles.secondaryBtn}
                onPress={() => router.push("/progress")}
              >
                <Ionicons name="trophy" size={18} color={colors.text} />
                <Text style={styles.secondaryText}>Voir ma progression</Text>
              </Pressable>
              <Pressable
                style={styles.secondaryBtn}
                onPress={() => {
                  reset();
                  router.replace("/quiz");
                }}
              >
                <Ionicons name="refresh" size={18} color={colors.text} />
                <Text style={styles.secondaryText}>Refaire un quiz</Text>
              </Pressable>
            </View>
          )}
        </View>

        {result ? (
          <View style={styles.card}>
            <Text style={styles.big}>Corrections</Text>
            <View style={styles.corrections}>
              {result.corrections.map((c) => (
                <View key={c.question_id} style={styles.correctionItem}>
                  <View style={styles.correctionTop}>
                    <Text style={styles.correctionTitle}>{c.play_name}</Text>
                    <View
                      style={[
                        styles.pill,
                        c.correct ? styles.pillOk : styles.pillKo,
                      ]}
                    >
                      <Text style={styles.pillText}>{c.correct ? "OK" : "FAUX"}</Text>
                    </View>
                  </View>
                  <Text style={styles.correctionPrompt}>{formatPlayerNotation(c.prompt)}</Text>
                  <Text style={styles.correctionMeta}>
                    Bonne réponse: {typeof c.correct_answer === "boolean" ? (c.correct_answer ? "Vrai" : "Faux") : String(c.correct_answer)}
                  </Text>
                  {c.explanation ? (
                    <Text style={styles.correctionExplain}>{formatPlayerNotation(c.explanation)}</Text>
                  ) : null}
                </View>
              ))}
            </View>
          </View>
        ) : null}
      </ScrollView>
    </Screen>
  );
}

const styles = StyleSheet.create({
  content: {
    padding: 16,
    paddingBottom: 28,
    gap: 12,
  },
  card: {
    backgroundColor: colors.card,
    borderColor: colors.border,
    borderWidth: 1,
    borderRadius: 18,
    padding: 16,
    gap: 10,
  },
  big: {
    color: colors.text,
    fontWeight: "900",
    fontSize: 18,
  },
  line: {
    color: colors.muted,
    fontWeight: "700",
  },
  primaryBtn: {
    marginTop: 8,
    backgroundColor: colors.primary,
    borderRadius: 14,
    minHeight: 48,
    paddingHorizontal: 14,
    alignItems: "center",
    justifyContent: "center",
  },
  loadingRow: {
    flexDirection: "row",
    alignItems: "center",
    gap: 10,
  },
  primaryText: {
    color: colors.bg,
    fontWeight: "900",
  },
  resultBox: {
    marginTop: 8,
    gap: 10,
  },
  score: {
    color: colors.text,
    fontSize: 34,
    fontWeight: "900",
  },
  sub: {
    color: colors.primary2,
    fontWeight: "900",
  },
  muted: {
    color: colors.muted,
  },
  badgesRow: {
    flexDirection: "row",
    flexWrap: "wrap",
    gap: 8,
    marginTop: 4,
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
  secondaryBtn: {
    marginTop: 6,
    minHeight: 48,
    borderRadius: 14,
    borderWidth: 1,
    borderColor: colors.border,
    backgroundColor: colors.card2,
    paddingHorizontal: 14,
    alignItems: "center",
    justifyContent: "center",
    flexDirection: "row",
    gap: 10,
  },
  secondaryText: {
    color: colors.text,
    fontWeight: "900",
  },
  corrections: {
    gap: 10,
  },
  correctionItem: {
    backgroundColor: colors.card2,
    borderColor: colors.border,
    borderWidth: 1,
    borderRadius: 16,
    padding: 12,
    gap: 6,
  },
  correctionTop: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    gap: 10,
  },
  correctionTitle: {
    color: colors.primary2,
    fontWeight: "900",
    flex: 1,
  },
  correctionPrompt: {
    color: colors.text,
    fontWeight: "900",
  },
  correctionMeta: {
    color: colors.muted,
    fontSize: 12,
    fontWeight: "700",
  },
  correctionExplain: {
    color: colors.text,
    fontWeight: "700",
    fontSize: 13,
    lineHeight: 18,
  },
  pill: {
    paddingHorizontal: 10,
    paddingVertical: 6,
    borderRadius: 999,
  },
  pillOk: {
    backgroundColor: "rgba(103,209,181,0.20)",
    borderWidth: 1,
    borderColor: "rgba(103,209,181,0.40)",
  },
  pillKo: {
    backgroundColor: "rgba(255,90,106,0.20)",
    borderWidth: 1,
    borderColor: "rgba(255,90,106,0.40)",
  },
  pillText: {
    color: colors.text,
    fontWeight: "900",
    fontSize: 12,
  },
});
