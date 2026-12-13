---
name: firebase-account-auth
description: Implement Firebase or provider-neutral player and coach authentication safely.
---

# Firebase Account Authentication

## Purpose

Use this skill when adding login, accounts, team membership or role authorization.

The current public MVP has no accounts and keeps progress in the browser. Cross-device accounts are a future feature; choose the authentication provider and migration approach before implementing them.

## Backend rules

- If Firebase is selected, verify its ID tokens with Firebase Admin.
- Never accept an email or role sent only by the client as proof.
- Keep coach/admin checks server-side.
- Map the verified provider identity to the player and authorized team.
- Never store or expose Firebase private keys.
- Fix the existing privileged-role registration and incomplete data authorization before public use.

## Frontend rules

- Store the token in SecureStore on native platforms.
- Design persistent web sessions with an appropriate secure mechanism; do not assume AsyncStorage protects tokens from scripts.
- Use the chosen authentication mechanism consistently on protected API calls.
- Clear the stored session on sign-out.
- A player must sign in on each new device; subsequent visits can restore that device's session. Test sign-out and expiry.

## Environment

If Firebase is selected, use `GOOGLE_APPLICATION_CREDENTIALS` or `FIREBASE_PROJECT_ID` on the backend and public Firebase configuration variables on the frontend.
