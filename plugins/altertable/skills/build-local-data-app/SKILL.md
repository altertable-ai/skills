---
name: build-local-data-app
description: "Builds and runs Altertable data apps locally with the CLI. Use only when the user explicitly wants local development or a CLI scaffold; use build-data-app for any other Altertable data app request."
compatibility: Requires Altertable CLI app commands and authorized lakehouse access
metadata:
  author: Altertable
---

# Build a local data app

Build Altertable data apps locally with the CLI, only when the user explicitly wants local development or a CLI scaffold. Use `build-data-app` for any other request, including converting a local app to a hosted one.

Use `query-altertable` to find and verify data, and `analyze-product-behavior` for product analytics metrics.

Use [Data-app use cases](../build-data-app/references/use-cases.md) to select the local starter and follow the shared SDK workflow.

## Workflow

Pass the same `--profile <profile>` to every `altertable` command.

1. Run `altertable profile show` to confirm the organization and environment, and `altertable app --help` for available commands.
2. Get the source.
   - New app: `altertable app create <name> --dir <path>`. Adapt the selected starter in the scaffold's app-owned files (`app.ts` for queries, `src/operations.ts` for operations, and `src/App.tsx` for views). Keep its generated identity, scope, configuration, local query adapter, and server. Leave installed packages unchanged. Do not assume a starter-selection flag exists; check the CLI help.
   - Existing hosted app: download its current source with `altertable app pull <slug> --file <path>` before changing anything.
3. Write the app and verify its queries against live data. Define check inputs that exercise those queries.
4. Run `altertable app check --dir <path>`, then again with `--lakehouse` to run against live data. Fix failures until both pass.
5. Run `altertable app dev --dir <path>`.
6. Open the local URL and verify data, filters, loading, and error states. Fix runtime issues and repeat from step 4.

If the CLI is blocked, report the failing command. MCP can help discover data but cannot run a local app, and its credentials are separate from the CLI profile's, so confirm both target the same organization and environment. Use `--without-profile` only for a requested offline prototype; it cannot verify live data. Report any check you could not run.
