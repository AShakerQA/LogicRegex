# Security

LogicRegex is in development. There is no published or supported release yet.

## Report a concern

Use the repository's **Security** tab to report privately if GitHub offers that option. If unavailable, ask the maintainer for a private channel in a public issue with no sensitive details. Never post real patterns, filenames, callback URLs, credentials, raw logs or a working exploit in a public issue.

Share the affected commit or package, host and SDK versions, the impact, and a minimal synthetic reproduction privately. If a credential was exposed, revoke it through its issuer and keep the value out of the report.

## Trust boundary

Matching shares resources with other workflows. Use only reviewed, trusted patterns and configuration. An untrusted filename may still trigger expensive matching. Enforce finite limits and sanitized failures. A regex timeout cannot make an arbitrary pattern safe to accept from a request.

The connector should never need a storage key, SFTP credential or internet access for matching. Host run history can capture action inputs and outputs independently of connector logging. Review the host's secure input and output settings before using sensitive metadata.
