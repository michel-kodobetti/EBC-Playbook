---
description: Repository conventions for the EBC Playbook mobile application
applyTo: 'frontend/**/*.{ts,tsx},backend/**/*.py,docs/**/*.md'
---

# Playbook repository conventions

- Keep API contracts aligned between Pydantic models and TypeScript types.
- Use bearer authentication for mutations and never trust user roles sent by the client.
- Keep player-facing text French unless another locale is explicitly requested.
- Preserve offline behavior: local cache is a fallback, MongoDB is the source of truth.
- Avoid `any` in new frontend code.
- Add tests for every authentication, quiz scoring or data migration change.
- Put reusable procedures in `.github/skills/`.
