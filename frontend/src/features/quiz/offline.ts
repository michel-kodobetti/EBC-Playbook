import AsyncStorage from "@react-native-async-storage/async-storage";

import { apiPost } from "../../lib/api";
import type { SubmitAttemptBody, SubmitAttemptResponse } from "./types";

const QUEUE_KEY = "playbook_pending_quiz_attempts_v1";

export async function queueAttempt(body: SubmitAttemptBody) {
  const raw = await AsyncStorage.getItem(QUEUE_KEY);
  const queue = raw ? (JSON.parse(raw) as SubmitAttemptBody[]) : [];
  queue.push(body);
  await AsyncStorage.setItem(QUEUE_KEY, JSON.stringify(queue));
}

export async function flushPendingAttempts(): Promise<number> {
  const raw = await AsyncStorage.getItem(QUEUE_KEY);
  const queue = raw ? (JSON.parse(raw) as SubmitAttemptBody[]) : [];
  if (!queue.length) return 0;

  const remaining: SubmitAttemptBody[] = [];
  let sent = 0;
  for (const attempt of queue) {
    try {
      await apiPost<SubmitAttemptResponse>("/api/quiz-attempts", attempt);
      sent += 1;
    } catch {
      remaining.push(attempt);
    }
  }

  await AsyncStorage.setItem(QUEUE_KEY, JSON.stringify(remaining));
  return sent;
}
