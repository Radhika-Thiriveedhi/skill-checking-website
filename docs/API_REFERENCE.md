# SkillProof JSON & Export Endpoints

## Public & Diagnostic Endpoints
- `GET /health` — Application readiness status payload (`{"status": "ok"}`).
- `GET /api/overview` — Platform skill, organization, assessment, and verification counts.
- `GET /skills/api/catalog` & `GET /skills/api/categories` — Active skill directory.
- `GET /organizations/api/list` & `GET /organizations/<id>/api/stats` — Organization metrics.
- `GET /certificates/api/verify/<code>` — Public credential lookup and validity check.

## Authenticated & Role-Protected APIs
- `GET /dashboard/api/summary` — Current user role and entity totals.
- `GET /notifications/api/unread-count` — Unread and total user notifications.
- `GET /feedback/api/summary` — Received, unread, read, and sent message counts.
- `GET /tasks/api/catalog` — Active practical project challenges.
- `GET /assessments/api/list` — Role-scoped assessment list.
- `GET /candidates/api/list` — Evaluator/Admin candidate directory.
- `GET /assignments/api/summary` — Staff-only assignment status breakdown.
- `GET /evaluations/api/rubric-presets` — Standardized 100-point rubric presets.
- `GET /verification/api/summary` — Tier breakdown and active verifications.
- `GET /admin/api/overview` — Super Admin governance counts.
- `GET /reports/export/skill-analysis.csv` — Formula-sanitized staff CSV export.
