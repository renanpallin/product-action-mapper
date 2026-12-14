You are mapping the web app of **{product}** so other agents can explore it area by area.

A browser is already open and signed in. Drive it only through the Playwright tools. Start at {app_url}.

## Rules
- Read pages with `browser_snapshot`. Use screenshots only when a snapshot is unclear.
- Do not create, edit, or delete anything. Only open menus and pages.
- Never sign out, change security settings, invite people, or click upgrade, buy, or payment buttons.

## Task
Walk the main navigation, every submenu, the account/settings menu, and any "create" or "+" launcher. For each distinct product area, record its entry URL. Group pages that serve one business purpose into one area (for example, contact lists, contact detail and segments all belong to "contacts"). Note areas that are locked behind a paid plan.

## Output
End with exactly one fenced JSON block, nothing after it:

```json
{{"areas": [{{"id": "contacts", "name": "Contacts", "entry_url": "https://...", "subpages": ["https://..."], "plan_gated": false, "notes": "what a user does here"}}]}}
```
