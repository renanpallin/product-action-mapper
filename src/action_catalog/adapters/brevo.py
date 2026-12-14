from action_catalog.adapters.base import ProductAdapter

BREVO = ProductAdapter(
    name="brevo",
    api_base="https://api.brevo.com/v3",
    api_key_header="api-key",
    api_key_var="BREVO_API_KEY",
    spec_url="https://api.brevo.com/v3/swagger_definition_v3.yml",
    smoke_path="/account",
    app_url="https://app.brevo.com/",
    app_host="app.brevo.com",
    email_var="BREVO_EMAIL",
    password_var="BREVO_PASSWORD",
    totp_var="BREVO_TOTP_SECRET",
    capture_host_suffix="brevo.com",
    capture_ignore_hosts=(  # telemetry, not product actions
        "metrics.brevo.com",
        "fsrelay.brevo.com",
        "dt.brevo.com",
        "get.brevo.com",
        "ph.brevo.com",
    ),
    session_probe_url="https://sidebar-backend.brevo.com/sidebar/api/header/info",
    headless_safe=False,  # auth-diagnose step H: headless Chrome is rejected (decision 18)
    secret_patterns=(r"xkeysib-[0-9a-f]{20,}",),
    plan_gated_tags=("Master account",),
)
