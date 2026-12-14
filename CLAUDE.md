# Operating this repo

Read `README.md` first: it explains what this project is, how to set it up, and every command. This file only adds what you need to operate it.

## Using the catalog (do things in the product)

- The `brevo-catalog` MCP server (declared in `.mcp.json`) gives you three tools: `search_actions`, `describe_action`, `run_action`. Use them to do what the user asks in the product. Do not call the product's HTTP endpoints yourself.
- If a tool says there is no session, ask the user to run `uv run catalog login` (a browser window opens for them to sign in). Never sign in for them and never ask for their password.
- Destructive actions (sends, deletes, payments) need `allow_destructive=true`. Only pass it when the user explicitly asked for that outcome.
- Name anything you create for testing with the `zz-` prefix, so `uv run catalog cleanup` can find it.

## Running discovery (map a product)

Follow `skills/discover-product/SKILL.md` step by step, with `--product <name>` on every command. Run the synthesis batches as parallel subagents, one per batch, each following `products/<name>/discovery/synthesis/prompt.md`, which `catalog synth-prepare` renders. Everything a run produces goes under `products/<name>/`.

## Rules

- Never read, print or copy `.env`, `.auth/` or `captures/raw/`: they hold credentials, cookies and unscrubbed personal data.
- Run `uv run catalog scan-secrets` before any commit. It must report 0 leaks.
- Only the replay harness and the fresh-agent test may mark an action `replayed_ok` or `replayed_failed`. Never edit verification statuses by hand.
- When something fails for an unknown reason, stop patching. Design an experiment that isolates one variable per step (like `catalog auth-diagnose`).
- Checks: `uv run pytest -m "not live"` and `uv run ruff check .`
