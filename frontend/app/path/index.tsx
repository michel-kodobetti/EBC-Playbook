import React from "react";
import { StyleSheet, Text, View } from "react-native";
import { Screen } from "../../src/components/Screen";
import { SectionHeader } from "../../src/components/SectionHeader";
import { colors } from "../../src/theme/colors";

export default function PathIndex() {
  return (
    <Screen>
      <SectionHeader
        title="Parcours"
        subtitle="Bientôt: des missions adaptées à ton niveau pour devenir expert du playbook." 
      />
      <View style={styles.card}>
        <Text style={styles.title}>En cours de construction</Text>
        <Text style={styles.text}>
          Ici tu auras “Ta prochaine mission”, “À revoir” et “Validé”.
        </Text>
      </View>
    </Screen>
  );
}

const styles = StyleSheet.create({
  card: {
    margin: 16,
    backgroundColor: colors.card,
    borderColor: colors.border,
    borderWidth: 1,
    borderRadius: 16,
    padding: 16,
    gap: 8,
  },
  title: {
    color: colors.text,
    fontWeight: "900",
    fontSize: 16,
  },
  text: {
    color: colors.muted,
    lineHeight: 20,
  },
});
