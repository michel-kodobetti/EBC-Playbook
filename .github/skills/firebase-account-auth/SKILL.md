---
name: firebase-account-auth
description: Implement Firebase or provider-neutral player and coach authentication safely.
---

# Firebase Account Authentication

## Purpose

Use this skill when adding login, accounts, team membership or role authorization.

## Backend rules

- Verify Firebase ID tokens with Firebase Admin.
- Never accept an email or role sent only by the client as proof.
- Keep coach/admin checks server-side.
- Store the stable Firebase UID and map it to a team.
- Never store or expose Firebase private keys.

## Frontend rules

- Store the token in SecureStore on native platforms.
- Use AsyncStorage only for web fallback.
- Send `Authorization: Bearer <token>` on protected API calls.
- Clear the stored session on sign-out.

## Environment

Use `GOOGLE_APPLICATION_CREDENTIALS` or `FIREBASE_PROJECT_ID` on the backend and public Firebase configuration variables on the frontend.
