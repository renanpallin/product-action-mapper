# brevo action catalog

Generated from `catalog.json`. Agents should use the MCP server or `catalog.json`.

- Documented (public API, API key): **321** actions
- Discovered (web app, session): **274** actions

## Discovered

### account

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `account.get_compliance_validation_status` | View account compliance validation status | `GET onboarding-backend-api.brevo.com/compliance/validation-info` | replayed_ok |  |
| `account.get_profile_information` | View account profile information | `GET onboarding-backend-api.brevo.com/profile/information` | replayed_ok |  |
| `account.search_user_activity_logs` | Search user activity logs | `POST user-activity.brevo.com/api/logs` | observed | destructive |
| `account.update_profile` | Update my profile | `POST onboarding-backend-api.brevo.com/profile/update` | observed |  |

### assistant

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `assistant.ask_ai_assistant` | Ask the AI assistant a question | `POST agent-insight.brevo.com/api/agent/chat` | observed |  |

### automation

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `automation.activate_automation` | Activate or resume automation | `PUT workflow-apis.brevo.com/v1/workflow/{{workflowId}}/status` | observed | destructive |
| `automation.add_delay_step` | Add delay step to automation | `POST workflow-apis.brevo.com/v1/workflow/{{workflowId}}/step` | observed |  |
| `automation.add_update_contact_attribute_step` | Add 'update contact attribute' step to automation | `POST workflow-apis.brevo.com/v1/workflow/{{workflowId}}/step` | observed |  |
| `automation.check_automation_activation_readiness` | Check if automation can be activated | `GET workflow-apis.brevo.com/v1/workflow/{{workflowId}}/activatestatus` | observed |  |
| `automation.configure_delay_step` | Configure automation delay step | `PUT workflow-apis.brevo.com/v1/workflow/{{workflowId}}/step` | observed |  |
| `automation.configure_update_contact_attribute_step` | Configure automation 'update contact attribute' step | `PUT workflow-apis.brevo.com/v1/workflow/{{workflowId}}/step` | observed |  |
| `automation.create_blank_workflow` | Create an automation from scratch | `POST workflow-apis.brevo.com/v1/workflow/createcustom` | observed |  |
| `automation.deactivate_automation` | Deactivate automation | `PUT workflow-apis.brevo.com/v1/workflow/{{workflowId}}/status` | observed | destructive |
| `automation.duplicate_workflow` | Duplicate an automation | `POST workflow-apis.brevo.com/v1/workflow/cloneScenario` | observed |  |
| `automation.edit_automation_description` | Edit automation description | `PUT workflow-apis.brevo.com/v1/workflow/{{workflowId}}/metadata` | observed |  |
| `automation.get_active_contacts_log` | View contacts currently in automations | `GET workflow-apis.brevo.com/v1/log/activecontacts` | observed |  |
| `automation.get_automation_details` | Get automation details | `GET workflow-apis.brevo.com/v1/workflow/{{workflowId}}/description` | observed |  |
| `automation.get_automation_step_stats` | Get automation step statistics | `GET workflow-apis.brevo.com/v1/workflow/{{workflowId}}/steps-stats` | observed |  |
| `automation.get_processing_status` | View automation processing status | `GET automation-engine-http-public.brevo.com/processing-details` | replayed_ok |  |
| `automation.get_workflow_channel_performance` | Get automation report by channel | `GET workflow-apis.brevo.com/v1/reporting/channel-performance` | observed |  |
| `automation.list_automation_messages` | List automation messages | `POST workflow-apis.brevo.com/v1/workflow/listing/messages` | observed |  |
| `automation.list_automation_workflows` | List automation workflows | `GET workflow-apis.brevo.com/v1/workflow/listing` | replayed_ok |  |
| `automation.list_condition_events` | List events available to automations | `GET workflow-apis.brevo.com/v1/events/unified` | replayed_ok |  |
| `automation.list_workflow_steps` | List the steps of an automation | `GET workflow-apis.brevo.com/v1/workflow/getAllSteps` | observed |  |
| `automation.pause_automation` | Pause automation | `PUT workflow-apis.brevo.com/v1/workflow/{{workflowId}}/status` | observed |  |
| `automation.rename_automation` | Rename automation | `PUT workflow-apis.brevo.com/v1/workflow/{{workflowId}}/metadata` | observed |  |
| `automation.search_automation_logs` | Search automation logs | `POST automation.brevo.com/default/getEventData` | observed |  |
| `automation.set_manual_entry_trigger` | Set manual entry trigger | `POST workflow-apis.brevo.com/v1/workflow/{{workflowId}}/trigger` | observed |  |
| `automation.update_workflow_entry_settings` | Update automation entry and exit settings | `POST workflow-apis.brevo.com/v1/workflow/audience-management` | observed |  |

### billing

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `billing.compare_plan_prices` | Compare plan prices for a billing term | `GET pricing-backend.brevo.com/public/pricing/api/user-plans` | observed |  |
| `billing.get_current_subscription` | View current subscription plan | `GET pricing-backend.brevo.com/public/pricing/api/package` | replayed_ok |  |
| `billing.list_available_plans` | List available subscription plans | `GET pricing-backend.brevo.com/public/pricing/api/plans` | observed |  |

### companies

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `companies.add_company` | Create company | `POST crm-backend-api.brevo.com/crm/backend/company` | replayed_ok |  |
| `companies.confirm_company_import` | Confirm company import | `PATCH crm-import-export-backend-api.brevo.com/crm/import-export/api/import-confirm` | observed |  |
| `companies.create_company_attribute` | Create custom company attribute | `POST crm-backend-api.brevo.com/crm/backend/attribute` | replayed_ok |  |
| `companies.delete_company` | Delete company | `DELETE crm-backend-api.brevo.com/crm/backend/company/{{companyId}}` | replayed_ok | destructive |
| `companies.delete_company_attribute` | Delete custom company attribute | `DELETE crm-backend-api.brevo.com/crm/backend/attribute/{{attributeId}}` | replayed_ok | destructive |
| `companies.edit_company_attributes` | Edit company details | `PATCH crm-backend-api.brevo.com/crm/backend/company/{{companyId}}` | replayed_ok |  |
| `companies.export_companies` | Export companies | `POST crm-import-export-backend-api.brevo.com/crm/import-export/api/export` | observed |  |
| `companies.get_company_details` | Open company details | `GET crm-backend-api.brevo.com/crm/backend/company/{{companyId}}` | replayed_ok |  |
| `companies.get_company_timeline` | View company activity timeline | `GET crm-backend-api.brevo.com/crm/backend/companies/timeline` | replayed_ok |  |
| `companies.get_company_with_associations` | Get company details | `GET unified-objects.brevo.com/app/objects/company/ext_id/{{companyId}}` | replayed_ok |  |
| `companies.link_contacts_to_company` | Link contacts to company | `PATCH crm-backend-api.brevo.com/crm/backend/company/{{companyId}}` | replayed_ok |  |
| `companies.list_companies_for_contact` | List companies | `GET crm-backend-api.brevo.com/crm/backend/companies` | replayed_ok |  |
| `companies.list_company_contacts` | List contacts linked to a company | `GET crm-backend-api.brevo.com/crm/backend/company/{{companyId}}/contacts` | replayed_ok |  |
| `companies.list_company_import_fields` | List company fields for import | `GET crm-import-export-backend-api.brevo.com/crm/import-export/api/attributes/type/companies` | replayed_ok |  |
| `companies.rename_company_attribute` | Edit custom company attribute | `PATCH crm-backend-api.brevo.com/crm/backend/attribute/{{attributeId}}` | replayed_ok |  |
| `companies.search_companies` | Search companies by name or domain | `GET crm-backend-api.brevo.com/crm/backend/attribute/companies` | replayed_ok |  |
| `companies.upload_company_import_file` | Upload company import file | `POST crm-import-export-backend-api.brevo.com/crm/import-export/api/upload` | observed |  |

### contacts

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `contacts.add_contact` | Create contact | `POST contacts-api.brevo.com/contact/backend/contacts/add-contact` | replayed_ok |  |
| `contacts.add_contacts_to_lists` | Add contacts to lists | `POST contacts-api.brevo.com/contact/backend/actions/list` | replayed_ok |  |
| `contacts.assign_contacts_to_owner` | Assign contacts to owner | `POST contacts-api.brevo.com/contact/backend/actions` | replayed_ok |  |
| `contacts.blocklist_contacts` | Blocklist contacts | `POST contacts-api.brevo.com/contact/backend/actions` | replayed_ok |  |
| `contacts.bulk_edit_contact_attribute` | Bulk edit contact attribute | `POST contacts-api.brevo.com/contact/backend/actions` | replayed_ok |  |
| `contacts.check_list_automation_dependencies` | Check automations using a contact list | `GET automation-engine-http-public.brevo.com/dependency/check/list` | replayed_ok |  |
| `contacts.check_list_folder_automation_dependencies` | Check automations using a list folder | `GET automation-engine-http-public.brevo.com/dependency/check/list-folder` | replayed_ok |  |
| `contacts.check_segment_automation_dependencies` | Check automations using a segment | `GET automation-engine-http-public.brevo.com/dependency/check/segment` | replayed_ok |  |
| `contacts.create_contact_attribute` | Create contact attribute | `POST contacts-api-v2.brevo.com/app/objects/contact/attributes` | replayed_ok |  |
| `contacts.create_contact_list` | Create contact list | `POST contacts-api-v2.brevo.com/lists/create` | replayed_ok |  |
| `contacts.create_contact_view` | Save contact view | `POST views-manager-service.brevo.com/view` | replayed_ok |  |
| `contacts.create_list_folder` | Create list folder | `POST contacts-api-v2.brevo.com/lists/create` | replayed_ok |  |
| `contacts.create_segment` | Save contact filter as segment | `POST segments-api.brevo.com/segment` | replayed_ok |  |
| `contacts.create_segment_folder` | Create segment folder | `POST segments-api.brevo.com/segment/folder` | replayed_ok |  |
| `contacts.delete_attribute_group` | Delete contact attribute group | `DELETE crm-backend-api.brevo.com/crm/backend/settings/attribute-group-view/{{groupId}}` | replayed_ok | destructive |
| `contacts.delete_contact_attribute` | Delete contact attribute | `DELETE contacts-api-v2.brevo.com/app/objects/contact/attributes/{{attributeId}}` | replayed_ok | destructive |
| `contacts.delete_contact_list` | Delete contact list | `DELETE contacts-api-v2.brevo.com/lists/{{listId}}` | replayed_ok | destructive |
| `contacts.delete_contact_view` | Delete contact view | `DELETE views-manager-service.brevo.com/view/{{viewId}}` | replayed_ok | destructive |
| `contacts.delete_list_folder` | Delete list folder | `DELETE contacts-api-v2.brevo.com/lists/folder/{{folderId}}` | replayed_ok | destructive |
| `contacts.delete_segment` | Delete segment | `DELETE segments-api.brevo.com/segment/{{segmentId}}` | replayed_ok | destructive |
| `contacts.delete_segment_folder` | Delete segment folder | `DELETE segments-api.brevo.com/segment/folder/{{folderId}}` | replayed_ok | destructive |
| `contacts.duplicate_contact_list` | Duplicate contact list | `POST contacts-api-v2.brevo.com/lists/duplicate` | replayed_ok |  |
| `contacts.duplicate_segment` | Duplicate segment | `POST segments-api.brevo.com/segment/duplicate/{{segmentId}}` | replayed_ok |  |
| `contacts.export_selected_contacts` | Export selected contacts | `POST contacts-api.brevo.com/contact/backend/actions/export` | observed | destructive |
| `contacts.get_contact_activity` | Get contact activity timeline | `GET contacts-api.brevo.com/contact/backend/contacts/activities` | replayed_ok |  |
| `contacts.get_contact_attribute_layout` | Get contact attribute display settings | `GET contacts-api.brevo.com/contact/backend/settings/crm-account` | replayed_ok |  |
| `contacts.get_contact_object_schema` | Get contact object settings | `GET unified-objects.brevo.com/app/objects/contact/schema` | replayed_ok |  |
| `contacts.get_contact_profile_summary` | View contact profile summary | `GET contacts-api.brevo.com/contact/backend/contacts/{{contactId}}/header` | replayed_ok |  |
| `contacts.get_export_settings` | Get contact export settings | `GET contacts-api-v2.brevo.com/export/preferences` | observed |  |
| `contacts.get_list_details` | View contact list details | `POST my.brevo.com/list/listdetails` | observed |  |
| `contacts.get_segment_counts` | Get refreshed segment counts | `POST segments-api.brevo.com/segment/contact/get-refreshed-count` | replayed_ok |  |
| `contacts.list_consent_groups` | List consent groups | `GET contact-service-api.brevo.com/v1/consent-groups` | replayed_ok |  |
| `contacts.list_contact_attribute_fields` | List contact attribute fields | `GET contacts-api.brevo.com/contact/backend/settings/get-attributes` | replayed_ok |  |
| `contacts.list_contact_attributes` | List contact attributes | `GET contacts-api-v2.brevo.com/v3/app/objects/contact/attributes` | replayed_ok |  |
| `contacts.list_contact_list_folders` | List contact list folders | `GET contacts-api-v2.brevo.com/lists/get-folders` | replayed_ok |  |
| `contacts.list_contact_owners` | List contact owners | `GET segments-api.brevo.com/segment/all-contact-owners` | replayed_ok |  |
| `contacts.list_contact_views` | List saved contact views | `GET views-manager-service.brevo.com/view/listing` | replayed_ok |  |
| `contacts.list_contact_visited_webpages` | List contact visited web pages | `GET contacts-api.brevo.com/contact/backend/contacts/{{contactId}}/visited-webpages` | replayed_ok |  |
| `contacts.list_lists_by_folder` | List contact lists grouped by folder | `GET contacts-api.brevo.com/contact/backend/settings/lists` | replayed_ok |  |
| `contacts.list_segment_folders` | List segment folders | `GET segments-api.brevo.com/segment/folder/listing` | replayed_ok |  |
| `contacts.list_segments` | List segments | `GET segments-api.brevo.com/segment/listing` | replayed_ok |  |
| `contacts.map_import_columns` | Confirm import column positions | `POST contacts-api-v2.brevo.com/import/{{importId}}` | observed |  |
| `contacts.move_contact_list_to_folder` | Move contact list to another folder | `PUT contacts-api-v2.brevo.com/lists/update` | replayed_ok |  |
| `contacts.move_segment_to_folder` | Move segment to folder | `PUT segments-api.brevo.com/segment/{{segmentId}}` | replayed_ok |  |
| `contacts.preview_contacts` | Preview contacts by id | `GET crm-backend-api.brevo.com/crm/backend/contacts/preview` | replayed_ok |  |
| `contacts.recalculate_list_counts` | Recalculate contact counts | `POST contacts-api-v2.brevo.com/lists/list-count-sync` | replayed_ok |  |
| `contacts.refresh_segment_count` | Refresh segment contact count | `POST segments-api.brevo.com/segment/contact/count-refresh` | replayed_ok |  |
| `contacts.rename_contact_list` | Rename contact list | `PUT contacts-api-v2.brevo.com/lists/update` | replayed_ok |  |
| `contacts.rename_contact_view` | Rename contact view | `PATCH views-manager-service.brevo.com/view/{{viewId}}` | replayed_ok |  |
| `contacts.rename_list_folder` | Rename list folder | `PUT contacts-api-v2.brevo.com/lists/folder-update` | replayed_ok |  |
| `contacts.rename_segment` | Rename segment | `PUT segments-api.brevo.com/segment/{{segmentId}}` | replayed_ok |  |
| `contacts.rename_segment_folder` | Rename segment folder | `PUT segments-api.brevo.com/segment/folder/{{folderId}}` | replayed_ok |  |
| `contacts.save_export_settings` | Save contact export settings | `PUT contacts-api-v2.brevo.com/export/preferences` | observed | destructive |
| `contacts.search_contact_lists` | Search contact lists | `GET contacts-api-v2.brevo.com/lists/get-lists` | replayed_ok |  |
| `contacts.search_contacts` | Search and filter contacts | `POST segments-api.brevo.com/segment/query` | replayed_ok |  |
| `contacts.set_location_detection` | Turn last detected location on or off | `PUT segments-api.brevo.com/segment/geo-location-sync` | observed |  |
| `contacts.suggest_import_mapping` | Suggest import column mapping | `POST contacts-api-v2.brevo.com/import/suggest-mapping` | observed |  |
| `contacts.update_attribute_group` | Update contact attribute group | `PATCH crm-backend-api.brevo.com/crm/backend/object-config/attribute-group-view/{{groupId}}` | replayed_ok |  |
| `contacts.update_contact_details` | Edit contact details | `PATCH contacts-api.brevo.com/contact/backend/contacts/update` | replayed_ok |  |
| `contacts.update_contact_email_subscription` | Update contact email subscription | `PATCH contacts-api.brevo.com/contact/backend/contacts/update` | replayed_ok |  |
| `contacts.update_contact_list_membership` | Update contact list membership | `PATCH contacts-api.brevo.com/contact/backend/contacts/update` | replayed_ok |  |
| `contacts.update_contact_view` | Update saved contact view | `PATCH views-manager-service.brevo.com/view/{{viewId}}` | replayed_ok |  |
| `contacts.update_list_settings` | Save contact list settings | `POST my.brevo.com/lists/processrequest` | observed |  |
| `contacts.update_segment_conditions` | Edit segment conditions | `PUT segments-api.brevo.com/segment/{{segmentId}}` | replayed_ok |  |
| `contacts.upload_import_data` | Upload pasted contacts for import | `POST contacts-api-v2.brevo.com/import/{{importId}}` | observed |  |

### content

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `content.create_media_folder` | Create a media folder | `POST content-library-api.brevo.com/content-library-v2/folder` | replayed_ok |  |
| `content.delete_media_item` | Delete a media file or folder | `DELETE content-library-api.brevo.com/content-library-v2/files/{{fileId}}` | replayed_ok | destructive |
| `content.edit_image_with_ai` | Refine an image with AI | `POST content-library-api.brevo.com/content-library-v2/ai/edit-image` | observed |  |
| `content.generate_image_with_ai` | Generate an image with AI | `POST content-library-api.brevo.com/content-library-v2/ai/generate-image` | observed |  |
| `content.import_media_from_url` | Import an image from a URL | `POST content-library-api.brevo.com/content-library-v2/files` | replayed_ok |  |
| `content.list_library_files` | Browse content library files | `GET content-library-api.brevo.com/content-library-v2/files` | replayed_ok |  |
| `content.move_media_file_to_folder` | Move a media file to a folder | `POST content-library-api.brevo.com/content-library-v2/files/rename` | replayed_ok |  |
| `content.rename_media_file` | Rename a media file | `POST content-library-api.brevo.com/content-library-v2/files/rename` | replayed_ok |  |
| `content.rename_media_folder` | Rename a media folder | `POST content-library-api.brevo.com/content-library-v2/folder/rename` | replayed_ok |  |
| `content.upload_media_file` | Upload an image to the media library | `POST content-library-api.brevo.com/content-library-v2/files` | observed |  |

### crm

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `crm.complete_crm_onboarding` | Complete CRM onboarding | `PATCH crm-backend-api.brevo.com/crm/backend/organizations/current/complete/onboarding-done` | observed |  |
| `crm.create_attribute_group` | Create attribute group | `POST crm-backend-api.brevo.com/crm/backend/object-config/{{objectconfigId}}` | replayed_ok |  |
| `crm.list_account_users` | List account users | `GET crm-backend-api.brevo.com/crm/backend/accounts` | replayed_ok |  |
| `crm.list_attribute_groups` | List attribute groups | `GET crm-backend-api.brevo.com/crm/backend/object-config/{{objectconfigId}}` | replayed_ok |  |
| `crm.list_crm_attributes` | List CRM attributes | `GET crm-backend-api.brevo.com/crm/backend/attributes` | replayed_ok |  |
| `crm.list_import_export_processes` | Get CRM import/export status | `GET crm-import-export-backend-api.brevo.com/crm/import-export/api/processes-info/{{processesinfoId}}` | observed |  |
| `crm.set_deal_currency` | Set CRM currency | `PATCH crm-backend-api.brevo.com/crm/backend/update-currency` | observed |  |

### custom_objects

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `custom_objects.list_object_types` | List object types | `GET unified-objects.brevo.com/app/objects/schema` | replayed_ok |  |

### deals

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `deals.configure_deal_card_fields` | Configure deal card fields | `PATCH crm-backend-api.brevo.com/crm/backend/crm-config/deal-card-view` | observed |  |
| `deals.create_deal` | Create deal | `POST crm-backend-api.brevo.com/crm/backend/deals` | replayed_ok |  |
| `deals.delete_deals` | Delete deals | `PATCH crm-backend-api.brevo.com/crm/backend/deals-bulk/delete` | replayed_ok | destructive |
| `deals.export_deals` | Export deals | `POST crm-import-export-backend-api.brevo.com/crm/import-export/api/export` | observed |  |
| `deals.get_deal_timeline` | Get deal activity timeline | `GET crm-backend-api.brevo.com/crm/backend/deals/timeline` | replayed_ok |  |
| `deals.list_company_deals` | List deals linked to a company | `GET crm-backend-api.brevo.com/crm/backend/deals/` | replayed_ok |  |
| `deals.list_deal_attributes` | List deal attributes | `GET crm-backend-api.brevo.com/crm/backend/attributes/deals` | replayed_ok |  |
| `deals.list_deals_for_contact` | List deals linked to a contact | `GET crm-backend-api.brevo.com/crm/backend/deals` | replayed_ok |  |
| `deals.list_pipeline_deals` | List deals in a pipeline | `GET crm-backend-api.brevo.com/crm/backend/deals/` | replayed_ok |  |
| `deals.list_pipeline_templates` | List deal pipeline templates | `GET crm-backend-api.brevo.com/crm/backend/pipeline/pipeline-template` | replayed_ok |  |
| `deals.list_pipelines` | List deal pipelines | `GET crm-backend-api.brevo.com/crm/backend/pipeline/details` | replayed_ok |  |
| `deals.move_deal_to_stage` | Move deal to another stage | `PATCH crm-backend-api.brevo.com/crm/backend/deals-bulk/update-stage` | replayed_ok |  |
| `deals.update_deal_attributes` | Edit deal details | `PATCH crm-backend-api.brevo.com/crm/backend/deals/{{dealId}}` | replayed_ok |  |
| `deals.update_pipeline` | Edit sales pipeline | `PATCH crm-backend-api.brevo.com/crm/backend/pipeline/{{pipelineId}}` | observed |  |

### domains

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `domains.add_sending_domain` | Add a sending domain | `POST sdm-backend.brevo.com/api/domain/add` | observed |  |
| `domains.check_domain_authentication` | Check domain DNS records | `GET sdm-backend.brevo.com/api/domain/{{domainId}}/validate-record/all` | observed |  |
| `domains.delete_sending_domain` | Delete a sending domain | `DELETE sdm-backend.brevo.com/api/domain/{{domainId}}` | observed | destructive |
| `domains.get_dns_provider_instructions` | Get DNS setup instructions for a provider | `GET sdm-backend.brevo.com/api/domain/get-dns-config/{{provider}}` | observed |  |
| `domains.get_domain_dns_records` | Get DNS records for a domain | `GET sdm-backend.brevo.com/api/domain/config/{{domainName}}` | observed |  |
| `domains.list_sender_domains` | List sender domains | `GET ip-management-api.brevo.com/api/domain/list` | replayed_ok |  |
| `domains.search_sending_domains` | Search sending domains | `GET sdm-backend.brevo.com/api/domain/list` | replayed_ok |  |

### email_campaigns

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `email_campaigns.count_campaign_recipients` | Count campaign recipients | `POST email-campaigns-backend.brevo.com/email-campaign/api/{{campaignId}}/recipient-count` | replayed_ok |  |
| `email_campaigns.create_email_campaign_draft` | Create email campaign | `POST email-campaigns-backend.brevo.com/email-campaign/api/regular/setup` | replayed_ok |  |
| `email_campaigns.delete_email_campaigns` | Delete email campaigns | `DELETE email-campaigns-backend.brevo.com/email-campaign/api/campaigns` | replayed_ok | destructive |
| `email_campaigns.duplicate_email_campaign` | Duplicate email campaign | `PUT email-campaigns-backend.brevo.com/email-campaign/api/{{campaignId}}/duplicate` | replayed_ok | destructive |
| `email_campaigns.generate_campaign_with_ai` | Generate email campaign with AI | `POST editor-api.brevo.com/editor-api/ai/{{aiId}}/chat` | observed |  |
| `email_campaigns.get_campaign_share_link` | Get campaign share link | `GET email-campaigns-backend.brevo.com/email-campaign/api/generate-share-link/{{campaignId}}` | replayed_ok |  |
| `email_campaigns.get_email_campaign_setup` | Get email campaign setup | `GET email-campaigns-backend.brevo.com/email-campaign/api/campaign/{{campaignId}}` | replayed_ok |  |
| `email_campaigns.list_ai_campaign_sessions` | List AI campaign conversations | `GET editor-api.brevo.com/editor-api/ai/{{aiId}}/sessions` | replayed_ok |  |
| `email_campaigns.list_email_campaigns` | List email campaigns | `GET email-campaigns-backend.brevo.com/email-campaign/api/campaigns` | replayed_ok |  |
| `email_campaigns.list_recipient_lists` | List contact lists for campaign recipients | `GET marketing-campaign-api.brevo.com/marketing-campaign/api/lists/details` | replayed_ok |  |
| `email_campaigns.list_recipient_segments` | List segments for campaign recipients | `GET marketing-campaign-api.brevo.com/marketing-campaign/api/advance_segments` | replayed_ok |  |
| `email_campaigns.set_campaign_subject` | Set email campaign subject | `POST email-campaigns-backend.brevo.com/email-campaign/api/{{campaignId}}/save-subject` | replayed_ok |  |
| `email_campaigns.validate_campaign_content` | Validate email campaign content | `GET marketing-campaign-api.brevo.com/marketing-campaign/api/campaign/{{campaignId}}/validate-content` | replayed_ok |  |

### email_editor

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `email_editor.get_email_design` | Open email design | `GET editor-api.brevo.com/editor-api/newsletters/{{newsletterId}}` | replayed_ok |  |
| `email_editor.preview_email` | Preview email | `POST editor-api.brevo.com/editor-api/newsletters/{{newsletterId}}/preview` | replayed_ok |  |
| `email_editor.save_email_design` | Save email design | `PUT editor-api.brevo.com/editor-api/newsletters/{{newsletterId}}` | replayed_ok |  |
| `email_editor.send_test_email` | Send test email | `POST editor-api.brevo.com/editor-api/newsletters/{{newsletterId}}/sendtest` | observed | destructive |

### events

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `events.list_custom_event_sources` | List custom event sources | `GET events-management-http.brevo.com/category/custom_events` | observed |  |

### files

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `files.delete_crm_attachment` | Delete attachment | `DELETE crm-backend-api.brevo.com/crm/backend/files/{{fileId}}` | observed | destructive |
| `files.upload_contact_file` | Upload file to contact | `POST crm-backend-api.brevo.com/crm/backend/files` | observed |  |

### forms

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `forms.create_signup_form` | Create sign-up form | `POST forms-api.brevo.com/forms-api/forms` | replayed_ok | destructive |
| `forms.create_unsubscribe_form` | Create unsubscribe form | `POST forms-api.brevo.com/forms-api/forms` | replayed_ok | destructive |
| `forms.delete_form` | Delete form | `DELETE forms-api.brevo.com/forms-api/forms/{{formId}}` | replayed_ok | destructive |
| `forms.duplicate_form` | Duplicate form | `POST forms-api.brevo.com/forms-api/forms/{{formId}}/duplicate` | observed |  |
| `forms.get_form_details` | Get form details | `GET forms-api.brevo.com/forms-api/forms/{{formId}}/data` | replayed_ok |  |
| `forms.list_form_contact_attributes` | List attributes available for form fields | `GET forms-api.brevo.com/forms-api/attributes` | replayed_ok |  |
| `forms.list_form_contact_lists` | List contact lists for form subscription | `GET forms-api.brevo.com/forms-api/contact-lists` | replayed_ok |  |
| `forms.list_form_email_templates` | List email templates for form confirmations | `GET forms-api.brevo.com/forms-api/email-templates` | replayed_ok |  |
| `forms.list_subscription_forms` | List subscription forms | `GET forms-api.brevo.com/forms-api/forms` | replayed_ok |  |
| `forms.rename_form` | Rename form | `POST forms-api.brevo.com/forms-api/setup/{{setupId}}` | replayed_ok |  |
| `forms.update_form_design` | Update form design | `PATCH forms-api.brevo.com/forms-api/forms/{{formId}}/design` | replayed_failed |  |
| `forms.update_form_messages` | Update form messages | `PATCH forms-api.brevo.com/forms-api/forms/{{formId}}/messages` | replayed_ok |  |
| `forms.update_form_settings` | Update form settings | `PATCH forms-api.brevo.com/forms-api/forms/{{formId}}/settings` | replayed_ok |  |

### home

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `home.add_home_widget` | Add widget to home page | `POST onboarding-backend-api.brevo.com/homepage/user/widget/manage` | observed |  |
| `home.remove_home_widget` | Remove widget from home page | `POST onboarding-backend-api.brevo.com/homepage/user/widget/manage` | observed |  |

### integrations

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `integrations.add_integration_instance` | Add integration | `POST integration-workflow-backend.brevo.com/user_workflow` | observed |  |
| `integrations.deactivate_integration_sync` | Turn off integration contact sync | `POST integration-workflow-backend.brevo.com/user_workflows/{{userworkflowId}}/deactivate` | observed |  |
| `integrations.get_app_details` | View app store app details | `GET app-store-backend.brevo.com/apps/{{appId}}` | observed |  |
| `integrations.get_installed_integration` | View installed integration sync details | `GET app-store-backend.brevo.com/apps/installed/{{installedId}}` | observed |  |
| `integrations.get_integration_instance` | Get integration details | `GET integration-workflow-backend.brevo.com/user_workflows/{{userworkflowId}}` | observed |  |
| `integrations.list_app_store_categories` | List app store categories and authors | `GET app-store-backend.brevo.com/categories` | replayed_ok |  |
| `integrations.list_installed_integrations` | List installed integrations | `GET app-store-backend.brevo.com/apps/installed` | replayed_ok |  |
| `integrations.rename_integration_instance` | Rename integration | `PUT integration-workflow-backend.brevo.com/user_workflows/{{userworkflowId}}` | observed |  |
| `integrations.search_app_store` | Browse app store integrations | `GET app-store-backend.brevo.com/apps` | replayed_ok |  |
| `integrations.uninstall_integration` | Remove an installed integration | `DELETE app-store-backend.brevo.com/apps/installed/{{installedId}}` | observed | destructive |

### loyalty

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `loyalty.list_loyalty_programs` | List loyalty programs | `GET loyalty-api.brevo.com/loyalty/programs` | replayed_ok |  |

### meetings

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `meetings.create_meeting_type` | Create meeting type | `POST meetings-api.brevo.com/users/length/replace/` | observed |  |
| `meetings.get_booking_settings` | View meetings booking page settings | `GET meetings-api.brevo.com/users/expert/` | replayed_failed |  |
| `meetings.get_default_availability` | Get default meeting availability | `GET meetings-api.brevo.com/availability/default_schedule/` | replayed_failed |  |
| `meetings.get_public_booking_page` | View public booking page | `GET meetings-api.brevo.com/public/booking-pages/` | observed |  |
| `meetings.list_meeting_types` | List meeting types | `GET meetings-api.brevo.com/public/users/lengths/` | observed |  |
| `meetings.save_onboarding_step` | Save Meetings onboarding step | `POST meetings-api.brevo.com/users/update-step-registration/` | observed |  |
| `meetings.set_default_availability` | Set default meeting availability | `PUT meetings-api.brevo.com/availability/default_schedule/` | observed | destructive |
| `meetings.update_meeting_type` | Edit meeting type | `PUT meetings-api.brevo.com/users/length/replace/` | observed |  |

### notes

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `notes.add_contact_note` | Add note to contact | `POST crm-backend-api.brevo.com/crm/backend/notes` | replayed_ok |  |
| `notes.delete_contact_note` | Delete contact note | `DELETE crm-backend-api.brevo.com/crm/backend/notes/{{noteId}}` | replayed_ok | destructive |
| `notes.edit_contact_note` | Edit or pin contact note | `PATCH crm-backend-api.brevo.com/crm/backend/notes/{{noteId}}` | replayed_ok |  |

### reports

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `reports.export_email_campaign_statistics_csv` | Export email campaign statistics (CSV) | `GET marketing-report-statistics.brevo.com/campaigns/email/csv` | observed |  |
| `reports.get_campaign_calendar` | Get campaign calendar | `GET marketing-report-statistics.brevo.com/campaigns/calendar` | observed |  |
| `reports.get_campaign_statistics` | Get campaign statistics | `GET marketing-report-statistics.brevo.com/campaigns/statistics` | observed |  |
| `reports.get_carbon_footprint` | Get email carbon footprint report | `GET marketing-common-api.brevo.com/reports/carbon-footprint` | replayed_ok |  |

### security

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `security.list_authorised_ips` | List authorised IP addresses | `GET ato-manager.brevo.com/ips/list` | replayed_ok |  |

### senders

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `senders.check_sender_validation` | Check sender validation status | `GET marketing-campaign-api.brevo.com/marketing-campaign/api/senders/{{senderId}}/{{senderEmail}}/validate` | observed |  |
| `senders.list_active_senders` | List active senders | `GET marketing-campaign-api.brevo.com/marketing-campaign/api/senders/active` | replayed_ok |  |
| `senders.list_senders` | List senders | `GET sdm-backend.brevo.com/api/sender/list` | replayed_ok |  |
| `senders.validate_new_sender` | Validate a new email sender | `POST sdm-backend.brevo.com/api/sender/validate` | observed | destructive |

### settings

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `settings.configure_ai_marketing_agent` | Turn the AI marketing agent on or off | `POST onboarding-backend-api.brevo.com/settings/ai/configure/agents` | observed |  |
| `settings.get_smtp_settings` | View SMTP keys and server settings | `GET account-management-backend.brevo.com/api/keys/smtp` | replayed_ok |  |
| `settings.get_utm_settings` | Get UTM tracking settings | `GET marketing-common-api.brevo.com/settings/utm-settings` | replayed_ok |  |
| `settings.list_api_keys` | List API keys | `GET account-management-backend.brevo.com/api/keys/api_v3` | replayed_ok |  |
| `settings.set_utm_tracking` | Turn UTM tracking on or off | `PATCH marketing-common-api.brevo.com/settings/utm-settings` | observed |  |
| `settings.update_account_language` | Change account language and timezone | `PUT account-app.brevo.com/account/api/settings/localization` | observed |  |
| `settings.update_date_time_format` | Update general date and time settings | `PUT account-management-backend.brevo.com/api/settings` | observed | destructive |
| `settings.update_utm_parameter` | Edit a UTM parameter | `POST marketing-common-api.brevo.com/settings/utm-settings` | observed |  |

### sms_campaigns

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `sms_campaigns.create_sms_campaign_draft` | Create SMS campaign draft | `POST unified-campaign-creation.brevo.com/marketing-sms/create` | replayed_ok |  |
| `sms_campaigns.delete_sms_campaigns` | Delete SMS campaigns | `DELETE unified-campaign-creation.brevo.com/sms-campaigns/api/campaigns` | replayed_ok | destructive |
| `sms_campaigns.edit_sms_message_content` | Edit SMS campaign message | `PATCH unified-campaign-creation.brevo.com/marketing-sms/update-campaign` | replayed_ok |  |
| `sms_campaigns.get_sms_campaign_draft` | Get SMS campaign details | `GET unified-campaign-creation.brevo.com/marketing-sms/get-campaign/{{campaignId}}` | replayed_ok |  |
| `sms_campaigns.list_sms_campaigns_page` | List SMS campaigns | `GET unified-campaign-creation.brevo.com/sms-campaigns/api/campaigns` | replayed_ok |  |
| `sms_campaigns.list_verified_sms_sender_ids` | List verified SMS sender IDs | `GET compliance-centre.brevo.com/sms/verified-sender-ids` | replayed_ok |  |
| `sms_campaigns.rename_sms_campaign` | Rename SMS campaign | `PATCH unified-campaign-creation.brevo.com/marketing-sms/update-campaign` | replayed_ok |  |

### tags

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `tags.list_campaign_tags` | List campaign tags | `GET tag-engine.brevo.com/v2/tags` | replayed_ok |  |

### tasks

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `tasks.create_task` | Create task | `POST crm-backend-api.brevo.com/crm/backend/tasks/` | replayed_ok |  |
| `tasks.delete_tasks` | Delete tasks | `DELETE crm-backend-api.brevo.com/crm/backend/tasks/bulk/delete` | replayed_ok | destructive |
| `tasks.edit_task` | Edit task | `PATCH crm-backend-api.brevo.com/crm/backend/tasks/{{taskId}}` | replayed_ok |  |
| `tasks.get_task` | Get task | `GET crm-backend-api.brevo.com/crm/backend/tasks/{{taskId}}` | replayed_ok |  |
| `tasks.list_task_types` | List CRM task types | `GET contacts-api.brevo.com/contact/backend/settings/task-types` | replayed_ok |  |
| `tasks.list_tasks` | List tasks | `GET crm-backend-api.brevo.com/crm/backend/tasks` | replayed_ok |  |
| `tasks.mark_task_done` | Mark task as done | `PATCH crm-backend-api.brevo.com/crm/backend/tasks/{{taskId}}` | replayed_ok |  |

### templates

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `templates.activate_email_templates` | Activate email templates | `PATCH email-campaigns-backend.brevo.com/email-template/api/templates` | replayed_ok |  |
| `templates.browse_template_gallery` | Browse ready-to-use template gallery | `GET editor-api.brevo.com/editor-api/gallery-templates` | replayed_ok |  |
| `templates.create_email_template_draft` | Create email template | `POST unified-templates.brevo.com/email/templates` | replayed_ok | destructive |
| `templates.deactivate_email_templates` | Deactivate email templates | `PATCH email-campaigns-backend.brevo.com/email-template/api/templates` | replayed_ok |  |
| `templates.delete_email_templates` | Delete email templates | `DELETE email-campaigns-backend.brevo.com/email-template/api/templates` | replayed_ok | destructive |
| `templates.duplicate_email_templates` | Duplicate email templates | `POST email-campaigns-backend.brevo.com/email-template/api/templates/duplicate` | replayed_ok |  |
| `templates.get_email_template_details` | Get email template details | `GET email-campaigns-backend.brevo.com/email-template/api/templates/{{templateId}}` | replayed_ok |  |
| `templates.get_gallery_template_design` | Get gallery template design | `GET editor-api.brevo.com/editor-api/templates/{{templateId}}` | replayed_ok |  |
| `templates.get_ready_template_html` | Get ready-to-use template HTML | `GET marketing-campaign-api.brevo.com/marketing-campaign/api/template/{{templateId}}/html` | replayed_ok |  |
| `templates.list_email_templates` | List email templates | `GET email-campaigns-backend.brevo.com/email-template/api/templates` | replayed_ok |  |
| `templates.list_layout_templates` | List layout templates | `GET editor-api.brevo.com/editor-api/layout-templates` | replayed_ok |  |
| `templates.update_email_template_settings` | Update email template | `PUT unified-templates.brevo.com/email/templates/{{templateId}}` | replayed_ok | destructive |

### transactional_email

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `transactional_email.block_domain` | Block a domain | `POST transactional-app-backend.brevo.com/api/email/blocked-domains` | observed |  |
| `transactional_email.get_realtime_activity` | Get real-time transactional email activity | `GET transactional-app-backend.brevo.com/api/email/realtime/activity` | replayed_ok |  |
| `transactional_email.get_smtp_credentials` | Get SMTP relay credentials | `GET transactional-app-backend.brevo.com/api/email/realtime/smtp/credentials` | replayed_ok |  |
| `transactional_email.list_blocked_domains` | List blocked domains | `GET transactional-app-backend.brevo.com/api/email/blocked-domains` | replayed_ok |  |
| `transactional_email.search_email_logs` | Search transactional email logs | `POST transactional-app-backend.brevo.com/api/email/logs` | replayed_ok |  |
| `transactional_email.set_tracking_anonymisation` | Change transactional email tracking anonymisation | `PUT transactional-app-backend.brevo.com/api/email/anonymisation` | observed |  |
| `transactional_email.unblock_domain` | Unblock a domain | `DELETE transactional-app-backend.brevo.com/api/email/blocked-domains/{{domain}}` | observed | destructive |

### transactional_sms

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `transactional_sms.get_realtime_sms_stats` | Get per-second transactional SMS activity | `GET transactional-app-backend-sms.brevo.com/api/sms/realtime/stats/seconds` | replayed_ok |  |
| `transactional_sms.get_realtime_sms_totals` | Get real-time transactional SMS totals | `GET transactional-app-backend-sms.brevo.com/api/sms/realtime/totals` | replayed_ok |  |
| `transactional_sms.search_sms_logs` | Search transactional SMS logs | `POST transactional-app-backend-sms.brevo.com/api/sms/logs` | observed |  |

### user

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `user.list_team_members` | List team members and invited users | `GET user-management-api.brevo.com/user/invited/list` | replayed_ok |  |

### webhooks

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `webhooks.activate_outbound_webhook` | Activate outbound webhook | `PUT webhooks-backend.brevo.com/webhooks/outbound/{{webhookId}}/status` | replayed_ok |  |
| `webhooks.create_outbound_webhook` | Create outbound webhook | `POST webhooks-backend.brevo.com/webhooks/outbound` | replayed_ok |  |
| `webhooks.deactivate_outbound_webhook` | Deactivate outbound webhook | `PUT webhooks-backend.brevo.com/webhooks/outbound/{{webhookId}}/status` | replayed_ok |  |
| `webhooks.delete_outbound_webhook` | Delete outbound webhook | `DELETE webhooks-backend.brevo.com/webhooks/outbound/{{webhookId}}` | replayed_ok | destructive |
| `webhooks.get_outbound_webhook` | Get outbound webhook | `GET webhooks-backend.brevo.com/webhooks/outbound/{{webhookId}}` | replayed_ok |  |
| `webhooks.list_inbound_webhooks` | List inbound webhooks | `GET webhooks-backend.brevo.com/webhooks/inbound` | replayed_ok |  |
| `webhooks.list_outbound_webhooks` | List outbound webhooks | `GET webhooks-backend.brevo.com/webhooks/outbound` | replayed_ok |  |
| `webhooks.list_webhook_event_categories` | List webhook event categories | `GET webhooks-backend.brevo.com/eventCategories` | replayed_ok |  |
| `webhooks.update_outbound_webhook` | Update outbound webhook | `PUT webhooks-backend.brevo.com/webhooks/outbound/{{webhookId}}` | replayed_ok |  |

## Documented

### account

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `account.get_account` | Get account details | `GET api.brevo.com/v3/account` | replayed_ok |  |
| `account.get_account_activity` | Get user activity logs | `GET api.brevo.com/v3/organization/activities` | replayed_failed | plan-gated |

### automation

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `automation.create_workflow` | Create an automation workflow | `POST api.brevo.com/v3/automation/workflows` | documented |  |
| `automation.get_automation_catalog` | List automation trigger and step types | `GET api.brevo.com/v3/automation/catalog` | replayed_ok |  |
| `automation.get_automation_step_schema` | Get the fields of a trigger or step type | `GET api.brevo.com/v3/automation/catalog/{{type}}/schema` | documented |  |
| `automation.get_workflow` | Get an automation workflow | `GET api.brevo.com/v3/automation/workflows/{{workflowId}}` | documented |  |
| `automation.get_workflow_metrics` | Get the metrics of an automation workflow | `GET api.brevo.com/v3/automation/workflows/{{workflowId}}/metrics` | documented |  |
| `automation.list_workflows` | List automation workflows | `GET api.brevo.com/v3/automation/workflows` | replayed_ok |  |
| `automation.update_workflow` | Update an automation workflow | `PUT api.brevo.com/v3/automation/workflows/{{workflowId}}` | documented |  |
| `automation.update_workflow_status` | Update the status of an automation workflow | `PUT api.brevo.com/v3/automation/workflows/{{workflowId}}/status` | documented |  |
| `automation.validate_workflow` | Validate an automation workflow | `POST api.brevo.com/v3/automation/workflows/validate` | documented |  |

### balance

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `balance.begin_transaction` | Create new transaction | `POST api.brevo.com/v3/loyalty/balance/programs/{{pid}}/transactions` | documented |  |
| `balance.cancel_transaction` | Cancel transaction | `POST api.brevo.com/v3/loyalty/balance/programs/{{pid}}/transactions/{{tid}}/cancel` | documented |  |
| `balance.complete_transaction` | Complete transaction | `POST api.brevo.com/v3/loyalty/balance/programs/{{pid}}/transactions/{{tid}}/complete` | documented |  |
| `balance.create_balance_limit` | Create balance limits | `POST api.brevo.com/v3/loyalty/balance/programs/{{pid}}/balance-definitions/{{bdid}}/limits` | documented |  |
| `balance.create_balance_order` | Create balance order | `POST api.brevo.com/v3/loyalty/balance/programs/{{pid}}/create-order` | documented |  |
| `balance.create_loyalty_balance_program_balance_definition_by_pid` | Create balance definition | `POST api.brevo.com/v3/loyalty/balance/programs/{{pid}}/balance-definitions` | documented |  |
| `balance.create_loyalty_balance_program_subscription_balance_by_pid_and_cid` | Create subscription balances | `POST api.brevo.com/v3/loyalty/balance/programs/{{pid}}/subscriptions/{{cid}}/balances` | documented |  |
| `balance.delete_balance_definition` | Delete balance definition | `DELETE api.brevo.com/v3/loyalty/balance/programs/{{pid}}/balance-definitions/{{bdid}}` | documented | destructive |
| `balance.delete_balance_limit` | Delete balance limit | `DELETE api.brevo.com/v3/loyalty/balance/programs/{{pid}}/balance-definitions/{{bdid}}/limits/{{blid}}` | documented | destructive |
| `balance.get_balance_definition` | Get balance definition | `GET api.brevo.com/v3/loyalty/balance/programs/{{pid}}/balance-definitions/{{bdid}}` | documented |  |
| `balance.get_balance_definition_list` | Get balance definition list | `GET api.brevo.com/v3/loyalty/balance/programs/{{pid}}/balance-definitions` | documented |  |
| `balance.get_balance_limit` | Get balance limits | `GET api.brevo.com/v3/loyalty/balance/programs/{{pid}}/balance-definitions/{{bdid}}/limits/{{blid}}` | documented |  |
| `balance.get_contact_balances` | Get balance list | `GET api.brevo.com/v3/loyalty/balance/programs/{{pid}}/contact-balances` | documented |  |
| `balance.get_loyalty_balance_program_active_balance_by_pid` | Get Active Balances API | `GET api.brevo.com/v3/loyalty/balance/programs/{{pid}}/active-balance` | documented |  |
| `balance.get_loyalty_balance_program_transaction_history_by_pid` | Get Transaction History API | `GET api.brevo.com/v3/loyalty/balance/programs/{{pid}}/transaction-history` | documented |  |
| `balance.get_subscription_balances` | Get subscription balances | `GET api.brevo.com/v3/loyalty/balance/programs/{{pid}}/subscriptions/{{cid}}/balances` | documented |  |
| `balance.update_balance_definition` | Update balance definition | `PUT api.brevo.com/v3/loyalty/balance/programs/{{pid}}/balance-definitions/{{bdid}}` | documented |  |
| `balance.update_balance_limit` | Updates balance limit | `PUT api.brevo.com/v3/loyalty/balance/programs/{{pid}}/balance-definitions/{{bdid}}/limits/{{blid}}` | documented |  |

### branding

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `branding.fetch_brand_from_website` | Suggest a brand kit from a website | `POST api.brevo.com/v3/branding/brand-fetch` | documented |  |
| `branding.get_brand` | Get the brand kit | `GET api.brevo.com/v3/branding/brand` | replayed_ok |  |
| `branding.get_social_icons` | List custom social icons | `GET api.brevo.com/v3/branding/social-icons` | replayed_ok |  |
| `branding.update_brand` | Update the brand kit | `POST api.brevo.com/v3/branding/brand` | documented |  |
| `branding.update_brand_website` | Set the website of the brand kit | `PUT api.brevo.com/v3/branding/account/website` | documented |  |
| `branding.upsert_social_icon` | Add or update a custom social icon | `POST api.brevo.com/v3/branding/social-icons` | documented |  |

### companies

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `companies.create_companies_import` | Import companies(creation and updation) | `POST api.brevo.com/v3/companies/import` | documented |  |
| `companies.create_company` | Create a company | `POST api.brevo.com/v3/companies` | replayed_ok |  |
| `companies.create_crm_attribute` | Create a company/deal attribute | `POST api.brevo.com/v3/crm/attributes` | documented |  |
| `companies.delete_company_by_id` | Delete a company | `DELETE api.brevo.com/v3/companies/{{id}}` | replayed_ok | destructive |
| `companies.delete_crm_attribute_by_id` | Delete an attribute | `DELETE api.brevo.com/v3/crm/attributes/{{id}}` | documented | destructive |
| `companies.get_company_by_id` | Get a company | `GET api.brevo.com/v3/companies/{{id}}` | replayed_ok |  |
| `companies.list_companies` | Get all Companies | `GET api.brevo.com/v3/companies` | replayed_ok |  |
| `companies.list_crm_attributes_companies` | Get company attributes | `GET api.brevo.com/v3/crm/attributes/companies` | replayed_ok |  |
| `companies.update_companies_link_unlink_by_id` | Link and Unlink company with contact and deal | `PATCH api.brevo.com/v3/companies/link-unlink/{{id}}` | replayed_ok |  |
| `companies.update_company_by_id` | Update a company | `PATCH api.brevo.com/v3/companies/{{id}}` | replayed_ok |  |
| `companies.update_crm_attribute_by_id` | Update an attribute | `PATCH api.brevo.com/v3/crm/attributes/{{id}}` | documented |  |

### consent_groups

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `consent_groups.create_consent_group` | Create a consent group | `POST api.brevo.com/v3/contacts/consent-groups` | documented |  |
| `consent_groups.delete_consent_group` | Delete a consent group | `DELETE api.brevo.com/v3/contacts/consent-groups/{{id}}` | documented | destructive |
| `consent_groups.get_consent_group` | Get a consent group | `GET api.brevo.com/v3/contacts/consent-groups/{{id}}` | documented |  |
| `consent_groups.get_consent_groups` | List all consent groups | `GET api.brevo.com/v3/contacts/consent-groups` | replayed_failed | plan-gated |
| `consent_groups.update_consent_group` | Update a consent group | `PUT api.brevo.com/v3/contacts/consent-groups/{{id}}` | documented |  |

### contacts

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `contacts.add_contact_to_list` | Add existing contacts to a list | `POST api.brevo.com/v3/contacts/lists/{{listId}}/contacts/add` | replayed_ok |  |
| `contacts.create_attribute` | Create contact attribute | `POST api.brevo.com/v3/contacts/attributes/{{attributeCategory}}/{{attributeName}}` | documented |  |
| `contacts.create_contact` | Create a contact | `POST api.brevo.com/v3/contacts` | replayed_ok |  |
| `contacts.create_doi_contact` | Create Contact via DOI (Double-Opt-In) Flow | `POST api.brevo.com/v3/contacts/doubleOptinConfirmation` | documented |  |
| `contacts.create_folder` | Create a folder | `POST api.brevo.com/v3/contacts/folders` | replayed_ok |  |
| `contacts.create_list` | Create a list | `POST api.brevo.com/v3/contacts/lists` | replayed_ok |  |
| `contacts.delete_attribute` | Delete an attribute | `DELETE api.brevo.com/v3/contacts/attributes/{{attributeCategory}}/{{attributeName}}` | documented | destructive |
| `contacts.delete_contact` | Delete a contact | `DELETE api.brevo.com/v3/contacts/{{identifier}}` | replayed_ok | destructive |
| `contacts.delete_folder` | Delete a folder (and all its lists) | `DELETE api.brevo.com/v3/contacts/folders/{{folderId}}` | replayed_ok | destructive |
| `contacts.delete_list` | Delete a list | `DELETE api.brevo.com/v3/contacts/lists/{{listId}}` | replayed_ok | destructive |
| `contacts.delete_multi_attribute_options` | Delete a multiple-choice attribute option | `DELETE api.brevo.com/v3/contacts/attributes/{{attributeType}}/{{multipleChoiceAttribute}}/{{multipleChoiceAttributeOption}}` | documented | destructive |
| `contacts.get_attributes` | List all attributes | `GET api.brevo.com/v3/contacts/attributes` | replayed_ok |  |
| `contacts.get_contact_info` | Get a contact's details | `GET api.brevo.com/v3/contacts/{{identifier}}` | replayed_ok |  |
| `contacts.get_contact_stats` | Get email campaigns' statistics for a contact | `GET api.brevo.com/v3/contacts/{{identifier}}/campaignStats` | documented |  |
| `contacts.get_contacts` | Get all the contacts | `GET api.brevo.com/v3/contacts` | replayed_ok |  |
| `contacts.get_contacts_from_list` | Get contacts in a list | `GET api.brevo.com/v3/contacts/lists/{{listId}}/contacts` | replayed_ok |  |
| `contacts.get_folder` | Returns a folder's details | `GET api.brevo.com/v3/contacts/folders/{{folderId}}` | replayed_ok |  |
| `contacts.get_folder_lists` | Get lists in a folder | `GET api.brevo.com/v3/contacts/folders/{{folderId}}/lists` | documented |  |
| `contacts.get_folders` | Get all folders | `GET api.brevo.com/v3/contacts/folders` | replayed_ok |  |
| `contacts.get_list` | Get a list's details | `GET api.brevo.com/v3/contacts/lists/{{listId}}` | replayed_ok |  |
| `contacts.get_lists` | Get all the lists | `GET api.brevo.com/v3/contacts/lists` | replayed_ok |  |
| `contacts.get_segments` | Get all the segments | `GET api.brevo.com/v3/contacts/segments` | replayed_ok |  |
| `contacts.import_contacts` | Import contacts | `POST api.brevo.com/v3/contacts/import` | documented |  |
| `contacts.remove_contact_from_list` | Delete a contact from a list | `POST api.brevo.com/v3/contacts/lists/{{listId}}/contacts/remove` | replayed_ok | destructive |
| `contacts.request_contact_export` | Export contacts | `POST api.brevo.com/v3/contacts/export` | documented |  |
| `contacts.update_attribute` | Update contact attribute | `PUT api.brevo.com/v3/contacts/attributes/{{attributeCategory}}/{{attributeName}}` | documented |  |
| `contacts.update_batch_contacts` | Update multiple contacts | `POST api.brevo.com/v3/contacts/batch` | documented |  |
| `contacts.update_contact` | Update a contact | `PUT api.brevo.com/v3/contacts/{{identifier}}` | replayed_ok |  |
| `contacts.update_folder` | Update a folder | `PUT api.brevo.com/v3/contacts/folders/{{folderId}}` | replayed_ok |  |
| `contacts.update_list` | Update a list | `PUT api.brevo.com/v3/contacts/lists/{{listId}}` | replayed_ok |  |

### conversations

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `conversations.create_conversations_agent_online_ping` | Sets agent's status to online for 2-3 minutes | `POST api.brevo.com/v3/conversations/agentOnlinePing` | documented |  |
| `conversations.create_conversations_message` | Send a message as an agent | `POST api.brevo.com/v3/conversations/messages` | documented | destructive |
| `conversations.create_conversations_pushed_message` | Send an automated message to a visitor | `POST api.brevo.com/v3/conversations/pushedMessages` | documented | destructive |
| `conversations.delete_conversations_message_by_id` | Delete a message sent by an agent | `DELETE api.brevo.com/v3/conversations/messages/{{id}}` | documented | destructive |
| `conversations.delete_conversations_pushed_message_by_id` | Delete an automated message | `DELETE api.brevo.com/v3/conversations/pushedMessages/{{id}}` | documented | destructive |
| `conversations.get_conversations_message_by_id` | Get a message | `GET api.brevo.com/v3/conversations/messages/{{id}}` | documented |  |
| `conversations.get_conversations_pushed_message_by_id` | Get an automated message | `GET api.brevo.com/v3/conversations/pushedMessages/{{id}}` | documented |  |
| `conversations.update_conversations_message_by_id` | Update a message sent by an agent | `PUT api.brevo.com/v3/conversations/messages/{{id}}` | documented |  |
| `conversations.update_conversations_pushed_message_by_id` | Update an automated message | `PUT api.brevo.com/v3/conversations/pushedMessages/{{id}}` | documented |  |
| `conversations.update_conversations_visitor_group` | Set visitor group assignment | `PUT api.brevo.com/v3/conversations/visitorGroup` | documented |  |

### coupons

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `coupons.create_coupon_collection` | Create а coupon collection | `POST api.brevo.com/v3/couponCollections` | documented |  |
| `coupons.create_coupons` | Create coupons for a coupon collection | `POST api.brevo.com/v3/coupons` | documented |  |
| `coupons.get_coupon_collection` | Get a coupon collection by id | `GET api.brevo.com/v3/couponCollections/{{id}}` | documented |  |
| `coupons.get_coupon_collections` | Get all your coupon collections | `GET api.brevo.com/v3/couponCollections` | replayed_failed |  |
| `coupons.update_coupon_collection` | Update a coupon collection by id | `PATCH api.brevo.com/v3/couponCollections/{{id}}` | documented |  |

### custom_objects

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `custom_objects.batch_delete_object_records` | Delete multiple object records (up to 1000) asynchronously | `POST api.brevo.com/v3/objects/{{object_type}}/batch/delete` | documented | destructive |
| `custom_objects.get_associated_records` | Get the records associated with an object record | `GET api.brevo.com/v3/objects/{{object_type}}/associated-records` | documented | plan-gated |
| `custom_objects.getrecords` | Get the list of object records and total records count for an object. | `GET api.brevo.com/v3/objects/{{object_type}}/records` | documented | plan-gated |
| `custom_objects.upsertrecords` | Create/Update object records in bulk | `POST api.brevo.com/v3/objects/{{object_type}}/batch/upsert` | documented | plan-gated |

### deals

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `deals.create_crm_deal` | Create a deal | `POST api.brevo.com/v3/crm/deals` | replayed_ok |  |
| `deals.create_crm_deals_import` | Import deals(creation and updation) | `POST api.brevo.com/v3/crm/deals/import` | documented |  |
| `deals.delete_crm_deal_by_id` | Delete a deal | `DELETE api.brevo.com/v3/crm/deals/{{id}}` | replayed_ok | destructive |
| `deals.get_crm_deal_by_id` | Get a deal | `GET api.brevo.com/v3/crm/deals/{{id}}` | replayed_ok |  |
| `deals.get_crm_pipeline_detail_by_pipeline_id` | Get a pipeline | `GET api.brevo.com/v3/crm/pipeline/details/{{pipelineID}}` | documented |  |
| `deals.get_crm_pipeline_details_all` | Get all pipelines | `GET api.brevo.com/v3/crm/pipeline/details/all` | replayed_ok |  |
| `deals.list_crm_attributes_deals` | Get deal attributes | `GET api.brevo.com/v3/crm/attributes/deals` | replayed_ok |  |
| `deals.list_crm_deals` | Get all deals | `GET api.brevo.com/v3/crm/deals` | replayed_ok |  |
| `deals.list_crm_pipeline_details` | Get pipeline stages | `GET api.brevo.com/v3/crm/pipeline/details` | replayed_ok |  |
| `deals.update_crm_deal_by_id` | Update a deal | `PATCH api.brevo.com/v3/crm/deals/{{id}}` | replayed_ok |  |
| `deals.update_crm_deals_link_unlink_by_id` | Link and Unlink a deal with contacts and companies | `PATCH api.brevo.com/v3/crm/deals/link-unlink/{{id}}` | documented |  |

### domains

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `domains.authenticate_domain` | Authenticate a sender domain | `PUT api.brevo.com/v3/senders/domains/{{domainName}}/authenticate` | documented |  |
| `domains.create_domain` | Create a new sender domain | `POST api.brevo.com/v3/senders/domains` | documented |  |
| `domains.delete_domain` | Delete a sender domain | `DELETE api.brevo.com/v3/senders/domains/{{domainName}}` | documented | destructive |
| `domains.get_domain_configuration` | Get a sender domain configuration | `GET api.brevo.com/v3/senders/domains/{{domainName}}` | documented |  |
| `domains.get_domains` | Get the list of all sender domains | `GET api.brevo.com/v3/senders/domains` | replayed_ok |  |

### ecommerce

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `ecommerce.add_wishlist_item` | Add a product to a wishlist | `POST api.brevo.com/v3/wishlists/{{id}}/items` | documented |  |
| `ecommerce.create_batch_order` | Create orders in batch | `POST api.brevo.com/v3/orders/status/batch` | documented |  |
| `ecommerce.create_ecommerce_activate` | Activate the eCommerce app | `POST api.brevo.com/v3/ecommerce/activate` | documented |  |
| `ecommerce.create_order` | Managing the status of the order | `POST api.brevo.com/v3/orders/status` | documented |  |
| `ecommerce.create_product_alert` | Create a product alert for a contact | `POST api.brevo.com/v3/products/{{id}}/alerts/{{type}}` | documented |  |
| `ecommerce.create_update_batch_category` | Create categories in batch | `POST api.brevo.com/v3/categories/batch` | documented |  |
| `ecommerce.create_update_batch_products` | Create products in batch | `POST api.brevo.com/v3/products/batch` | documented |  |
| `ecommerce.create_update_batch_wishlist` | Create or replace wishlists in batch | `POST api.brevo.com/v3/wishlists/batch` | documented |  |
| `ecommerce.create_update_category` | Create/Update a category | `POST api.brevo.com/v3/categories` | documented |  |
| `ecommerce.create_update_product` | Create/Update a product | `POST api.brevo.com/v3/products` | documented |  |
| `ecommerce.create_update_wishlist` | Create or replace a wishlist | `PUT api.brevo.com/v3/wishlists/{{id}}` | documented |  |
| `ecommerce.delete_wishlist` | Delete a wishlist | `DELETE api.brevo.com/v3/wishlists/{{id}}` | documented | destructive |
| `ecommerce.get_categories` | Return all your categories | `GET api.brevo.com/v3/categories` | replayed_failed | plan-gated |
| `ecommerce.get_category_info` | Get a category details | `GET api.brevo.com/v3/categories/{{id}}` | documented |  |
| `ecommerce.get_ecommerce_attribution_metric_by_conversion_source_and_conversion_source_id` | Get detailed attribution metrics for a single Brevo campaign or workflow | `GET api.brevo.com/v3/ecommerce/attribution/metrics/{{conversionSource}}/{{conversionSourceId}}` | documented |  |
| `ecommerce.get_ecommerce_attribution_product_by_conversion_source_and_conversion_source_id` | Get attributed product sales for a single Brevo campaign or workflow | `GET api.brevo.com/v3/ecommerce/attribution/products/{{conversionSource}}/{{conversionSourceId}}` | documented |  |
| `ecommerce.get_ecommerce_config_display_currency` | Get the ISO 4217 compliant display currency code for your Brevo account | `GET api.brevo.com/v3/ecommerce/config/displayCurrency` | replayed_failed |  |
| `ecommerce.get_orders` | Get order details | `GET api.brevo.com/v3/orders` | replayed_failed | plan-gated |
| `ecommerce.get_product_info` | Get a product's details | `GET api.brevo.com/v3/products/{{id}}` | documented |  |
| `ecommerce.get_products` | Return all your products | `GET api.brevo.com/v3/products` | replayed_failed | plan-gated |
| `ecommerce.get_wishlists` | Return the wishlists of a contact | `GET api.brevo.com/v3/wishlists` | replayed_failed |  |
| `ecommerce.list_ecommerce_attribution_metrics` | Get attribution metrics for one or more Brevo campaigns or workflows | `GET api.brevo.com/v3/ecommerce/attribution/metrics` | replayed_failed |  |
| `ecommerce.remove_wishlist_item` | Remove a product from a wishlist | `DELETE api.brevo.com/v3/wishlists/{{id}}/items/{{productId}}` | documented | destructive |
| `ecommerce.set_config_display_currency` | Set the ISO 4217 compliant display currency code for your Brevo account | `POST api.brevo.com/v3/ecommerce/config/displayCurrency` | documented |  |

### email_campaigns

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `email_campaigns.create_email_campaign` | Create an email campaign | `POST api.brevo.com/v3/emailCampaigns` | replayed_ok |  |
| `email_campaigns.delete_email_campaign` | Delete an email campaign | `DELETE api.brevo.com/v3/emailCampaigns/{{campaignId}}` | replayed_ok | destructive |
| `email_campaigns.email_export_recipients` | Export the recipients of an email campaign | `POST api.brevo.com/v3/emailCampaigns/{{campaignId}}/exportRecipients` | documented |  |
| `email_campaigns.get_ab_test_campaign_result` | Get an A/B test email campaign results | `GET api.brevo.com/v3/emailCampaigns/{{campaignId}}/abTestCampaignResult` | documented |  |
| `email_campaigns.get_email_campaign` | Get an email campaign report | `GET api.brevo.com/v3/emailCampaigns/{{campaignId}}` | replayed_ok |  |
| `email_campaigns.get_email_campaigns` | Return all your created email campaigns | `GET api.brevo.com/v3/emailCampaigns` | replayed_ok |  |
| `email_campaigns.get_shared_template_url` | Get a shared template url | `GET api.brevo.com/v3/emailCampaigns/{{campaignId}}/sharedUrl` | documented |  |
| `email_campaigns.send_email_campaign_now` | Send an email campaign immediately, based on campaignId | `POST api.brevo.com/v3/emailCampaigns/{{campaignId}}/sendNow` | documented | destructive |
| `email_campaigns.send_report` | Send the report of a campaign | `POST api.brevo.com/v3/emailCampaigns/{{campaignId}}/sendReport` | documented | destructive |
| `email_campaigns.send_test_email` | Send an email campaign to your test list | `POST api.brevo.com/v3/emailCampaigns/{{campaignId}}/sendTest` | documented | destructive |
| `email_campaigns.update_campaign_status` | Update an email campaign status | `PUT api.brevo.com/v3/emailCampaigns/{{campaignId}}/status` | documented |  |
| `email_campaigns.update_email_campaign` | Update an email campaign | `PUT api.brevo.com/v3/emailCampaigns/{{campaignId}}` | replayed_ok |  |
| `email_campaigns.upload_image_to_gallery` | Upload an image to your account's image gallery | `POST api.brevo.com/v3/emailCampaigns/images` | documented |  |

### email_editor

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `email_editor.convert_html` | Convert HTML into a drag-and-drop design | `POST api.brevo.com/v3/smtp/template/convert-html` | documented |  |
| `email_editor.create_template` | Create a drag-and-drop email template | `POST api.brevo.com/v3/smtp/template/user-templates` | documented |  |
| `email_editor.update_template` | Update a drag-and-drop email template | `PUT api.brevo.com/v3/smtp/template/user-templates/{{templateId}}` | documented |  |

### event

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `event.create_batch_events` | Create events in batch | `POST api.brevo.com/v3/events/batch` | documented |  |
| `event.create_event` | Create an event | `POST api.brevo.com/v3/events` | documented |  |
| `event.get_events` | Get events | `GET api.brevo.com/v3/events` | replayed_ok |  |

### external_feeds

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `external_feeds.create_external_feed` | Create external feed | `POST api.brevo.com/v3/feeds` | documented |  |
| `external_feeds.delete_external_feed` | Delete external feed | `DELETE api.brevo.com/v3/feeds/{{uuid}}` | documented | destructive |
| `external_feeds.get_all_external_feeds` | Get all external feeds | `GET api.brevo.com/v3/feeds` | replayed_failed | plan-gated |
| `external_feeds.get_external_feed_by_uuid` | Get external feed details | `GET api.brevo.com/v3/feeds/{{uuid}}` | documented |  |
| `external_feeds.update_external_feed` | Update external feed | `PUT api.brevo.com/v3/feeds/{{uuid}}` | documented |  |

### files

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `files.create_crm_file` | Upload a file | `POST api.brevo.com/v3/crm/files` | documented |  |
| `files.delete_crm_file_by_id` | Delete a file | `DELETE api.brevo.com/v3/crm/files/{{id}}` | documented | destructive |
| `files.get_crm_file_by_id` | Download a file | `GET api.brevo.com/v3/crm/files/{{id}}` | documented |  |
| `files.get_crm_file_data_by_id` | Get file details | `GET api.brevo.com/v3/crm/files/{{id}}/data` | documented |  |
| `files.list_crm_files` | Get all files | `GET api.brevo.com/v3/crm/files` | replayed_ok |  |

### inbound_parsing

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `inbound_parsing.get_inbound_email_attachment` | Retrieve inbound attachment with download token. | `GET api.brevo.com/v3/inbound/attachments/{{downloadToken}}` | documented |  |
| `inbound_parsing.get_inbound_email_events` | Get the list of all the events for the received emails. | `GET api.brevo.com/v3/inbound/events` | replayed_ok |  |
| `inbound_parsing.get_inbound_email_events_by_uuid` | Fetch all events history for one particular received email. | `GET api.brevo.com/v3/inbound/events/{{uuid}}` | documented |  |

### master_account

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `master_account.create_corporate_group` | Create a new group of sub-accounts | `POST api.brevo.com/v3/corporate/group` | documented | plan-gated |
| `master_account.create_corporate_sso_token` | Generate SSO token to access admin account | `POST api.brevo.com/v3/corporate/ssoToken` | documented | plan-gated |
| `master_account.create_corporate_sub_account` | Create a new sub-account under a master account. | `POST api.brevo.com/v3/corporate/subAccount` | documented | plan-gated |
| `master_account.create_corporate_sub_account_ip_associate` | Associate an IP to sub-accounts | `POST api.brevo.com/v3/corporate/subAccount/ip/associate` | documented | plan-gated |
| `master_account.create_corporate_sub_account_key` | Create an API key for a sub-account | `POST api.brevo.com/v3/corporate/subAccount/key` | documented | plan-gated |
| `master_account.create_corporate_sub_account_sso_token` | Generate SSO token to access sub-account | `POST api.brevo.com/v3/corporate/subAccount/ssoToken` | documented | plan-gated |
| `master_account.delete_corporate_group_by_id` | Delete a group | `DELETE api.brevo.com/v3/corporate/group/{{id}}` | documented | destructive plan-gated |
| `master_account.delete_corporate_sub_account_by_id` | Delete a sub-account | `DELETE api.brevo.com/v3/corporate/subAccount/{{id}}` | documented | destructive plan-gated |
| `master_account.delete_corporate_user_revoke_by_email` | Revoke an admin user | `DELETE api.brevo.com/v3/corporate/user/revoke/{{email}}` | documented | destructive plan-gated |
| `master_account.get_corporate_group_by_id` | GET a group details | `GET api.brevo.com/v3/corporate/group/{{id}}` | documented | plan-gated |
| `master_account.get_corporate_invited_users_list` | Get the list of all admin users | `GET api.brevo.com/v3/corporate/invited/users` | replayed_failed | plan-gated |
| `master_account.get_corporate_ip` | List of all IPs | `GET api.brevo.com/v3/corporate/ip` | replayed_failed | plan-gated |
| `master_account.get_corporate_master_account` | Get the details of requested master account | `GET api.brevo.com/v3/corporate/masterAccount` | replayed_failed | plan-gated |
| `master_account.get_corporate_sub_account` | Get the list of all the sub-accounts of the master account. | `GET api.brevo.com/v3/corporate/subAccount` | documented | plan-gated |
| `master_account.get_corporate_sub_account_by_id` | Get sub-account details | `GET api.brevo.com/v3/corporate/subAccount/{{id}}` | documented | plan-gated |
| `master_account.get_corporate_user_permission` | Check admin user permissions | `GET api.brevo.com/v3/corporate/user/{{email}}/permissions` | documented | plan-gated |
| `master_account.get_sub_account_groups` | Get the list of groups | `GET api.brevo.com/v3/corporate/groups` | replayed_failed | plan-gated |
| `master_account.invite_admin_user` | Send invitation to an admin user | `POST api.brevo.com/v3/corporate/user/invitation/send` | documented | destructive plan-gated |
| `master_account.update_corporate_group_by_id` | Update a group of sub-accounts | `PUT api.brevo.com/v3/corporate/group/{{id}}` | documented | plan-gated |
| `master_account.update_corporate_group_unlink_sub_accounts_by_group_id` | Delete sub-account from group | `PUT api.brevo.com/v3/corporate/group/unlink/{{groupId}}/subAccounts` | documented | plan-gated |
| `master_account.update_corporate_sub_account_applications_toggle_by_id` | Enable/disable sub-account application(s) | `PUT api.brevo.com/v3/corporate/subAccount/{{id}}/applications/toggle` | documented | plan-gated |
| `master_account.update_corporate_sub_account_ip_dissociate` | Dissociate an IP to sub-accounts | `PUT api.brevo.com/v3/corporate/subAccount/ip/dissociate` | documented | plan-gated |
| `master_account.update_corporate_sub_account_plan_by_id` | Update sub-account plan | `PUT api.brevo.com/v3/corporate/subAccount/{{id}}/plan` | documented | plan-gated |
| `master_account.update_corporate_sub_accounts_plan` | Update sub-accounts plan | `PUT api.brevo.com/v3/corporate/subAccounts/plan` | documented | plan-gated |
| `master_account.update_corporate_user_invitation_by_action_and_email` | Resend / cancel admin user invitation | `PUT api.brevo.com/v3/corporate/user/invitation/{{action}}/{{email}}` | documented | destructive plan-gated |
| `master_account.update_corporate_user_permissions_by_email` | Change admin user permissions | `PUT api.brevo.com/v3/corporate/user/{{email}}/permissions` | documented | plan-gated |

### notes

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `notes.create_crm_note` | Create a note | `POST api.brevo.com/v3/crm/notes` | replayed_ok |  |
| `notes.delete_crm_note_by_id` | Delete a note | `DELETE api.brevo.com/v3/crm/notes/{{id}}` | replayed_ok | destructive |
| `notes.get_crm_note_by_id` | Get a note | `GET api.brevo.com/v3/crm/notes/{{id}}` | replayed_ok |  |
| `notes.list_crm_notes` | Get all notes | `GET api.brevo.com/v3/crm/notes` | replayed_ok |  |
| `notes.update_crm_note_by_id` | Update a note | `PATCH api.brevo.com/v3/crm/notes/{{id}}` | replayed_ok |  |

### payments

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `payments.create_payment_request` | Create a payment request | `POST api.brevo.com/v3/payments/requests` | documented | destructive |
| `payments.delete_payment_request` | Delete a payment request. | `DELETE api.brevo.com/v3/payments/requests/{{id}}` | documented | destructive |
| `payments.get_payment_request` | Get payment request details | `GET api.brevo.com/v3/payments/requests/{{id}}` | documented |  |

### process

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `process.get_process` | Get process details | `GET api.brevo.com/v3/processes/{{processId}}` | documented |  |
| `process.get_processes` | Get background processes | `GET api.brevo.com/v3/processes` | replayed_ok |  |

### program

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `program.create_new_lp` | Create loyalty program | `POST api.brevo.com/v3/loyalty/config/programs` | documented |  |
| `program.delete_contact_members` | Delete subscription member | `DELETE api.brevo.com/v3/loyalty/config/programs/{{pid}}/subscription-members` | documented | destructive |
| `program.delete_contact_subscription` | Delete subscription | `DELETE api.brevo.com/v3/loyalty/config/programs/{{pid}}/contact/{{cid}}` | documented | destructive |
| `program.delete_loyalty_program` | Delete Loyalty Program | `DELETE api.brevo.com/v3/loyalty/config/programs/{{pid}}` | documented | destructive |
| `program.get_loyalty_program_info` | Get loyalty program Info | `GET api.brevo.com/v3/loyalty/config/programs/{{pid}}` | documented |  |
| `program.get_lp_list` | Get loyalty program list | `GET api.brevo.com/v3/loyalty/config/programs` | replayed_ok |  |
| `program.get_parameter_subscription_info` | Get Subscription Data | `GET api.brevo.com/v3/loyalty/config/programs/{{pid}}/account-info` | documented |  |
| `program.partially_update_loyalty_program` | Partially update loyalty program | `PATCH api.brevo.com/v3/loyalty/config/programs/{{pid}}` | documented |  |
| `program.publish_loyalty_program` | Publish loyalty program | `POST api.brevo.com/v3/loyalty/config/programs/{{pid}}/publish` | documented |  |
| `program.subscribe_member_to_a_subscription` | Create subscription member | `POST api.brevo.com/v3/loyalty/config/programs/{{pid}}/subscription-members` | documented |  |
| `program.subscribe_to_loyalty_program` | Create subscription | `POST api.brevo.com/v3/loyalty/config/programs/{{pid}}/subscriptions` | documented |  |
| `program.update_loyalty_program` | Update loyalty program | `PUT api.brevo.com/v3/loyalty/config/programs/{{pid}}` | documented |  |

### reward

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `reward.complete_redeem_transaction` | Complete redeem voucher request | `POST api.brevo.com/v3/loyalty/offer/programs/{{pid}}/rewards/redeem/{{tid}}/complete` | documented |  |
| `reward.create_reward` | Create a reward | `POST api.brevo.com/v3/loyalty/offer/programs/{{pid}}/offers` | documented |  |
| `reward.create_voucher` | Create a voucher | `POST api.brevo.com/v3/loyalty/offer/programs/{{pid}}/rewards/attribute` | documented |  |
| `reward.get_code_count` | Get code count | `GET api.brevo.com/v3/loyalty/offer/programs/{{pid}}/code-pools/{{cpid}}/codes-count` | documented |  |
| `reward.get_loyalty_offer_program_reward_by_pid_and_rid` | Get reward information | `GET api.brevo.com/v3/loyalty/offer/programs/{{pid}}/rewards/{{rid}}` | documented |  |
| `reward.list_loyalty_offer_program_offers_by_pid` | Get Reward Page API | `GET api.brevo.com/v3/loyalty/offer/programs/{{pid}}/offers` | documented |  |
| `reward.list_loyalty_offer_program_vouchers_by_pid` | Get voucher for a contact | `GET api.brevo.com/v3/loyalty/offer/programs/{{pid}}/vouchers` | documented |  |
| `reward.redeem_voucher` | Create redeem voucher request | `POST api.brevo.com/v3/loyalty/offer/programs/{{pid}}/rewards/redeem` | documented |  |
| `reward.revoke_vouchers` | Revoke vouchers | `DELETE api.brevo.com/v3/loyalty/offer/programs/{{pid}}/rewards/revoke` | documented | destructive |
| `reward.validate_reward` | Validate a reward | `POST api.brevo.com/v3/loyalty/offer/programs/{{pid}}/rewards/validate` | documented |  |

### senders

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `senders.create_sender` | Create email sender | `POST api.brevo.com/v3/senders` | documented |  |
| `senders.delete_sender` | Delete a sender | `DELETE api.brevo.com/v3/senders/{{senderId}}` | documented | destructive |
| `senders.get_ips` | Get all the dedicated IPs for your account | `GET api.brevo.com/v3/senders/ips` | replayed_ok |  |
| `senders.get_ips_from_sender` | Get all the dedicated IPs for a specific sender | `GET api.brevo.com/v3/senders/{{senderId}}/ips` | documented |  |
| `senders.get_senders` | Get email senders | `GET api.brevo.com/v3/senders` | replayed_ok |  |
| `senders.update_sender` | Update a sender | `PUT api.brevo.com/v3/senders/{{senderId}}` | documented |  |
| `senders.validate_sender_by_otp` | Validate a sender using OTP | `PUT api.brevo.com/v3/senders/{{senderId}}/validate` | documented |  |

### sms_campaigns

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `sms_campaigns.create_sms_campaign` | Creates an SMS campaign | `POST api.brevo.com/v3/smsCampaigns` | documented |  |
| `sms_campaigns.delete_sms_campaign` | Delete an SMS campaign | `DELETE api.brevo.com/v3/smsCampaigns/{{campaignId}}` | documented | destructive |
| `sms_campaigns.get_sms_campaign` | Get an SMS campaign | `GET api.brevo.com/v3/smsCampaigns/{{campaignId}}` | documented |  |
| `sms_campaigns.get_sms_campaigns` | Returns the information for all your created SMS campaigns | `GET api.brevo.com/v3/smsCampaigns` | replayed_ok |  |
| `sms_campaigns.request_sms_recipient_export` | Export an SMS campaign's recipients | `POST api.brevo.com/v3/smsCampaigns/{{campaignId}}/exportRecipients` | documented |  |
| `sms_campaigns.send_sms_campaign_now` | Send your SMS campaign immediately | `POST api.brevo.com/v3/smsCampaigns/{{campaignId}}/sendNow` | documented | destructive |
| `sms_campaigns.send_sms_report` | Send an SMS campaign's report | `POST api.brevo.com/v3/smsCampaigns/{{campaignId}}/sendReport` | documented | destructive |
| `sms_campaigns.send_test_sms` | Send a test SMS campaign | `POST api.brevo.com/v3/smsCampaigns/{{campaignId}}/sendTest` | documented | destructive |
| `sms_campaigns.update_sms_campaign` | Update an SMS campaign | `PUT api.brevo.com/v3/smsCampaigns/{{campaignId}}` | documented |  |
| `sms_campaigns.update_sms_campaign_status` | Update a campaign's status | `PUT api.brevo.com/v3/smsCampaigns/{{campaignId}}/status` | documented |  |

### sms_templates

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `sms_templates.get_sms_templates` | Return all your created SMS templates | `GET api.brevo.com/v3/transactionalSMS/templates` | replayed_ok |  |

### tasks

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `tasks.create_crm_task` | Create a task | `POST api.brevo.com/v3/crm/tasks` | documented |  |
| `tasks.delete_crm_task_by_id` | Delete a task | `DELETE api.brevo.com/v3/crm/tasks/{{id}}` | documented | destructive |
| `tasks.get_crm_task_by_id` | Get a task | `GET api.brevo.com/v3/crm/tasks/{{id}}` | documented |  |
| `tasks.list_crm_tasks` | Get all tasks | `GET api.brevo.com/v3/crm/tasks` | replayed_ok |  |
| `tasks.list_crm_tasktypes` | Get all task types | `GET api.brevo.com/v3/crm/tasktypes` | replayed_ok |  |
| `tasks.update_crm_task_by_id` | Update a task | `PATCH api.brevo.com/v3/crm/tasks/{{id}}` | documented |  |

### tier

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `tier.add_subscription_to_tier` | Assign a tier | `POST api.brevo.com/v3/loyalty/tier/programs/{{pid}}/contacts/{{cid}}/tiers/{{tid}}` | documented |  |
| `tier.create_tier_for_tier_group` | Create a tier | `POST api.brevo.com/v3/loyalty/tier/programs/{{pid}}/tier-groups/{{gid}}/tiers` | documented |  |
| `tier.create_tier_group` | Create a tier group | `POST api.brevo.com/v3/loyalty/tier/programs/{{pid}}/tier-groups` | documented |  |
| `tier.delete_tier` | Delete tier | `DELETE api.brevo.com/v3/loyalty/tier/programs/{{pid}}/tiers/{{tid}}` | documented | destructive |
| `tier.delete_tier_group` | Delete tier group | `DELETE api.brevo.com/v3/loyalty/tier/programs/{{pid}}/tier-groups/{{gid}}` | documented | destructive |
| `tier.get_list_of_tier_groups` | List tier groups | `GET api.brevo.com/v3/loyalty/tier/programs/{{pid}}/tier-groups` | documented |  |
| `tier.get_loyalty_program_tier` | List tiers | `GET api.brevo.com/v3/loyalty/tier/programs/{{pid}}/tiers` | documented |  |
| `tier.get_tier_group` | Get tier group | `GET api.brevo.com/v3/loyalty/tier/programs/{{pid}}/tier-groups/{{gid}}` | documented |  |
| `tier.update_tier` | Update tier | `PUT api.brevo.com/v3/loyalty/tier/programs/{{pid}}/tiers/{{tid}}` | documented |  |
| `tier.update_tier_group` | Update tier group | `PUT api.brevo.com/v3/loyalty/tier/programs/{{pid}}/tier-groups/{{gid}}` | documented |  |

### transactional_emails

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `transactional_emails.block_new_domain` | Add a new domain to the list of blocked domains | `POST api.brevo.com/v3/smtp/blockedDomains` | documented |  |
| `transactional_emails.create_smtp_template` | Create an email template | `POST api.brevo.com/v3/smtp/templates` | replayed_ok |  |
| `transactional_emails.delete_blocked_domain` | Unblock an existing domain from the list of blocked domains | `DELETE api.brevo.com/v3/smtp/blockedDomains/{{domain}}` | documented | destructive |
| `transactional_emails.delete_hardbounces` | Delete hardbounces | `POST api.brevo.com/v3/smtp/deleteHardbounces` | documented | destructive |
| `transactional_emails.delete_scheduled_email_by_id` | Delete scheduled emails by batchId or messageId | `DELETE api.brevo.com/v3/smtp/email/{{identifier}}` | documented | destructive |
| `transactional_emails.delete_smtp_blocked_contact_by_email` | Unblock or resubscribe a transactional contact | `DELETE api.brevo.com/v3/smtp/blockedContacts/{{email}}` | documented | destructive |
| `transactional_emails.delete_smtp_log_by_identifier` | Delete an SMTP transactional log | `DELETE api.brevo.com/v3/smtp/log/{{identifier}}` | documented | destructive |
| `transactional_emails.delete_smtp_template` | Delete an inactive email template | `DELETE api.brevo.com/v3/smtp/templates/{{templateId}}` | replayed_ok | destructive |
| `transactional_emails.get_aggregated_smtp_report` | Get your transactional email activity aggregated over a period of time | `GET api.brevo.com/v3/smtp/statistics/aggregatedReport` | replayed_ok |  |
| `transactional_emails.get_blocked_domains` | Get the list of blocked domains | `GET api.brevo.com/v3/smtp/blockedDomains` | replayed_ok |  |
| `transactional_emails.get_email_event_report` | Get all your transactional email activity (unaggregated events) | `GET api.brevo.com/v3/smtp/statistics/events` | replayed_ok |  |
| `transactional_emails.get_scheduled_email_by_id` | Fetch scheduled emails by batchId or messageId | `GET api.brevo.com/v3/smtp/emailStatus/{{identifier}}` | documented |  |
| `transactional_emails.get_smtp_report` | Get your transactional email activity aggregated per day | `GET api.brevo.com/v3/smtp/statistics/reports` | replayed_ok |  |
| `transactional_emails.get_smtp_template` | Returns the template information | `GET api.brevo.com/v3/smtp/templates/{{templateId}}` | replayed_ok |  |
| `transactional_emails.get_smtp_templates` | Get the list of email templates | `GET api.brevo.com/v3/smtp/templates` | replayed_ok |  |
| `transactional_emails.get_transac_blocked_contacts` | Get the list of blocked or unsubscribed transactional contacts | `GET api.brevo.com/v3/smtp/blockedContacts` | replayed_ok |  |
| `transactional_emails.get_transac_email_content` | Get the personalized content of a sent transactional email | `GET api.brevo.com/v3/smtp/emails/{{uuid}}` | documented |  |
| `transactional_emails.get_transac_emails_list` | Get the list of transactional emails on the basis of allowed filters | `GET api.brevo.com/v3/smtp/emails` | replayed_failed |  |
| `transactional_emails.post_preview_smtp_email_templates` | Generate the rendered preview of transactional template | `POST api.brevo.com/v3/smtp/template/preview` | documented |  |
| `transactional_emails.send_test_template` | Send a template to your test list | `POST api.brevo.com/v3/smtp/templates/{{templateId}}/sendTest` | documented | destructive |
| `transactional_emails.send_transac_email` | Send a transactional email | `POST api.brevo.com/v3/smtp/email` | documented | destructive |
| `transactional_emails.update_smtp_template` | Update an email template | `PUT api.brevo.com/v3/smtp/templates/{{templateId}}` | replayed_ok |  |

### transactional_sms

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `transactional_sms.get_sms_events` | Get all your SMS activity (unaggregated events) | `GET api.brevo.com/v3/transactionalSMS/statistics/events` | replayed_ok |  |
| `transactional_sms.get_transac_aggregated_sms_report` | Get your SMS activity aggregated over a period of time | `GET api.brevo.com/v3/transactionalSMS/statistics/aggregatedReport` | replayed_ok |  |
| `transactional_sms.get_transac_sms_report` | Get your SMS activity aggregated per day | `GET api.brevo.com/v3/transactionalSMS/statistics/reports` | replayed_ok |  |
| `transactional_sms.send_async_transactional_sms` | Send SMS message asynchronously to a mobile number | `POST api.brevo.com/v3/transactionalSMS/send` | documented | destructive |
| `transactional_sms.send_transac_sms` | Send SMS message to a mobile number | `POST api.brevo.com/v3/transactionalSMS/sms` | documented | destructive |

### transactional_whats_app

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `transactional_whats_app.get_whatsapp_event_report` | Get all your WhatsApp activity (unaggregated events) | `GET api.brevo.com/v3/whatsapp/statistics/events` | replayed_ok |  |
| `transactional_whats_app.send_whatsapp_message` | Send a WhatsApp message | `POST api.brevo.com/v3/whatsapp/sendMessage` | documented | destructive |

### user

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `user.create_custom_role` | Create a custom role | `POST api.brevo.com/v3/organization/roles` | documented | plan-gated |
| `user.delete_custom_role` | Delete a custom role | `DELETE api.brevo.com/v3/organization/roles/{{roleId}}` | documented | destructive plan-gated |
| `user.edit_user_permission` | Update permission for a user | `POST api.brevo.com/v3/organization/user/update/permissions` | documented |  |
| `user.get_custom_role` | Get a custom role | `GET api.brevo.com/v3/organization/roles/{{roleId}}` | documented | plan-gated |
| `user.get_custom_roles` | Get custom roles | `GET api.brevo.com/v3/organization/roles` | replayed_failed | plan-gated |
| `user.get_invited_users_list` | Get the list of all your users | `GET api.brevo.com/v3/organization/invited/users` | replayed_ok |  |
| `user.get_user_permission` | Check user permission | `GET api.brevo.com/v3/organization/user/{{email}}/permissions` | documented |  |
| `user.inviteuser` | Send invitation to user | `POST api.brevo.com/v3/organization/user/invitation/send` | documented | destructive |
| `user.put_revoke_user_permission` | Revoke user permission | `PUT api.brevo.com/v3/organization/user/invitation/revoke/{{email}}` | documented | destructive |
| `user.putresendcancelinvitation` | Resend / Cancel invitation | `PUT api.brevo.com/v3/organization/user/invitation/{{action}}/{{email}}` | documented | destructive |
| `user.update_custom_role` | Update a custom role | `PUT api.brevo.com/v3/organization/roles/{{roleId}}` | documented | plan-gated |

### wallet

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `wallet.get_wallet_pass_install_url` | Get a pass installation URL for a contact | `GET api.brevo.com/v3/wallet/passes/{{passId}}/installUrl/{{contactId}}` | documented |  |
| `wallet.redeem_wallet_pass` | Redeem a wallet pass | `POST api.brevo.com/v3/wallet/passes/{{installationId}}/redeem` | documented |  |

### webhooks

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `webhooks.create_webhook` | Create a webhook | `POST api.brevo.com/v3/webhooks` | replayed_ok |  |
| `webhooks.delete_webhook` | Delete a webhook | `DELETE api.brevo.com/v3/webhooks/{{webhookId}}` | replayed_ok | destructive |
| `webhooks.export_webhooks_history` | Export webhook event history as CSV file | `POST api.brevo.com/v3/webhooks/export` | documented | plan-gated |
| `webhooks.get_webhook` | Get a webhook details | `GET api.brevo.com/v3/webhooks/{{webhookId}}` | replayed_ok |  |
| `webhooks.get_webhooks` | Get all webhooks | `GET api.brevo.com/v3/webhooks` | replayed_ok |  |
| `webhooks.update_webhook` | Update a webhook | `PUT api.brevo.com/v3/webhooks/{{webhookId}}` | replayed_ok |  |

### whats_app_campaigns

| Action | Name | Request | Status | Flags |
|---|---|---|---|---|
| `whats_app_campaigns.create_whats_app_campaign` | Create and Send a WhatsApp campaign | `POST api.brevo.com/v3/whatsappCampaigns` | documented | destructive |
| `whats_app_campaigns.create_whats_app_template` | Create a WhatsApp template | `POST api.brevo.com/v3/whatsappCampaigns/template` | documented |  |
| `whats_app_campaigns.delete_whats_app_campaign` | Delete a WhatsApp campaign | `DELETE api.brevo.com/v3/whatsappCampaigns/{{campaignId}}` | documented | destructive |
| `whats_app_campaigns.get_whats_app_campaign` | Get a WhatsApp campaign | `GET api.brevo.com/v3/whatsappCampaigns/{{campaignId}}` | documented |  |
| `whats_app_campaigns.get_whats_app_campaigns` | Return all your created WhatsApp campaigns | `GET api.brevo.com/v3/whatsappCampaigns` | replayed_failed | plan-gated |
| `whats_app_campaigns.get_whats_app_config` | Get your WhatsApp API account information | `GET api.brevo.com/v3/whatsappCampaigns/config` | replayed_failed | plan-gated |
| `whats_app_campaigns.get_whats_app_templates` | Return all your created WhatsApp templates | `GET api.brevo.com/v3/whatsappCampaigns/template-list` | replayed_failed | plan-gated |
| `whats_app_campaigns.send_whats_app_template_approval` | Send your WhatsApp template for approval | `POST api.brevo.com/v3/whatsappCampaigns/template/approval/{{templateId}}` | documented | destructive |
| `whats_app_campaigns.update_whats_app_campaign` | Update a WhatsApp campaign | `PUT api.brevo.com/v3/whatsappCampaigns/{{campaignId}}` | documented |  |
