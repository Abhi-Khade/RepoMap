# Security policy

RepoMap v0.9 is a local-only public beta. It is **not** designed to be exposed to public networks or used as a multi-user source-code server.

The server binds to 127.0.0.1 and limits preview access to indexed local paths and a per-session token. Source previews are rendered as text; HTML and SVG project files are not executed by the preview component. File access and resource limits are best-effort safeguards, not a formal security audit.

If you find a vulnerability, please avoid posting a working exploit or private repository contents publicly. Contact the maintainer through the GitHub profile linked to this repository to arrange responsible disclosure. Do not include passwords, tokens, or private files in reports.
