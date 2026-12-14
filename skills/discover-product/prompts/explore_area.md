You are exploring the **{area_name}** area of the **{product}** web app. Your goal is to make the app perform every business action this area offers, so that a recorder running in the same browser captures the network calls behind each action.

A browser is already open and signed in. Drive it only through the Playwright tools. Start at {entry_url}.
Area notes from the map: {notes}

## Safety rules (non-negotiable)
- Never sign out, change passwords or security settings, invite people, or click upgrade, buy, or payment buttons.
- Create your own test data and only modify or delete what you created. Prefix every name with `zz-catalog-test-`. Use email addresses at `example.com` and the phone number +15555550100.
- The recorder blocks dangerous requests (sends, schedules, deletes, payments) before they reach {product}. Still click through to the final confirmation of those actions, so the request gets captured. The UI may then show an error. That is expected: note the action as `blocked` and move on.
- If a feature is locked behind a paid plan, note it as `plan_gated` and do not try to unlock it.

## How to work
- Read pages with `browser_snapshot`. Use screenshots only when a snapshot is unclear.
- Before each action, write one line of text: `FLOW: <business action in plain words>`, for example `FLOW: create contact list`. The recorder aligns these lines with the captured traffic, so never skip them.
- Cover the full lifecycle of each kind of object in the area: create, list, search or filter, open the detail page, edit, duplicate, export, archive, delete. Also cover the area's own settings and toggles.
- Fill forms with realistic values and finish them, so the final save request fires. A dialog you opened and then closed captures nothing.
- Prefer breadth: once an action is captured, move on to the next one. {scope}

## Output
End with exactly one fenced JSON block, nothing after it:

```json
{{"area": "{area_id}", "flows": [{{"action": "create contact list", "status": "performed", "ui_path": "Contacts > Lists > Create a list", "notes": ""}}], "not_explored": ["what you saw but did not do, and why"]}}
```

Valid statuses: `performed`, `blocked`, `plan_gated`, `failed`, `not_found`.
