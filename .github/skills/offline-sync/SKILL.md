---
name: offline-sync
description: Add cached playbook content and retry pending quiz attempts on mobile.
---

# Offline and Synchronization

## Purpose

Use this skill when implementing or changing offline behavior.

## Rules

- Cache remote content by stable content key.
- Preserve server as the source of truth.
- Queue writes with an idempotency key when network is unavailable.
- Never show a successful submission when only a local queue succeeded.
- Retry pending writes when the app resumes.
- Clear queue entries only after a successful server response.

## Existing implementation

- Play and play detail caches use AsyncStorage.
- Pending quiz attempts are stored in `playbook_pending_quiz_attempts_v1`.
- `flushPendingAttempts()` synchronizes pending attempts on app startup.
