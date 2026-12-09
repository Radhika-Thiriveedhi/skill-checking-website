# SkillProof — Practical Developer Skill Verification Platform

SkillProof enables engineering organizations to assess, review, verify, and certify real-world coding skills through structured MCQ + descriptive assessments, practical project uploads, standardized rubric evaluations, PDF certificates, and public credential verification codes.

## Key Capabilities
- **Four Role Workspaces**: Candidate, Evaluator, Organization Admin, and Super Admin dashboards with strict RBAC guards.
- **Timed Assessments & Question Bank**: Auto-scored MCQs and evaluator-reviewed descriptive design questions with countdown auto-submit.
- **Practical Project Submissions & Rubric Reviews**: Versioned artifact uploads, 100-point preset rubrics, and automatic skill verification badges (`Foundational` through `Expert`).
- **Verification & Reporting**: Verifiable PDF credentials (`ReportLab`), public `/certificates/api/verify/<code>` checks, and formula-safe CSV analytics exports.
- **Security Hardened**: Strict `realpath` upload containment, safe redirect guards, DOM XSS-free upload previews, and HTTP security headers.

## Quick Start

```bash
pip install -r requirements.txt
python run.py
```

## Verification & Quality Gates

```bash
python scripts/check_quality.py
python scripts/verify_platform.py
pytest -v
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/API_REFERENCE.md](docs/API_REFERENCE.md), and [docs/SECURITY.md](docs/SECURITY.md) for detailed technical guides.

## Default Seeded Demo Accounts (Local Development)
- Super Admin: `admin@skillproof.io` / `Admin@123`
- Organization Admin: `meera.nair@kaverisystems.in` / `OrgAdmin@123`
- Evaluator: `arjun.menon@kaverisystems.in` / `Evaluator@123`
- Candidate: `rohan.deshmukh@example.com` / `Candidate@123`
