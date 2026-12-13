import React, { useMemo } from "react";
import {
  ActivityIndicator,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  View,
} from "react-native";
import { Stack, useLocalSearchParams } from "expo-router";
import * as WebBrowser from "expo-web-browser";
import { Ionicons } from "@expo/vector-icons";

import { Screen } from "../../src/components/Screen";
import { PlaybookIllustration } from "../../src/components/PlaybookIllustration";
import { colors } from "../../src/theme/colors";
import { usePlay } from "../../src/features/playbook/queries";
import { formatPlayerNotation } from "../../src/features/playbook/player-notation";
import { getPlayIllustration } from "../../src/features/quiz/illustrations";

function BulletList({ items }: { items: string[] }) {
  return (
    <View style={styles.bullets}>
      {items.map((t, idx) => (
        <View key={`${idx}-${t}`} style={styles.bulletRow}>
          <View style={styles.dot} />
          <Text style={styles.bulletText}>{formatPlayerNotation(t)}</Text>
        </View>
      ))}
    </View>
  );
}

export default function PlayDetail() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const playQuery = usePlay(String(id || ""));

  const title = useMemo(() => {
    const p = playQuery.data?.play;
    if (!p) return "Système";
    return p.name;
  }, [playQuery.data]);

  const videoUrl = playQuery.data?.play?.source?.videoUrl;
  const illustration = playQuery.data?.play ? getPlayIllustration(playQuery.data.play.name) : undefined;
  const videoStartSec = playQuery.data?.play?.source?.videoStartSec ?? 0;

  const videoUrlWithTime = useMemo(() => {
    if (!videoUrl) return undefined;
    if (!videoStartSec || videoStartSec <= 0) return videoUrl;
    const join = videoUrl.includes("?") ? "&" : "?";
    return `${videoUrl}${join}t=${Math.floor(videoStartSec)}s`;
  }, [videoUrl, videoStartSec]);

  return (
    <Screen>
      <Stack.Screen options={{ title }} />

      {playQuery.isLoading ? (
        <View style={styles.center}>
          <ActivityIndicator color={colors.primary} />
          <Text style={styles.muted}>Chargement…</Text>
        </View>
      ) : playQuery.isError ? (
        <View style={styles.center}>
          <Text style={styles.title}>Oups.</Text>
          <Text style={styles.muted}>{String(playQuery.error)}</Text>
          <Pressable style={styles.primaryBtn} onPress={() => playQuery.refetch()}>
            <Text style={styles.primaryText}>Réessayer</Text>
          </Pressable>
        </View>
      ) : !playQuery.data?.play ? (
        <View style={styles.center}>
          <Text style={styles.title}>Introuvable</Text>
          <Text style={styles.muted}>Je n’ai pas trouvé ce système.</Text>
        </View>
      ) : (
        <ScrollView contentContainerStyle={styles.content}>
          <View style={styles.headerCard}>
            <Text style={styles.bigTitle}>{playQuery.data.play.title}</Text>
            <Text style={styles.objective}>{formatPlayerNotation(playQuery.data.play.objective)}</Text>

            {videoUrlWithTime ? (
              <Pressable
                style={styles.videoBtn}
                onPress={() => WebBrowser.openBrowserAsync(videoUrlWithTime)}
                accessibilityRole="button"
              >
                <Ionicons name="play" color={colors.bg} size={18} />
                <Text style={styles.videoText}>Voir la vidéo</Text>
              </Pressable>
            ) : null}
          </View>

          {illustration ? (
            <View style={styles.card}>
              <Text style={styles.cardTitle}>Schéma du système</Text>
              <PlaybookIllustration key={illustration.description} illustration={illustration} />
            </View>
          ) : null}

          {playQuery.data.play.key_rules?.length ? (
            <View style={styles.card}>
              <Text style={styles.cardTitle}>Règles clés</Text>
              <BulletList items={playQuery.data.play.key_rules} />
            </View>
          ) : null}

          {playQuery.data.play.roles?.length ? (
            <View style={styles.card}>
              <Text style={styles.cardTitle}>Qui fait quoi</Text>
              <BulletList items={playQuery.data.play.roles} />
            </View>
          ) : null}

          {playQuery.data.play.keywords?.length ? (
            <View style={styles.card}>
              <Text style={styles.cardTitle}>Mots-clés</Text>
              <View style={styles.keywordWrap}>
                {playQuery.data.play.keywords.map((k) => (
                  <View key={k} style={styles.keywordChip}>
                    <Text style={styles.keywordText}>{formatPlayerNotation(k, true)}</Text>
                  </View>
                ))}
              </View>
            </View>
          ) : null}

          <Text style={styles.footer}>
            Source: {playQuery.data.play.source?.pdf?.name || "Playbook"}
          </Text>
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
  headerCard: {
    backgroundColor: colors.card,
    borderColor: colors.border,
    borderWidth: 1,
    borderRadius: 16,
    padding: 16,
    gap: 10,
  },
  bigTitle: {
    color: colors.text,
    fontSize: 20,
    fontWeight: "900",
  },
  objective: {
    color: colors.muted,
    fontSize: 14,
    lineHeight: 20,
  },
  videoBtn: {
    marginTop: 4,
    backgroundColor: colors.primary,
    minHeight: 48,
    borderRadius: 14,
    paddingHorizontal: 14,
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    gap: 10,
  },
  videoText: {
    color: colors.bg,
    fontSize: 15,
    fontWeight: "900",
  },
  card: {
    backgroundColor: colors.card,
    borderColor: colors.border,
    borderWidth: 1,
    borderRadius: 16,
    padding: 16,
  },
  cardTitle: {
    color: colors.text,
    fontSize: 16,
    fontWeight: "900",
    marginBottom: 10,
  },
  bullets: {
    gap: 10,
  },
  bulletRow: {
    flexDirection: "row",
    gap: 10,
    alignItems: "flex-start",
  },
  dot: {
    width: 8,
    height: 8,
    borderRadius: 4,
    backgroundColor: colors.primary2,
    marginTop: 6,
  },
  bulletText: {
    flex: 1,
    color: colors.muted,
    fontSize: 14,
    lineHeight: 20,
  },
  keywordWrap: {
    flexDirection: "row",
    flexWrap: "wrap",
    gap: 8,
  },
  keywordChip: {
    paddingHorizontal: 10,
    paddingVertical: 8,
    borderRadius: 999,
    backgroundColor: colors.card2,
    borderColor: colors.border,
    borderWidth: 1,
    minHeight: 36,
    justifyContent: "center",
  },
  keywordText: {
    color: colors.text,
    fontWeight: "800",
    fontSize: 12,
  },
  footer: {
    color: colors.muted,
    fontSize: 12,
    textAlign: "center",
    marginTop: 6,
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
});
