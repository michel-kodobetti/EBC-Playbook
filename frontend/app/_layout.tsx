import React from "react";
import { Tabs } from "expo-router";
import { Ionicons } from "@expo/vector-icons";
import { QueryClientProvider } from "@tanstack/react-query";

import { queryClient } from "../src/lib/queryClient";
import { colors } from "../src/theme/colors";
import { AuthProvider } from "../src/features/auth/AuthProvider";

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
  return (
    <AuthProvider>
      <QueryClientProvider client={queryClient}>
        <Tabs
        screenOptions={{
          headerStyle: { backgroundColor: colors.bg },
          headerTitleStyle: { color: colors.text },
          tabBarStyle: { backgroundColor: colors.card, borderTopColor: colors.border },
          tabBarActiveTintColor: colors.primary,
          tabBarInactiveTintColor: colors.muted,
        }}
      >
        <Tabs.Screen name="learn" options={{ title: "Apprendre", tabBarIcon: learnIcon }} />
        <Tabs.Screen name="quiz" options={{ title: "Quiz", tabBarIcon: quizIcon }} />
        <Tabs.Screen name="path/index" options={{ title: "Parcours", tabBarIcon: pathIcon }} />
        <Tabs.Screen
          name="progress/index"
          options={{ title: "Progression", tabBarIcon: progressIcon }}
        />
        <Tabs.Screen
          name="account"
          options={{ title: "Compte", tabBarIcon: ({ color, size }) => (
            <Ionicons name="person-circle" color={color} size={size} />
          ) }}
        />
        </Tabs>
      </QueryClientProvider>
    </AuthProvider>
  );
}
