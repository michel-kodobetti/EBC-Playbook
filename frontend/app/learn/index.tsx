import React, { useMemo, useState } from "react";
import {
  ActivityIndicator,
  Pressable,
  StyleSheet,
  Text,
  TextInput,
  View,
} from "react-native";
import { FlashList } from "@shopify/flash-list";
import { Link } from "expo-router";
import { Ionicons } from "@expo/vector-icons";

import { Screen } from "../../src/components/Screen";
import { SectionHeader } from "../../src/components/SectionHeader";
import { colors } from "../../src/theme/colors";
import { usePlays } from "../../src/features/playbook/queries";
import type { Play, PlayCategory } from "../../src/features/playbook/types";
import { formatPlayerNotation } from "../../src/features/playbook/player-notation";

const CATEGORY_LABEL: Record<PlayCategory, string> = {
  defense: "Défense",
  offense: "Attaque",
  inbound: "Remises",
};

function Chip({
  label,
  active,
  onPress,
}: {
  label: string;
  active: boolean;
  onPress: () => void;
}) {
  return (
    <Pressable
      onPress={onPress}
      style={[styles.chip, active ? styles.chipActive : styles.chipIdle]}
      accessibilityRole="button"
    >
      <Text style={[styles.chipText, active ? styles.chipTextActive : styles.chipTextIdle]}>
        {label}
      </Text>
    </Pressable>
  );
}

function PlayCard({ play }: { play: Play }) {
  return (
    <Link
      href={{ pathname: "/learn/[id]", params: { id: play._id } }}
      asChild
    >
      <Pressable style={styles.card} accessibilityRole="button">
        <View style={styles.cardTop}>
          <View style={styles.badge}>
            <Text style={styles.badgeText}>{CATEGORY_LABEL[play.category]}</Text>
          </View>
          <Ionicons name="chevron-forward" color={colors.muted} size={18} />
        </View>

        <Text style={styles.cardTitle}>{play.name}</Text>
        <Text style={styles.cardSubtitle}>{play.title}</Text>
        <Text numberOfLines={2} style={styles.cardObjective}>
          {formatPlayerNotation(play.objective)}
        </Text>
      </Pressable>
    </Link>
  );
}

export default function LearnIndex() {
  const [category, setCategory] = useState<PlayCategory | "all">("all");
  const [q, setQ] = useState("");

  const playsQuery = usePlays(category === "all" ? undefined : category);

  const filtered = useMemo(() => {
    const plays = playsQuery.data?.plays ?? [];
    const query = q.trim().toLowerCase();
    if (!query) return plays;
    return plays.filter((p) => {
      const hay = `${p.name} ${p.title} ${formatPlayerNotation(p.objective)} ${(p.keywords || []).map((keyword) => formatPlayerNotation(keyword, true)).join(" ")}`
        .toLowerCase();
      return hay.includes(query);
    });
  }, [playsQuery.data, q]);

  return (
    <Screen>
      <SectionHeader
        title="Apprendre le playbook"
        subtitle="Choisis un système, lis les règles clés, puis mate la vidéo si tu veux." 
      />

      <View style={styles.controls}>
        <View style={styles.chipsRow}>
          <Chip label="Tout" active={category === "all"} onPress={() => setCategory("all")} />
          <Chip
            label="Défense"
            active={category === "defense"}
            onPress={() => setCategory("defense")}
          />
          <Chip
            label="Attaque"
            active={category === "offense"}
            onPress={() => setCategory("offense")}
          />
          <Chip
            label="Remises"
            active={category === "inbound"}
            onPress={() => setCategory("inbound")}
          />
        </View>

        <View style={styles.searchRow}>
          <Ionicons name="search" color={colors.muted} size={18} />
          <TextInput
            placeholder="Cherche: Lecca, trap, remise…"
            placeholderTextColor={colors.muted}
            value={q}
            onChangeText={setQ}
            style={styles.search}
            autoCapitalize="none"
            autoCorrect={false}
            accessibilityLabel="Recherche"
          />
          {q.length ? (
            <Pressable onPress={() => setQ("")} style={styles.clearBtn}>
              <Ionicons name="close" color={colors.text} size={16} />
            </Pressable>
          ) : null}
        </View>
      </View>

      {playsQuery.isLoading ? (
        <View style={styles.center}>
          <ActivityIndicator color={colors.primary} />
          <Text style={styles.loadingText}>Chargement du playbook…</Text>
        </View>
      ) : playsQuery.isError ? (
        <View style={styles.center}>
          <Text style={styles.errorTitle}>Oups, impossible de charger.</Text>
          <Text style={styles.errorText}>{String(playsQuery.error)}</Text>
          <Pressable style={styles.retryBtn} onPress={() => playsQuery.refetch()}>
            <Text style={styles.retryText}>Réessayer</Text>
          </Pressable>
        </View>
      ) : (
        <FlashList
          data={filtered}
          keyExtractor={(item) => item._id}
          renderItem={({ item }) => <PlayCard play={item} />}
          contentContainerStyle={styles.listContent}
        />
      )}
    </Screen>
  );
}

const styles = StyleSheet.create({
  controls: {
    paddingHorizontal: 16,
    paddingBottom: 8,
  },
  chipsRow: {
    flexDirection: "row",
    flexWrap: "wrap",
    gap: 8,
  },
  chip: {
    paddingHorizontal: 12,
    paddingVertical: 10,
    borderRadius: 999,
    borderWidth: 1,
    minHeight: 44,
    justifyContent: "center",
  },
  chipActive: {
    backgroundColor: colors.primary,
    borderColor: colors.primary,
  },
  chipIdle: {
    backgroundColor: colors.chip,
    borderColor: colors.border,
  },
  chipText: {
    fontSize: 14,
    fontWeight: "700",
  },
  chipTextActive: {
    color: colors.bg,
  },
  chipTextIdle: {
    color: colors.text,
  },
  searchRow: {
    marginTop: 12,
    backgroundColor: colors.card,
    borderColor: colors.border,
    borderWidth: 1,
    borderRadius: 14,
    paddingHorizontal: 12,
    flexDirection: "row",
    alignItems: "center",
    minHeight: 48,
  },
  search: {
    flex: 1,
    marginLeft: 8,
    color: colors.text,
    fontSize: 15,
  },
  clearBtn: {
    height: 36,
    width: 36,
    borderRadius: 18,
    alignItems: "center",
    justifyContent: "center",
    backgroundColor: colors.card2,
  },
  listContent: {
    paddingHorizontal: 16,
    paddingBottom: 24,
  },
  card: {
    backgroundColor: colors.card,
    borderColor: colors.border,
    borderWidth: 1,
    borderRadius: 16,
    padding: 14,
    marginBottom: 12,
  },
  cardTop: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
    marginBottom: 10,
  },
  badge: {
    backgroundColor: colors.card2,
    borderColor: colors.border,
    borderWidth: 1,
    paddingHorizontal: 10,
    paddingVertical: 6,
    borderRadius: 999,
    minHeight: 32,
    justifyContent: "center",
  },
  badgeText: {
    color: colors.muted,
    fontWeight: "800",
    fontSize: 12,
  },
  cardTitle: {
    color: colors.text,
    fontSize: 18,
    fontWeight: "900",
  },
  cardSubtitle: {
    color: colors.primary2,
    marginTop: 2,
    fontSize: 13,
    fontWeight: "700",
  },
  cardObjective: {
    color: colors.muted,
    marginTop: 8,
    fontSize: 13,
    lineHeight: 18,
  },
  center: {
    flex: 1,
    paddingHorizontal: 16,
    alignItems: "center",
    justifyContent: "center",
    gap: 12,
  },
  loadingText: {
    color: colors.muted,
    fontSize: 14,
  },
  errorTitle: {
    color: colors.text,
    fontSize: 18,
    fontWeight: "900",
    textAlign: "center",
  },
  errorText: {
    color: colors.muted,
    fontSize: 12,
    textAlign: "center",
  },
  retryBtn: {
    marginTop: 6,
    backgroundColor: colors.primary,
    paddingHorizontal: 16,
    minHeight: 44,
    borderRadius: 12,
    alignItems: "center",
    justifyContent: "center",
  },
  retryText: {
    color: colors.bg,
    fontWeight: "900",
  },
});
