# Plan

Goal: a catalog of Brevo's business actions that a fresh AI agent can execute, and a discovery process that works the same way on the next product.

This is the plan as executed. The section [How the plan changed](#how-the-plan-changed) lists what moved during execution and why.

## Framing

A business action is something a user can do by clicking around the product. In Brevo, actions reach the backend through two surfaces:

- **Documented**: the public REST API, authenticated with an API key. It has an OpenAPI spec, so these actions can be imported deterministically.
- **Discovered**: the internal endpoints the web app calls, authenticated with a signed-in session. Nothing documents them, so an agent has to find them by using the product.

An inferred action is only a hypothesis. So every action carries a verification status, and only real runs can raise it:

`documented` (in the spec) → `observed` (seen in real traffic) → `replayed_ok` / `replayed_failed` (run for real by the replay harness or by a fresh agent).

## Principles

1. **Models propose, code verifies.** Every LLM step is followed by a deterministic check: schema validation, the replay harness, or a state read-back. Nothing an agent says counts as evidence.
2. **A generic engine plus one adapter per product.** Everything Brevo-specific (hosts, auth header, sign-in screens, danger patterns) lives in `adapters/brevo.py`. Everything Brevo produced lives in `products/brevo/`.
3. **Measure the fragile parts before building on them.** Sessions are investigated with a controlled experiment (`catalog auth-diagnose`), not assumed.
4. **Agents never see secrets.** One session broker signs in. The executor adds auth to each call.
5. **Never touch data we did not create.** Test objects carry a `zz-` prefix, and dangerous requests are blocked at the browser during exploration.

## Pipeline

```
                     ┌─ documented ── OpenAPI spec ──────────────────────────────────┐
adapter + vault ─────┤                                                               ├─► catalog.json ─► MCP server / CLI
                     └─ discovered ── map ─► explore ─► sanitize ─► group ─► synthesize ┘        │
                                       (parallel agents,          (LLM workers,                ▼
                                        traffic recorded)          schema-checked)    replay harness + fresh agents
                                                                                               │
                                                                                     verification overlay ─► catalog.json
```

| Phase | What happens | AI or code | Output (under `products/<product>/`) |
|---|---|---|---|
| 0. Adapter | Declare what differs for this product | human, one file | `src/action_catalog/adapters/<product>.py` |
| 1. Sign-in reconnaissance | One sign-in, then probes from safest to riskiest, re-checking the original session after the early ones | code | `discovery/auth_diagnosis.json` |
| 2. Documented | One action per OpenAPI operation | code | `discovery/openapi.yml` → `catalog/catalog.json` |
| 3. Map | An agent walks the navigation and lists the product's areas | agent | `discovery/areas.json` |
| 4. Explore | One agent per area, in parallel, each driving its own signed-in, recorded browser | agents | `discovery/explore/`, raw traffic (local) |
| 5. Sanitize | Scrub cookies, tokens and personal data; scan for real secret values | code | `discovery/traces/` |
| 6. Group | Requests become endpoints; IDs become params; `FLOW:` lines attached | code | `discovery/endpoints.json`, `discovery/flows.jsonl` |
| 7. Synthesize | Parallel LLM workers turn endpoint batches into named actions | agents, then schema check | `discovery/synthesis/`, `discovery/discovered.json` |
| 8. Verify | Replay read-only actions and lifecycle scenarios; fresh agents run plain-language tasks | code, then agents | `verification/` |
| 9. Serve | Three MCP tools: search, describe, run | code | MCP server, CLI |

## Session broker

Signing in is the fragile part, so it is investigated per product.

- **One owner.** A broker owns one persistent browser profile per account. It is the only thing that signs in.
- **Two ways in.** Automatic (email, password and optional TOTP from the vault) or a human handoff in the same window, for captcha or device checks.
- **Validity is proven, not guessed.** A session counts only if an authenticated endpoint answers 2xx.
- **The transport is chosen from the diagnosis:**

| If the diagnosis shows | Private actions run through |
|---|---|
| exported cookies work over plain HTTP and nothing gets revoked | plain HTTP (fastest, most portable). This is Brevo's case. |
| the session only works inside the browser, or copies get revoked | the broker's live browser: requests sent from its context, one session, no copies (designed, not built: Brevo did not need it) |

Parallel explorers each get a copy of the session. That is safe for Brevo only because the diagnosis showed the auth cookie did not rotate and copies did not revoke each other, and the same session then served the whole run.

## Output shape

```json
{
  "product": "brevo",
  "generated_at": "...",
  "documented": [ /* public API actions, auth: api_key */ ],
  "discovered": [ /* web app actions, auth: session */ ]
}
```

One discovered action, as it appears in the catalog (trimmed):

```json
{
  "id": "contacts.create_segment",
  "name": "Save contact filter as segment",
  "domain": "contacts",
  "auth": "session",
  "request": {
    "method": "POST",
    "url": "https://segments-api.brevo.com/segment",
    "body": { "name": "{{name}}", "fe_query": "{{fe_query}}", "category_id": "{{category_id}}", "source": "listing" }
  },
  "params": { "type": "object", "required": ["name", "fe_query", "category_id"], "properties": { "...": {} } },
  "produces": { "segmentId": "$.data.id" },
  "same_as": null,
  "destructive": false,
  "verification": {
    "status": "replayed_ok",
    "by": "fresh_agent",
    "evidence": ["products/brevo/verification/agent/20261213T215515Z/report.json"]
  },
  "source": { "kind": "capture", "ref": "POST segments-api.brevo.com/segment" }
}
```

The full schema is `products/brevo/catalog/schema.json`, exported from the Pydantic models.

## Verification

Two independent runs, both starting from nothing but the catalog and the saved session (agents never see credentials):

1. **Replay harness.** Every read-only action that needs no params, plus lifecycle scenarios: create, read, update, delete, chained through produced IDs, always cleaning up. Deletes only ever target objects the same run created. Sends, schedules, payments and account-wide settings are never replayed.
2. **Fresh agents.** A new `claude -p` session per task, with no built-in tools and only the catalog MCP server. The harness reads the main result of each task back from the product.

A verification is tied to the fingerprint of the definition it ran. If an action's request or params change, its status falls back until it runs again.

## How the plan changed

| Planned | What happened | Why |
|---|---|---|
| Explore areas one at a time on one shared browser | 7 parallel workers, each with its own broker and session copy | One area took about 25 minutes. Parallel copies were safe only after the diagnosis showed the cookie did not rotate and copies did not revoke it. |
| Assume the session works like a normal cookie | Built `auth-diagnose` first and chose plain HTTP from its evidence | Several sign-ins died for unknown reasons. The experiment showed that headless Chrome is rejected (403) while plain HTTP with the signing-in browser's user agent works. Our checks had been running headless or with Python's user agent, which explains the failures. |
| Synthesis output is final once it validates | A repair loop sends replay failures back to an LLM worker with the API's real error | Replay showed listing actions missing required paging params. The root cause was in the grouping code, fixed at the source too. |
| `{{session.csrf}}` placeholders for CSRF tokens | Not needed for the app's JSON APIs. The legacy endpoints that need one are a known gap. | The captured traffic showed which endpoints actually need tokens. |
| One fresh-agent run on public actions | A second run with tasks that exist only in the private API | Public-only tasks would not prove the discovered half of the catalog. |
| Retry on 401/403 by re-reading tokens | Dropped. A session either probes 2xx or the user runs `catalog login`. | Brevo sets the auth cookie to expire after 15 days, and the diagnosis showed it did not rotate, so there is nothing to refresh mid-run. |

## Risks and how they played out

| Risk | Mitigation | Outcome |
|---|---|---|
| Captcha or 2FA on sign-in | Headed sign-in with a human handoff in the same window | reCAPTCHA let automatic sign-in through; Brevo's new-device email code needed one human step |
| Explorers send real emails or delete things | Dangerous requests recorded, then aborted at the browser | 39 flows blocked; it also blocked some harmless requests, and those rules were narrowed |
| Secrets or personal data in tracked files | Scrubbing plus `scan-secrets`, which searches for the real values | Caught the owner's name twice before any commit |
| Internal APIs spread over many hosts | Capture every product host, group by host and path | 41 internal hosts in the catalog |
| Bot detection and rate limits | Headed browsers only, staggered launches | Tickets hit a Cloudflare 429 and Conversations wiped its page in the automated browser: both are known gaps |
| Plan-gated features | Flag from the product's own refusals, and keep flags inferred from the spec apart | 44 public actions flagged: 14 refused by Brevo on the free plan, 30 from the spec; 29 gated flows in the UI |
