# Changelog

## v1.2.0 — Quality, Security & Verification Expansion
- Hardened HTTP response security headers (`Referrer-Policy`, `Permissions-Policy`, `Cross-Origin-Opener-Policy`).
- Eliminated `//` open-redirect risk in authentication and sibling-prefix path bypasses in file downloads.
- Replaced `innerHTML` filename rendering with DOM-safe `textContent` construction in `submission.js`.
- Added formula-safe CSV analytics export (`/reports/export/skill-analysis.csv`) using `sanitize_csv_cell`.
- Consolidated shared Python services, seed fixtures, route extractors, and Jinja2 UI macros.
- Expanded JSON diagnostic APIs and automated pytest regression coverage across all roles.
