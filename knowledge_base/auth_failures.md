# Auth Token Validation Failures

Symptoms: ERROR logs mentioning "auth token validation failed", service_name
auth-svc, isolated to one server or region.

Common root causes:
1. Expired or misconfigured signing key/certificate.
2. Clock drift between servers causing token expiry checks to fail.
3. Downstream identity provider outage.

Suggested remediation: verify signing key validity and server clock sync
before restarting the auth service.
