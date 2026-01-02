import React from "react";
import { StyleSheet, Text, View } from "react-native";
import { Screen } from "../../src/components/Screen";
import { SectionHeader } from "../../src/components/SectionHeader";
import { colors } from "../../src/theme/colors";

export default function QuizIndex() {
  return (
    <Screen>
      <SectionHeader
        title="Quiz"
        subtitle="Bientôt: des quiz de 10 questions (mix QCM + Vrai/Faux) avec 3 niveaux." 
      />
      <View style={styles.card}>
        <Text style={styles.title}>En cours de construction</Text>
        <Text style={styles.text}>
          Je commence par la partie “Apprendre”. Ensuite je branche le moteur de quiz.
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
