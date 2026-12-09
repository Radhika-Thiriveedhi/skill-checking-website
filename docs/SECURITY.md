# Security Hardening & Threat Mitigations

- **Response Headers (`app/__init__.py`)**: Sets `X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy`, and `Cross-Origin-Opener-Policy: same-origin` on every response.
- **Open Redirect Prevention (`app/routes/auth_routes.py`)**: Rejects URLs with schemes, network locations (`//evil.example.com`), or backslashes before honoring `?next=`.
- **Path Traversal Guard (`app/utils/file_handler.py`)**: `resolve_safe_path` resolves real paths and enforces strict `realpath + os.sep` containment inside the configured upload root.
- **DOM XSS Mitigation (`app/static/js/submission.js`)**: File previews are built with `document.createElement` and `textContent` rather than `innerHTML`.
- **CSV Formula Neutralization (`app/utils/validators.py`)**: `sanitize_csv_cell` escapes leading `=`, `+`, `-`, `@`, `\t`, and `\r` characters across exported spreadsheets.
- **Role-Based Access Control (`app/utils/decorators.py`, `permissions.py`)**: Enforces `@role_required` and ownership predicates across evaluation, download, verification, and governance endpoints.
