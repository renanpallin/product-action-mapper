# Verification report: brevo

Status ladder: `documented` (spec only) < `observed` (seen in real traffic) < `replayed_ok` / `replayed_failed` (run for real by the replay harness or a fresh agent). Only those two runs can set `replayed_*`.

## Status by domain

| Section | Domain | Actions | documented | observed | replayed_ok | replayed_failed | Plan-gated |
|---|---|---|---|---|---|---|---|
| discovered | account | 4 | 0 | 2 | 2 | 0 | 0 |
| discovered | assistant | 1 | 0 | 1 | 0 | 0 | 0 |
| discovered | automation | 24 | 0 | 21 | 3 | 0 | 0 |
| discovered | billing | 3 | 0 | 2 | 1 | 0 | 0 |
| discovered | companies | 17 | 0 | 3 | 14 | 0 | 0 |
| discovered | contacts | 65 | 0 | 9 | 56 | 0 | 0 |
| discovered | content | 10 | 0 | 3 | 7 | 0 | 0 |
| discovered | crm | 7 | 0 | 3 | 4 | 0 | 0 |
| discovered | custom_objects | 1 | 0 | 0 | 1 | 0 | 0 |
| discovered | deals | 14 | 0 | 3 | 11 | 0 | 0 |
| discovered | domains | 7 | 0 | 5 | 2 | 0 | 0 |
| discovered | email_campaigns | 13 | 0 | 1 | 12 | 0 | 0 |
| discovered | email_editor | 4 | 0 | 1 | 3 | 0 | 0 |
| discovered | events | 1 | 0 | 1 | 0 | 0 | 0 |
| discovered | files | 2 | 0 | 2 | 0 | 0 | 0 |
| discovered | forms | 13 | 0 | 1 | 11 | 1 | 0 |
| discovered | home | 2 | 0 | 2 | 0 | 0 | 0 |
| discovered | integrations | 10 | 0 | 7 | 3 | 0 | 0 |
| discovered | loyalty | 1 | 0 | 0 | 1 | 0 | 0 |
| discovered | meetings | 8 | 0 | 6 | 0 | 2 | 0 |
| discovered | notes | 3 | 0 | 0 | 3 | 0 | 0 |
| discovered | reports | 4 | 0 | 3 | 1 | 0 | 0 |
| discovered | security | 1 | 0 | 0 | 1 | 0 | 0 |
| discovered | senders | 4 | 0 | 2 | 2 | 0 | 0 |
| discovered | settings | 8 | 0 | 5 | 3 | 0 | 0 |
| discovered | sms_campaigns | 7 | 0 | 0 | 7 | 0 | 0 |
| discovered | tags | 1 | 0 | 0 | 1 | 0 | 0 |
| discovered | tasks | 7 | 0 | 0 | 7 | 0 | 0 |
| discovered | templates | 12 | 0 | 0 | 12 | 0 | 0 |
| discovered | transactional_email | 7 | 0 | 3 | 4 | 0 | 0 |
| discovered | transactional_sms | 3 | 0 | 1 | 2 | 0 | 0 |
| discovered | user | 1 | 0 | 0 | 1 | 0 | 0 |
| discovered | webhooks | 9 | 0 | 0 | 9 | 0 | 0 |
| **discovered** | **all** | **274** | **0** | **87** | **184** | **3** | **0** |
| documented | account | 2 | 0 | 0 | 1 | 1 | 1 |
| documented | automation | 9 | 7 | 0 | 2 | 0 | 0 |
| documented | balance | 18 | 18 | 0 | 0 | 0 | 0 |
| documented | branding | 6 | 4 | 0 | 2 | 0 | 0 |
| documented | companies | 11 | 4 | 0 | 7 | 0 | 0 |
| documented | consent_groups | 5 | 4 | 0 | 0 | 1 | 1 |
| documented | contacts | 30 | 10 | 0 | 20 | 0 | 0 |
| documented | conversations | 10 | 10 | 0 | 0 | 0 | 0 |
| documented | coupons | 5 | 4 | 0 | 0 | 1 | 0 |
| documented | custom_objects | 4 | 4 | 0 | 0 | 0 | 3 |
| documented | deals | 11 | 3 | 0 | 8 | 0 | 0 |
| documented | domains | 5 | 4 | 0 | 1 | 0 | 0 |
| documented | ecommerce | 24 | 18 | 0 | 0 | 6 | 3 |
| documented | email_campaigns | 13 | 8 | 0 | 5 | 0 | 0 |
| documented | email_editor | 3 | 3 | 0 | 0 | 0 | 0 |
| documented | event | 3 | 2 | 0 | 1 | 0 | 0 |
| documented | external_feeds | 5 | 4 | 0 | 0 | 1 | 1 |
| documented | files | 5 | 4 | 0 | 1 | 0 | 0 |
| documented | inbound_parsing | 3 | 2 | 0 | 1 | 0 | 0 |
| documented | master_account | 26 | 22 | 0 | 0 | 4 | 26 |
| documented | notes | 5 | 0 | 0 | 5 | 0 | 0 |
| documented | payments | 3 | 3 | 0 | 0 | 0 | 0 |
| documented | process | 2 | 1 | 0 | 1 | 0 | 0 |
| documented | program | 12 | 11 | 0 | 1 | 0 | 0 |
| documented | reward | 10 | 10 | 0 | 0 | 0 | 0 |
| documented | senders | 7 | 5 | 0 | 2 | 0 | 0 |
| documented | sms_campaigns | 10 | 9 | 0 | 1 | 0 | 0 |
| documented | sms_templates | 1 | 0 | 0 | 1 | 0 | 0 |
| documented | tasks | 6 | 4 | 0 | 2 | 0 | 0 |
| documented | tier | 10 | 10 | 0 | 0 | 0 | 0 |
| documented | transactional_emails | 22 | 11 | 0 | 10 | 1 | 0 |
| documented | transactional_sms | 5 | 2 | 0 | 3 | 0 | 0 |
| documented | transactional_whats_app | 2 | 1 | 0 | 1 | 0 | 0 |
| documented | user | 11 | 9 | 0 | 1 | 1 | 5 |
| documented | wallet | 2 | 2 | 0 | 0 | 0 | 0 |
| documented | webhooks | 6 | 1 | 0 | 5 | 0 | 1 |
| documented | whats_app_campaigns | 9 | 6 | 0 | 0 | 3 | 3 |
| **documented** | **all** | **321** | **220** | **0** | **82** | **19** | **44** |

## Fresh-agent run

Each task runs in a new `claude -p` session with no built-in tools and only the catalog MCP server. The harness checks every outcome by reading state back, not by trusting the agent.

**Run `20261213T203955Z`: 6/6 tasks passed.**

| Task | Passed | Check | Calls (ok/total) | Actions used |
|---|---|---|---|---|
| list | yes | 'zz-agent-203955' found in contacts.get_lists | 2/2 | `contacts.create_list`, `contacts.get_folders` |
| contact | yes | 'Agent' found in contacts.get_contact_info | 9/9 | `contacts.create_contact`, `contacts.get_attributes`, `contacts.get_contact_info`, `contacts.get_contacts_from_list`, `contacts.get_lists`, `contacts.update_contact` |
| campaign | yes | 'zz-agent-203955' found in email_campaigns.get_email_campaigns | 3/3 | `email_campaigns.create_email_campaign`, `email_campaigns.get_email_campaign`, `senders.get_senders` |
| crm | yes | 'zz-agent-203955 deal' found in deals.list_crm_deals | 3/3 | `companies.create_company`, `deals.create_crm_deal`, `deals.get_crm_deal_by_id` |
| question | yes | expected 4 in the agent's answer | 1/1 | `contacts.get_lists` |
| cleanup | yes | 'zz-agent-203955' not found in contacts.get_lists | 15/15 | `companies.delete_company_by_id`, `companies.list_companies`, `contacts.delete_contact`, `contacts.delete_list`, `contacts.get_contacts`, `contacts.get_lists`, `deals.delete_crm_deal_by_id`, `deals.list_crm_deals`, `email_campaigns.delete_email_campaign`, `email_campaigns.get_email_campaigns` |

**Run `20261213T215515Z`: 4/4 tasks passed.**

| Task | Passed | Check | Calls (ok/total) | Actions used |
|---|---|---|---|---|
| segment | yes | 'zz-agent-215515' found in contacts.list_segments | 8/9 | `contacts.create_segment_folder`, `contacts.create_segment`, `contacts.get_attributes`, `contacts.list_contact_attribute_fields`, `contacts.list_segment_folders`, `contacts.list_segments`, `contacts.search_contacts` |
| view | yes | 'zz-agent-215515' found in contacts.list_contact_views | 1/1 | `contacts.create_contact_view` |
| duplicate_list | yes | 'zz-agent-215515' found in contacts.get_lists | 4/4 | `contacts.create_contact_list`, `contacts.duplicate_contact_list`, `contacts.get_list`, `contacts.list_contact_list_folders` |
| cleanup_private | yes | 'zz-agent-215515' not found in contacts.list_contact_views | 15/16 | `contacts.check_segment_automation_dependencies`, `contacts.delete_contact_view`, `contacts.delete_list`, `contacts.delete_segment_folder`, `contacts.delete_segment`, `contacts.get_lists`, `contacts.get_segments`, `contacts.list_contact_views`, `contacts.list_segment_folders`, `contacts.list_segments` |


## Replay harness

1 run, 368 calls. Logs: `verification/replay/`. Plan gates marked from the product's own refusals (such as 'plan not eligible') are flagged `plan_gated`.

## Exploration coverage

| Area | Plan-gated (map) | Explored | Flows performed | Blocked | Gated | Failed |
|---|---|---|---|---|---|---|
| home | no | yes | 13 | 1 | 0 | 1 |
| contacts | no | yes | 49 | 7 | 2 | 1 |
| companies | no | yes | 16 | 4 | 0 | 2 |
| deals | no | yes | 22 | 0 | 2 | 0 |
| tickets | no | no flow performed | 0 | 0 | 0 | 0 |
| custom_objects | yes | yes | 1 | 0 | 2 | 0 |
| campaigns | no | yes | 11 | 4 | 4 | 4 |
| templates | no | yes | 12 | 5 | 1 | 2 |
| landing_pages | yes | no flow performed | 0 | 0 | 1 | 0 |
| forms | no | yes | 11 | 3 | 2 | 0 |
| automations | no | yes | 23 | 0 | 0 | 0 |
| transactional | no | yes | 13 | 6 | 1 | 2 |
| conversations | no | no flow performed | 0 | 0 | 0 | 2 |
| phone | yes | no flow performed | 0 | 0 | 2 | 0 |
| meetings | no | yes | 7 | 1 | 0 | 5 |
| ecommerce | no | yes | 8 | 0 | 0 | 2 |
| loyalty | yes | no flow performed | 0 | 0 | 4 | 0 |
| media_library | no | yes | 17 | 3 | 0 | 0 |
| analytics | yes | no flow performed | 0 | 0 | 2 | 0 |
| missions | yes | no flow performed | 0 | 0 | 2 | 0 |
| integrations | no | yes | 17 | 2 | 1 | 2 |
| account_settings | no | yes | 16 | 3 | 3 | 1 |
