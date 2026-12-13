---
name: expo-mobile-app
description: Create, run and maintain Expo React Native screens for iPhone, Android and web.
---

# Expo Mobile App

## Purpose

Use this skill when modifying screens, navigation or React Native behavior.

## Architecture rules

- Put routes in `frontend/app/`.
- Put API hooks and domain types in `frontend/src/features/`.
- Put reusable layout components in `frontend/src/components/`.
- Use Expo Router and React Navigation conventions already present.
- Keep strict TypeScript enabled.
- Preserve the static MVP's local progress and tab-scoped seen-question history unless a change is explicitly requested.

## Screen checklist

1. Use `Screen` and `SectionHeader` for consistent layout.
2. Use `ActivityIndicator` for loading.
3. Display recoverable errors with a retry action.
4. Use stable `key` values for lists.
5. Test both narrow Android screens and iPhone tablets.
6. For quiz changes, check end-of-quiz corrections and persisted progress in the web demo.

## Validation

```powershell
cd frontend
npm run lint
npx tsc --noEmit
npm run start
```
