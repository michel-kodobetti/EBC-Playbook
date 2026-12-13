import React from "react";
import { Platform, SafeAreaView, StatusBar, StyleSheet, ViewStyle } from "react-native";
import { colors } from "../theme/colors";

export function Screen({
  children,
  style,
}: {
  children: React.ReactNode;
  style?: ViewStyle;
}) {
  return (
    <SafeAreaView style={[styles.safe, style]}>
      <StatusBar
        barStyle={Platform.OS === "ios" ? "light-content" : "light-content"}
      />
      {Platform.OS === "web" ? <SafeAreaView style={styles.webContent}>{children}</SafeAreaView> : children}
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safe: {
    flex: 1,
    backgroundColor: colors.bg,
  },
  webContent: {
    flex: 1,
    width: "100%",
    maxWidth: 1100,
    alignSelf: "center",
  },
});
