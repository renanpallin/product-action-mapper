# Action Catalog

**Point it at a product, and it maps everything a user can do there into a catalog an AI agent can run.**

Action Catalog explores another product the way a user would: agents click through the web app while every call it makes is recorded, and the public API spec is imported alongside. The result is a catalog of business actions, such as "create a contact", "add a contact to a list" or "save a segment". Each action carries the exact request behind it, its parameters, and proof of whether it was actually run. Another AI agent then uses that catalog to operate the product, including the many actions the public API does not offer, without repeating any UI steps or ever seeing a password.

The first adapter is for [Brevo](https://www.brevo.com). The result is in [`products/brevo/catalog/`](products/brevo/catalog/): [`catalog.json`](products/brevo/catalog/catalog.json) for agents, and [`CATALOG.md`](products/brevo/catalog/CATALOG.md) to browse.

## Results on Brevo

| | Actions | Replayed OK | Failed | Not yet run |
|---|---|---|---|---|
| **Discovered** (web app, session) | **274** in 33 domains, 41 internal hosts | **184** (67%) | 3 | 87 (`observed`) |
| **Documented** (public API, API key) | **321** in 37 domains | **82** | 19 | 220 (`documented`) |

"Replayed OK" combines three kinds of proof. Of the 184 discovered actions, 129 ran in lifecycle scenarios, 40 are read-only calls with no params, and 15 were run by a fresh agent. Of the 82 documented ones, 24 ran in scenarios, 33 are read-only calls, and 25 were run by a fresh agent.

- **Most discovered actions go beyond the public API.** 209 of the 274 have no `same_as` link to a public action (the other 65 link to their documented twin), and 128 of those 209 replayed successfully.
- **Fresh agents passed 10 of 10 tasks**, using only the MCP server: 6 on the public API and 4 that exist only in the private API (creating a segment, saving a contact view, duplicating a list, and cleaning up after them). After each task the harness read the main result back from Brevo; it does not trust the agent's answer.
- **Private writes were proven, not just captured.** 91 of the 156 discovered write actions ran successfully: 82 in lifecycle scenarios (create, read, update, delete, on objects the run created, with cleanup) and 9 more inside fresh-agent tasks. All of it over plain HTTP, with no browser.
- **Plan gates keep their evidence.** 44 public actions are flagged `plan_gated`. For 14 of them Brevo itself refused the call on this account, because the plan is not eligible or the feature is not activated (for example "plan not eligible for using whatsapp"), and the refusal is quoted in `verification.note`; the other 30 are inferred from the spec. Exploration hit 29 more plan-gated flows in the UI.
- **Coverage.** A map agent listed 22 product areas, and 7 parallel explorer agents ran 334 UI flows across them: 236 performed, 39 blocked by the safety guard, 29 plan-gated, 24 failed and 6 not found. Two areas, Tickets and Conversations, never loaded in the automated browser (see the gaps). The capture held 453 distinct internal endpoints: 248 became actions, 203 were rejected as app noise (feature flags, tracking, polling), each with a reason (`rejected_endpoints.json` lists 264: the other 61 are static files from an earlier grouping), and 2 were synthesized into actions whose ids duplicated others, so they were dropped at merge.

Terms like `observed`, `same_as` and `plan_gated` are defined in [The catalog](#the-catalog). Full breakdown: [`products/brevo/verification/report.md`](products/brevo/verification/report.md).

# Setup

Prerequisites:

- Python 3.12 and [uv](https://docs.astral.sh/uv/)
- Google Chrome (sign-in and exploration use your installed Chrome; set `PLAYWRIGHT_CHANNEL=""` to use Playwright's bundled Chromium instead)
- A Brevo account; the free plan works. Use a dedicated test account: verification runs create and delete `zz-` test objects
- The [Claude Code](https://code.claude.com/docs/en/overview) CLI, signed in: to operate Brevo through Claude, to run the fresh-agent test, and to run discovery
- Node.js, only to run discovery again (`npx` starts the Playwright MCP server the explorers use)

Run every command from the repo root. Install and add your credentials:

```bash
uv sync
cp .env.example .env
```

Fill in `.env`:

| Key | Required | Where to find it |
|---|---|---|
| `BREVO_API_KEY` | yes | in your Brevo account settings, SMTP & API > API Keys |
| `BREVO_EMAIL`, `BREVO_PASSWORD` | only for `catalog login --auto` | your Brevo sign-in |
| `BREVO_TOTP_SECRET` | only if your account has app-based 2FA | the base32 secret from your authenticator setup |

Check that the key works with one read-only call:

```bash
uv run catalog smoke-api
```

`.env` stands in for the credential vault the consuming agent would have. Credentials are read only through `src/action_catalog/core/credentials.py`, so a real vault is one provider class away. Agents never see the password or the cookies: the executor adds auth to each call.

# How to use

The project is already configured for Brevo: the adapter is in place and the catalog is built. You only need to sign in once, then pick what to run.

## 1. Sign in once

```bash
uv run catalog login            # a Chrome window opens: sign in (finish any 2FA); it closes by itself
uv run catalog check-session    # proves the saved session works without the browser
```

With `BREVO_EMAIL` and `BREVO_PASSWORD` in `.env`, `uv run catalog login --auto` fills the form itself; you only type the code Brevo emails when it sees a new device. The session is saved under `.auth/` (gitignored). Brevo sets its auth cookie to expire after 15 days; run `catalog login` again after that.

## 2. Let it run

**Ask Claude to operate Brevo.** Open Claude Code in the repo folder:

```bash
claude
```

On first start, approve the `brevo-catalog` MCP server (declared in `.mcp.json`). Then ask in plain language, for example: *"Create a contact list called zz-demo and add a contact named Ada to it."* Claude finds the actions in the catalog and runs them; `CLAUDE.md` tells it how to operate the repo safely.

**Plug the catalog into any other agent** that speaks MCP:

```json
{
  "mcpServers": {
    "brevo-catalog": {
      "command": "uv",
      "args": ["run", "--directory", "/path/to/this/repo", "catalog-mcp"]
    }
  }
}
```

The server exposes three tools: `search_actions` (find an action by intent), `describe_action` (params schema, what it consumes and produces, verification status), and `run_action`. Destructive actions need `allow_destructive=true`.

**Use the command line:**

```bash
uv run catalog list "contact list"
uv run catalog run contacts.get_lists --params '{"limit": 5}'
uv run catalog run contacts.delete_list --params '{"listId": <id of a zz- test list>}' --allow-destructive
```

**Re-run the verification on your account:**

```bash
uv run catalog replay                            # read-only sweep plus every lifecycle scenario
uv run catalog agent-test                        # fresh agents, public-API tasks
uv run catalog agent-test --tasks-file private   # fresh agents, private-only tasks
uv run catalog build && uv run catalog report    # fold the results into catalog.json and report.md
uv run catalog cleanup                           # list leftover zz- test objects; --yes deletes them
```

These write new runs under `products/brevo/verification/` and update `overlay.json` with your account's results, so use `git diff` to compare them with ours. Everything they create carries a `zz-` prefix and is deleted at the end of each scenario; nothing is ever sent.

**Run discovery again.** Open `claude` in the repo and ask it to *"run the discovery process for brevo"*. It resumes from what is already in `products/brevo/` (areas with a report and endpoints already synthesized are skipped); ask for a fresh run to re-explore everything with `explore-all --redo`. It follows [`skills/discover-product/SKILL.md`](skills/discover-product/SKILL.md): map the areas, explore them with parallel agents (a browser window opens per worker), sanitize, synthesize actions with parallel subagents, rebuild the catalog and verify it.

**Another product** (not tested yet): add one adapter file, `src/action_catalog/adapters/<product>.py`, with the product's URLs and sign-in details, then ask Claude to run the same skill with `--product <product>`.

# The catalog

[`products/brevo/catalog/catalog.json`](products/brevo/catalog/catalog.json) is the source of truth, validated by `schema.json` next to it (exported from the Pydantic models in `src/action_catalog/core/models.py`). [`CATALOG.md`](products/brevo/catalog/CATALOG.md) is a generated human index. It has two sections:

- **documented**: one action per operation in Brevo's OpenAPI spec, auth `api_key`.
- **discovered**: actions synthesized from the web app's real traffic, auth `session`. When one duplicates a documented action, `same_as` links them.

Each action carries a request template, a JSON Schema for its params, `produces` / `consumes` (the dependency graph, for example `contacts.add_contact_to_list` consumes `listId` from `contacts.create_list`), `destructive`, `idempotent`, `plan_gated`, and a `verification` block with its evidence.

Verification is a ladder, and an action only moves up with proof:

| Status | Meaning |
|---|---|
| `documented` | exists in the API spec, never run |
| `observed` | seen in real web app traffic during exploration |
| `replayed_ok` / `replayed_failed` | run for real by the replay harness or by a fresh agent; OK means the request succeeded (HTTP 2xx) |

A verification only counts for the exact definition it ran: if an action's request or params change, it drops back until it runs again. `destructive` (sends, deletes, costs money) is a gate for agents. Replay scenarios are written to delete only objects the same run created, and replay never runs sends, schedules or payments.

# How it works

```mermaid
flowchart LR
    you["You, once"] --> broker["Session broker: signs in"]
    vault[("Credential vault (.env)")] -. "--auto" .-> broker

    subgraph discover["1. Discover"]
        spec["OpenAPI spec"] --> documented["Documented actions"]
        broker --> explorers["Explorer agents, 7 in parallel"]
        explorers --> traffic["Recorded traffic, dangerous calls blocked"]
        traffic --> sanitize["Sanitize"] --> group["Group into endpoints"]
        group --> synth["LLM synthesis, schema-checked"] --> discovered["Discovered actions"]
    end

    documented --> catalog[("2. catalog.json")]
    discovered --> catalog

    subgraph verify["3. Verify"]
        replay["Replay harness"]
        fresh["Fresh agents, MCP only"]
    end

    catalog --> replay
    catalog --> fresh
    replay --> overlay["overlay.json"]
    fresh --> overlay
    overlay --> catalog

    catalog --> mcp["MCP server / CLI"] --> agent["Consuming agent"]
    broker -. "session, never the password" .-> mcp
```


1. **Sign-in reconnaissance.** `catalog auth-diagnose` measures how the product's session behaves before anything is built on it: one sign-in, then probes ordered from safest to riskiest, re-checking the original session after the early ones. For Brevo it showed that exported cookies work over plain HTTP with the browser's user agent, that the `auth` cookie did not rotate while we watched (only a third-party tracking cookie, `_twsid`, changed; the same session then served the whole run, 7 parallel workers included), and that headless Chrome is rejected. Everything else follows from that evidence (`products/brevo/discovery/auth_diagnosis.json`).
2. **Documented actions** come from the OpenAPI spec, deterministically.
3. **Exploration.** A map agent lists the product's areas. Explorer agents (`claude -p` with only the Playwright MCP server) then cover the areas in parallel. Each worker has its own capture broker: a headed, signed-in browser that records every API call and blocks anything that would send, delete, pay, invite or sign out, recording the request but never letting it reach Brevo. Explorers write a `FLOW:` line before each action, which ties captured traffic to the UI step behind it.
4. **Sanitize.** Cookies, tokens and personal data are scrubbed before anything is written to tracked files, including the account owner's own name and email. `catalog scan-secrets` checks every file git would commit for the real secret values.
5. **Synthesis.** Requests are grouped into endpoints deterministically (IDs become params). Parallel LLM subagents then turn endpoint batches into named business actions with param schemas, and every output is validated against the schema before it is merged. Each worker's raw output is kept in `products/brevo/discovery/synthesis/`, so `catalog synth-merge` followed by `catalog build` reproduces the catalog byte for byte from the repo alone.
6. **Verification.** The replay harness runs read-only actions plus lifecycle scenarios. A fresh agent with only the MCP server gets plain-language tasks, and the harness checks each outcome by reading state back.

The whole process is written up as a reusable skill, with the prompts it uses: [`skills/discover-product/`](skills/discover-product/SKILL.md). The plan behind it, and how it changed during execution, is in [`docs/PLAN.md`](docs/PLAN.md). Assumptions and tradeoffs are in [`docs/DECISIONS.md`](docs/DECISIONS.md).

# Repository layout

The engine is generic; everything about one product lives in its adapter and its product folder. The product folder follows the same three steps as the work: **discover**, **catalog**, **verify**.

```
src/action_catalog/          the engine (product-agnostic)
  adapters/                  what differs per product: brevo.py holds every Brevo-specific setting
  auth/                      session broker and the sign-in diagnosis
  discover/                  spec import, capture broker, explorer agents, sanitize, group, synthesis
  build/                     assemble catalog.json, infer dependencies, generate reports
  verify/                    replay harness, fresh-agent test, cleanup of test objects
  runtime/                   what a consuming agent uses: executor and MCP server
  core/                      catalog models, credential providers, HTTP client, paths
  cli.py                     every step as a `catalog` command

products/brevo/              everything the engine produced for Brevo
  catalog/                   catalog.json (the deliverable), schema.json, CATALOG.md
  discovery/                 spec, auth diagnosis, area map, explorer reports, scrubbed traces,
                             endpoints, LLM synthesis outputs, discovered.json
  verification/              scenarios, agent tasks, replay and agent runs, overlay.json, report.md

skills/discover-product/     the discovery process as a skill, plus the agents' prompts
CLAUDE.md, .mcp.json         how Claude Code operates this repo, and the catalog's MCP server for it
docs/                        PLAN.md (approach and how it changed), DECISIONS.md (assumptions and tradeoffs)
tests/                       unit tests, plus two live checks marked `live`
```

Adding a product means one new file in `adapters/` (found by name, with no registry to edit) and running the skill. Its output lands in `products/<product>/`.

# How AI was used

The pipeline is an AI system with deterministic checks around every model step. Models propose, and code verifies.

| Step | AI | What checks it |
|---|---|---|
| Plan, code, orchestration | Claude Code (Opus) as the main thread | 48 tests, ruff, and the replay harness |
| Documented import | a subagent wrote the OpenAPI importer | unit tests on a fixture plus the real spec (321 ops, unique ids, every placeholder bound) |
| Map and exploration | `claude -p` (Sonnet) with the Playwright MCP server, 7 in parallel | the capture broker records the traffic and blocks dangerous requests; nothing the agent says counts as evidence |
| Synthesis | 16 Claude Code subagents in three waves, one per batch of endpoints, run in parallel | Pydantic schema plus extra checks (every placeholder bound, `consumes` must exist, no credential headers, `observed` only) |
| Repair | a subagent gets the API's real error for each failed action | the replay harness judges the fix again |
| Scenarios | subagents wrote 20 private lifecycle scenarios from the evidence | the harness runs them; failures stay failures |
| Fresh-agent test | `claude -p` (Sonnet), no built-in tools, only the catalog MCP | the harness reads state back after each task |

## What I had to correct

- **Sequential work that should have been parallel.** The AI started exploring the product one area at a time: about 25 minutes per area, for 22 areas. I stopped it and specified the parallel design: one worker per area, each with its own browser, copy of the session, capture log and explorer agent, pulling from a shared queue. Synthesis followed the same pattern, with one subagent per batch of endpoints. Copying the session was safe only because the sign-in diagnosis had shown it did not rotate and copies did not revoke it.
- **Guess-patching instead of an experiment.** Sign-in kept failing, and the AI kept patching hypotheses (a half-finished 2FA, token rotation), which cost several manual logins. I had it stop and design one controlled experiment instead. `catalog auth-diagnose` settled it in one run: it showed that headless Chrome is rejected (403) while plain HTTP with the signing-in browser's user agent works. Our checks had been running headless or with Python's user agent, which explains the failures.
- **Personal data in the evidence.** The sanitizer's key list missed Brevo's `fname`/`lname` fields, then the first fix over-corrected and corrupted URLs. A grep for the account owner's real name before any commit caught both. The fix is structural: the owner's identity values are recorded locally at sign-in, removed everywhere, and `scan-secrets` fails if any appears in a tracked file.
- **A bug the replay found upstream.** Five synthesized listing actions failed replay for missing paging params. The cause was in the grouping code, which had dropped query values, not in the LLM. It was fixed at the source, and a repair loop now sends each replay failure back to an LLM worker with the API's real error. All five then passed; a sixth failure in the same batch needed the meetings auth header and stayed a known gap.
- **A safety guard that was too eager.** The block list matched billing words in request bodies, so creating a sign-up form (`"type": "subscription"`) was never sent. Synthesis workers spotted it in the evidence, and body matching was narrowed to send and schedule.

# Known gaps and limitations

- **Two product areas have no coverage.** Tickets never loaded: Cloudflare answered 429 with a security check, most likely because 7 parallel explorers hit the product at once. Conversations wiped its own page in the automated browser (`botDetector.js`). Neither was bypassed. Re-exploring Tickets alone, with one worker, is the obvious next step.
- **The fresh-agent checks are shallow.** Each task's check reads back its main object only. For example, `duplicate_list` confirms a list with the name exists, not that it is a copy, and the `question` task passes if the number appears in the answer. Every successful call inside a passed task is credited as fresh-agent verified, even when the check did not cover it. The `segment` task also tells the agent to create the folder first, which works around the missing dependency link below.
- **One account, one run.** Everything was verified on one free account, with one replay run and one attempt per task. A second account and repeated runs would turn the results into pass rates.
- **87 discovered actions are `observed` only.** They were captured, but no scenario has run them yet. Most are writes whose input values cannot be safely invented, or that would change account-wide settings.
- **Never replayed on purpose:** sends, schedules, exports, imports, payments, account settings and AI generation. Their request shapes were captured, and some were blocked before reaching Brevo, so their responses are unknown.
- **Meetings needs an extra header.** The meetings API wants an `application_hash` that the web app computes client-side, so those actions fail replay with 401 (decision 25).
- **Legacy `my.brevo.com` endpoints need a CSRF token** in the form body. The broker does not fetch it yet.
- **Automatic sign-in needs one human step on a new device.** `catalog login --auto` was tested end to end from a fresh profile: it filled the email and password and got past reCAPTCHA. Brevo then asked for its new-device email code, which a person entered in the same window, and the saved session was verified after the window closed. Whether TOTP 2FA (supported via `BREVO_TOTP_SECRET`) replaces the email check was not tested.
- **Session copies are safe for Brevo only because of the diagnosis.** For a product whose auth cookie rotates, run explorers one at a time on a single browser instead.
- **Plan-gated coverage depends on the free plan.** Landing pages, phone, loyalty, analytics and missions are behind paid plans, so their explorers stopped after a few flows. Enterprise, WhatsApp and e-commerce are catalogued from the spec and the UI, but could not be exercised.
- **The two sections shape params differently.** Documented actions take the whole request body as one `body` param, as the spec defines it; discovered actions take flat params. Agents handled both, but a uniform shape would be easier.
- **Some synthesized flags are too cautious, and some links are missing.** A few harmless writes are flagged `destructive` (creating a sign-up form, duplicating a campaign), so an agent has to pass `allow_destructive` for them. Dependency inference misses some links: `contacts.create_segment` needs a folder id but lists no producer for it.
- **A few replays fail for reasons outside the catalog's control.** Besides the 14 plan gates, 5 public actions failed: 3 got 403 "Forbidden" on this account (coupons and e-commerce) and 2 got 400 because the spec does not mark params they require. One discovered action, `forms.update_form_design`, got 400 for an invalid design payload.
- **Ids are generated.** A few are long or awkward (for example `ecommerce.get_ecommerce_attribution_metric_by_conversion_source_and_conversion_source_id`), and two duplicate synthesized ids were dropped at merge.

**With more time:** re-explore Tickets with a single worker, give every fresh-agent task a check for each claim it makes and credit only the actions those checks cover, generate scenarios for the remaining `observed` writes, teach the broker to fetch CSRF tokens and app-level headers like the meetings hash, flatten documented params into the same shape as discovered ones, add a scheduled re-verification run to catch drift, and run the skill on a second product to prove the adapter boundary. Then make onboarding a product friendlier: a guided interface to register a new product and follow its discovery, usable by someone without development experience, instead of editing an adapter file and running CLI commands.
