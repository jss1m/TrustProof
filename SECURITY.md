# Security Policy

## Project status

TrustProof is a defensive cybersecurity research prototype. It is not production ready and does not claim a formal vulnerability disclosure program or support service.

## Reporting a security issue

Use this repository's GitHub **Report a vulnerability** option to submit a private security report when private vulnerability reporting is available. Include the affected version or commit, impact, reproduction steps using synthetic data, and any suggested mitigation.

Do not disclose credentials, private keys, customer information, real incident data, tenant identifiers, or sensitive exploit details in a public GitHub issue. If private reporting is unavailable, open a public issue containing only a non-sensitive request for the maintainers to establish a private reporting channel; do not include the vulnerability details.

No dedicated security email is published for this prototype.

## Supported scope

The current codebase is a local MVP using Mock Entra, SQLite, and demo bearer-token authentication. Live Microsoft Graph access, production identity integrations, enterprise OIDC, tenant isolation, and production remediation are not implemented.

Security simulations must remain authorized, defensive, local, and synthetic. Reports involving unauthorized access, real credentials, or real customer/incident data are outside the intended use of this repository.

