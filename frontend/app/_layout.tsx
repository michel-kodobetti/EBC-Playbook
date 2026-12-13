import React from "react";
import { Tabs } from "expo-router";
import { Ionicons } from "@expo/vector-icons";
import { QueryClientProvider } from "@tanstack/react-query";
import { Platform, Text, useWindowDimensions, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { queryClient } from "../src/lib/queryClient";
import { colors } from "../src/theme/colors";
import { AuthProvider } from "../src/features/auth/AuthProvider";
import { IS_DEMO } from "../src/features/demo/mode";

type TabBarIconProps = { color: string; size: number };

const learnIcon = ({ color, size }: TabBarIconProps) => (
  <Ionicons name="basketball" color={color} size={size} />
);
const quizIcon = ({ color, size }: TabBarIconProps) => (
  <Ionicons name="help-circle" color={color} size={size} />
);
const pathIcon = ({ color, size }: TabBarIconProps) => (
  <Ionicons name="map" color={color} size={size} />
);
const progressIcon = ({ color, size }: TabBarIconProps) => (
  <Ionicons name="trophy" color={color} size={size} />
);

export default function RootLayout() {
  const { width } = useWindowDimensions();
  const insets = useSafeAreaInsets();
  const desktopWeb = Platform.OS === "web" && width >= 768;
  const tabLabelSize = Math.min(12, Math.max(9, Math.floor(width / (IS_DEMO ? 4 : 5) / 6.5)));

  return (
    <AuthProvider>
      <QueryClientProvider client={queryClient}>
        <View style={{ flex: 1 }}>
          {IS_DEMO ? (
            <View style={{ backgroundColor: colors.primary, padding: 8 }}>
              <Text style={{ color: colors.bg, textAlign: "center", fontWeight: "700" }}>
                Démonstration publique : progression enregistrée dans ce navigateur uniquement.
              </Text>
            </View>
          ) : null}
        <Tabs
          screenOptions={{
            headerStyle: { backgroundColor: colors.bg },
            headerTitleStyle: { color: colors.text },
            tabBarPosition: desktopWeb ? "left" : "bottom",
            tabBarLabelPosition: desktopWeb ? "beside-icon" : "below-icon",
            tabBarStyle: {
              backgroundColor: colors.card,
              borderColor: colors.border,
              ...(desktopWeb
                ? { width: 220 }
                : { height: 76 + insets.bottom, paddingTop: 8, paddingBottom: Math.max(insets.bottom, 12) }),
            },
            tabBarItemStyle: desktopWeb ? undefined : { paddingHorizontal: 0 },
            tabBarLabelStyle: desktopWeb ? undefined : { fontSize: tabLabelSize, fontWeight: "700" },
            tabBarActiveTintColor: desktopWeb ? colors.bg : colors.primary,
            tabBarActiveBackgroundColor: desktopWeb ? colors.primary : "transparent",
            tabBarInactiveTintColor: colors.muted,
          }}
        >
          <Tabs.Screen name="index" options={{ href: null }} />
          <Tabs.Screen name="learn" options={{ title: "Apprendre", tabBarIcon: learnIcon, headerShown: false }} />
          <Tabs.Screen name="quiz" options={{ title: "Quiz", tabBarIcon: quizIcon, headerShown: false }} />
          <Tabs.Screen name="path/index" options={{ title: "Parcours", tabBarIcon: pathIcon }} />
          <Tabs.Screen
            name="progress/index"
            options={{ title: "Progression", tabBarIcon: progressIcon }}
          />
          <Tabs.Screen
            name="account"
            options={{ title: "Compte", href: IS_DEMO ? null : undefined, tabBarIcon: ({ color, size }) => (
              <Ionicons name="person-circle" color={color} size={size} />
            ) }}
          />
        </Tabs>
        </View>
      </QueryClientProvider>
    </AuthProvider>
  );
}
