---
name: mobile-deployment
description: Prepare GitHub Actions, iOS and Android builds and store publication.
---

# Mobile Deployment

## Purpose

Use this skill when preparing a release or publishing iPhone and Android builds.

## Public web MVP

- GitHub Pages serves the static demo without an API, accounts or MongoDB. Its results stay in the browser and its playbook and answers are public.
- Verify the Pages workflow and the published site after pushing. Node.js is needed for the build, not for players using the site.
- A future connected version needs separately hosted secure services; do not deploy the current backend publicly as-is.

## Release checklist

- Set unique `ios.bundleIdentifier`.
- Set unique `android.package`.
- Set public backend HTTPS URL.
- Configure store signing secrets outside source control.
- Run frontend lint and type-check.
- Run backend tests.
- Test an APK and a TestFlight/internal build.
- Prepare privacy policy and store metadata.
- Use separate development, staging and production environment values.
