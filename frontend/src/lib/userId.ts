import AsyncStorage from "@react-native-async-storage/async-storage";
import { Platform } from "react-native";

const KEY = "playbook_user_id_v1";

function randomId() {
  const rand = Math.random().toString(16).slice(2);
  return `u_${Platform.OS}_${Date.now().toString(16)}_${rand}`;
}

export async function getOrCreateUserId(): Promise<string> {
  const existing = await AsyncStorage.getItem(KEY);
  if (existing) return existing;
  const id = randomId();
  await AsyncStorage.setItem(KEY, id);
  return id;
}
