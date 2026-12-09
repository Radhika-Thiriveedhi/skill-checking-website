# SkillProof – Practical Skill Verification Platform

SkillProof is a full-stack practical skill evaluation and credentialing web application built with **Python, Flask, SQLite, SQLAlchemy, Bootstrap 5, and ReportLab**. Rather than relying purely on resumes or unverified claims, candidates complete timed technical assessments, upload real project deliverables, receive structured rubric evaluations from domain reviewers, and earn verifiable skill certificates.

## Core Capabilities

- **4 Dedicated User Roles**:
  - **Candidate**: Build skill portfolios, declare technical/soft skills, upload resumes, complete timed assessments, submit versioned practical projects, and download verified PDF certificates.
  - **Evaluator**: Author objective and descriptive assessments, publish practical coding challenges, review submissions using 100-point customizable rubrics, give feedback, and issue verified skill badges.
  - **Organization Admin**: Manage organization rosters, assign assessments to candidates, review verification records, and export cohort reports.
  - **Super Admin**: Govern organizations, manage user roles and status, inspect submissions, and audit system activity logs.
- **Humanized Editorial Design**: Warm alabaster, forest pine, burnt terracotta, and charcoal stone aesthetic — crafted without generic blue templates.
- **Live Online Assessment Engine**: Question-by-question navigation, countdown timer, background answer auto-save, instant objective MCQ scoring, and evaluator descriptive grading.
- **Practical Project Submissions**: File upload validation (`.py`, `.js`, `.sql`, `.zip`, `.pdf`, `.md`), GitHub links, version tracking, and download security.
- **Public Credential Verification & PDF Exports**: Instant certificate lookup (`/certificates/verify`) and ReportLab PDF generation for certificates, candidate dossiers, and assessment reports.

## Quick Start

```bash
cd SkillProof
pip install -r requirements.txt
python migrations/manage_migrations.py
python run.py
```

Visit `http://127.0.0.1:5000` and use the instant demo login cards on `/auth/login` to explore all four roles:
- Candidate: `rohan.deshmukh@example.com` / `Candidate@123`
- Evaluator: `arjun.menon@kaverisystems.in` / `Evaluator@123`
- Org Admin: `meera.nair@kaverisystems.in` / `OrgAdmin@123`
- Super Admin: `admin@skillproof.io` / `Admin@123`

## Running Tests

```bash
pytest -v
```
