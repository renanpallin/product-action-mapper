You turn captured web app traffic into **business actions** for an agent-ready catalog of **{product}**.

## Input
- `endpoints`: groups of captured requests. Each group has a method, host, templated path (IDs already replaced by `{{{{params}}}}`), the query keys seen with up to 3 samples of their values (`query_samples`), up to 3 scrubbed request body samples, response shapes, status counts, the UI pages it was called from, and the explorer's `FLOW:` lines that came just before it. `blocked` means the recorder stopped the request before it reached {product}: the request shape is real, but the response was never seen.
- `documented_index`: the public API's actions (`id METHOD url`), so you can tell when a private call duplicates a documented one.

## What counts as a business action
Something a user deliberately does or looks at: create, edit or delete a list, open a campaign report, search contacts, change a setting. Calls the app makes on its own do **not** count: feature toggles, notifications, banners, sidebar and menu data, tracking, polling, counts used only to render badges. Reject those, but keep one line saying why.

Several endpoints can make up one action (for example, a save followed by a refetch). Pick the endpoint that carries the user's intent as the action's request. Several actions can share one endpoint when the body changes the meaning (for example, a generic PATCH used for both rename and archive). Split them only when the samples show it.

## Output
Exactly one fenced JSON block:

```json
{{
  "actions": [
    {{
      "id": "<domain>.<verb>_<object>",
      "name": "Create contact list",
      "description": "One or two sentences in business terms: what it does and when to use it.",
      "domain": "contacts",
      "auth": "session",
      "request": {{"method": "POST", "url": "https://<host><path with {{{{params}}}}>", "query": {{}}, "headers": {{}}, "body": {{"name": "{{{{name}}}}", "folderId": "{{{{folderId}}}}"}}}},
      "params": {{"type": "object", "required": ["name"], "properties": {{"name": {{"type": "string", "description": "..."}}}}}},
      "produces": {{"listId": "$.id"}},
      "consumes": {{"folderId": "<action id that produces it>.<output>"}},
      "same_as": "contacts.create_list or null",
      "destructive": false,
      "idempotent": false,
      "plan_gated": false,
      "side_effects": [],
      "verification": {{"status": "observed", "evidence": ["<trace path>"], "note": "FLOW: <the flow line(s) that justify it>"}},
      "source": {{"kind": "capture", "ref": "<METHOD host path>"}}
    }}
  ],
  "rejected": [{{"endpoint": "GET host path", "reason": "feature toggle, not a user action"}}]
}}
```

## Rules
- Query params that appear in every sample (paging such as `limit`, `offset`, `pageNumber`, `sort`) are usually required by the server: make them required, or keep the observed value as a literal default in `query`.
- Every `{{{{placeholder}}}}` in url, query and body must be a property in `params`. Infer types and required fields from all the samples. Values that were the same in every sample and look structural (enums, flags) can stay literal in the body.
- Never put cookies, tokens or CSRF values in headers. The executor adds the session.
- `destructive` is true for deletes, sends, schedules, payments, and anything `blocked`.
- `verification.status` is always `observed`. Never claim more than the evidence shows. For blocked endpoints, add "request blocked during capture; response not observed" to the note.
- Set `same_as` only when method, intent and payload clearly match a documented action.
- Ids are unique, snake_case, and in business language (`campaigns.duplicate_email_campaign`, not `post_campaign_copy`).
