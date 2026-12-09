# SkillProof Architecture

## Layered Design

1. **Application Factory (`app/__init__.py`)**: Initializes SQLAlchemy, Flask-Login, CSRFProtect, template filters, seed bootstrap, error pages, and security response headers.
2. **Blueprints (`app/routes/`)**: 19 modular blueprints grouped by capability (`auth`, `dashboard`, `skills`, `assessments`, `questions`, `attempts`, `tasks`, `submissions`, `evaluations`, `verification`, `certificates`, `organizations`, `candidates`, `evaluators`, `profile`, `assignments`, `notifications`, `feedback`, `reports`, `admin`).
3. **Domain Services (`app/services/`)**: Encapsulate database mutations, scoring invariants, PDF report generation (`ReportLab`), certificate generation, and audit logging.
4. **Shared UI Partials (`app/templates/partials/`)**: Reusable `_flash_banners.html`, `_form_macros.html`, and `_ui_macros.html` components eliminate HTML duplication.
5. **Models (`app/models/`)**: Normalized SQLite/SQLAlchemy entities covering users, organizations, skills, assessments, questions, attempts, practical tasks, submissions, rubric evaluations, verifications, certificates, and audit logs.
