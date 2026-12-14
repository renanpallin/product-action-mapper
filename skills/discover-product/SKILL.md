---
name: discover-product
description: Discover every business action of an unfamiliar web product (documented API and private web app endpoints) and turn them into an executable, verified catalog for AI agents. Use when onboarding a new product into the action catalog.
---

# Discover a product

You turn an unfamiliar SaaS product into a catalog of business actions that a fresh agent can execute. Brevo was the first product. Everything below works the same for the next one; what differs lives in one adapter file, and everything the run produces lands in `products/<product>/` (`discovery/`, `catalog/`, `verification/`). The prompts the agents use are in `prompts/` next to this file.

Every step has a command. Run it, read what it produced, and only then go to the next step.

## 0. Adapter

Create `src/action_catalog/adapters/<product>.py`, copying `brevo.py`. It is found by its file name, so nothing else needs editing. Fill in what you know: API base URL, API key header, spec URL, app URL and host. Every command takes `--product <product>`.

Set `session_probe_url` before anything signs in: `catalog login` only finishes when that endpoint answers 2xx. Find it by signing in once in a normal browser and picking, in the dev tools Network tab, an authenticated read-only JSON endpoint the app calls on every page.

## 1. Credentials and public API

- Put the product's credentials in `.env` (see `.env.example`). The env provider stands in for a vault.
- `catalog smoke-api` proves the API key works with one read-only call.
- `catalog fetch-spec` downloads the OpenAPI spec.

## 2. Sign-in reconnaissance (do not skip)

Sessions are the fragile part. Never assume how they behave: measure it.

1. `catalog login` opens a headed browser. A human signs in once, and finishes any captcha or device check. It also records the account owner's identity values locally, so sanitize can remove them (`catalog refresh-identity` redoes this).
2. `catalog auth-diagnose` signs in once and runs probes ordered from safest to riskiest, re-checking the session after the early ones. Read `discovery/auth_diagnosis.json` and decide:
   - Do exported cookies work over plain HTTP, and do they need the browser's user agent?
   - Do auth cookies rotate? If they do, never share copies of the session.
   - Is headless rejected? `headless_safe` defaults to `False`; set it to `True` only if the diagnosis shows headless works.
   - The last steps can end the session. Run `catalog login` again afterwards.
3. Record what you learned as a decision in `docs/DECISIONS.md`.

## 3. Documented actions

`catalog build` imports every spec operation as a `documented` action. This step is deterministic, with no LLM. Review the destructive and plan-gated flags it guessed.

## 4. Map and explore the web app

1. `catalog broker` opens the signed-in browser with a CDP endpoint and records every API call. It keeps running: start it in a separate terminal before `catalog map` or `catalog explore`. (`catalog explore-all` starts its own brokers.) Dangerous requests (sends, schedules, deletes, payments, sign-out) are recorded, then aborted. Extend `danger_patterns` in the adapter if the product has other irreversible actions.
2. `catalog map`: an agent walks the navigation and writes `discovery/areas.json`. Check it against the product's help center and API domains: a domain with no area is a coverage gap.
3. `catalog explore-all --workers N` explores every mapped area in parallel, using as many workers as the machine and the product's rate limits allow. For Brevo, 7 workers explored all 22 areas and performed flows in 15 (5 stopped at plan gates), but Tickets hit a Cloudflare 429: start with fewer workers, and retry any area that reports a security check alone. Each worker has its own broker and copy of the session. Only do this if step 2 showed copies are safe (no rotation, no revocation). Otherwise run `catalog explore <area>` one area at a time on a single broker. Each agent runs the area's actions with `zz-catalog-test-` data and writes a `FLOW:` line before each one.
4. Read each area report in `discovery/explore/`. Look for areas with zero performed flows: bot detection and rate limits show up there, not as errors. `catalog explore-all` skips areas that already have a report, so re-running it only retries the gaps; `--redo` explores everything again. `--budget` caps what each agent run may spend.

## 5. Sanitize

`catalog sanitize` writes scrubbed traces to `discovery/traces/`. `catalog scan-secrets` must pass before every commit. It looks for the real cookie and key values, not just patterns.

## 6. Synthesize discovered actions

`catalog group`, then `catalog synth-prepare` splits endpoints into batches. Run one LLM subagent per batch, all in parallel, each following `discovery/synthesis/prompt.md` (rendered from `prompts/synthesize.md` by `synth-prepare`) and writing `out-<batch>.json` next to it. `catalog synth-merge` validates everything and reports what it rejected. Group captured requests into business actions. Turn IDs into params, infer the param schema from every sample, link each action to the `FLOW:` lines and traces that justify it, and set `same_as` when it duplicates a documented action. Output goes to `discovery/discovered.json`, validated against the schema, with status `observed`. Run `catalog build` again to merge it into `catalog/catalog.json`.

## 7. Verify

- Write lifecycle scenarios in `verification/scenarios/` (create, read, update, delete, chained through produced IDs, with cleanup steps). `catalog replay` runs every read-only action that needs no params plus every scenario. Deletes only target objects the same run created; sends, schedules and payments are never replayed.
- Write plain-language tasks in `verification/agent_tasks/`, each with a check the harness runs itself. `catalog agent-test --tasks-file <name>` gives each task to a fresh agent with only the MCP server, then reads state back. Include tasks that exist only in the private API.
- When discovered actions fail replay with a client error, `catalog synth-repair` collects them with the API's real error for another LLM pass. The replay harness judges the fix.
- Only these runs may set `replayed_ok` or `replayed_failed`. Inferred stays inferred. Results go to `verification/overlay.json`; `catalog build` and `catalog report` fold them into the catalog and `verification/report.md`.
- `catalog cleanup` lists objects left behind by any run (test prefix only); `--yes` deletes them.

## Rules

- Agents never see passwords or cookies. They go through the broker or the executor.
- Never touch data you did not create.
- When something fails for an unknown reason, stop patching. Design an experiment that isolates one variable per step, like `auth-diagnose` does.
