import React, { useState } from "react";
import { Image } from "expo-image";
import { Pressable, StyleSheet, Text, View } from "react-native";

import type { Illustration } from "../features/quiz/illustrations";
import { colors } from "../theme/colors";

export function PlaybookIllustration({
  illustration,
  reference = false,
  note,
}: {
  illustration: Illustration;
  reference?: boolean;
  note?: string;
}) {
  const [failed, setFailed] = useState(false);

  return (
    <View style={styles.container}>
      {note ? <Text style={styles.note}>{note}</Text> : null}
      {failed ? (
        <View style={styles.errorBox}>
          <Text style={styles.error}>Impossible d’afficher le schéma. Vérifie ta connexion.</Text>
          <Pressable accessibilityRole="button" onPress={() => setFailed(false)} style={styles.retry}>
            <Text style={styles.retryText}>Réessayer</Text>
          </Pressable>
        </View>
      ) : (
        <Image
          source={illustration.source}
          style={styles.image}
          contentFit="contain"
          accessibilityLabel={illustration.description}
          onError={() => setFailed(true)}
        />
      )}
      <Text style={styles.caption}>
        {illustration.description} · Playbook U15M 2025-2026, page {illustration.page}
      </Text>
      {reference ? (
        <Text style={styles.caption}>Schéma de référence du système, pas forcément de la situation exacte.</Text>
      ) : null}
      <Text style={styles.caption}>
        Sur certains schémas offensifs, les chiffres seuls représentent nos joueurs X1, X2, etc.
        En défense, X désigne nos joueurs et les chiffres seuls les adversaires.
      </Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { alignItems: "center", gap: 6 },
  image: { width: "100%", maxWidth: 480, height: 240 },
  caption: { color: colors.muted, fontSize: 12, textAlign: "center" },
  note: { color: colors.text, fontSize: 13, fontWeight: "700", textAlign: "center" },
  errorBox: { alignItems: "center", gap: 8 },
  error: { color: colors.danger, fontWeight: "700", textAlign: "center" },
  retry: { minHeight: 44, justifyContent: "center", paddingHorizontal: 16 },
  retryText: { color: colors.text, fontWeight: "700", textDecorationLine: "underline" },
});
