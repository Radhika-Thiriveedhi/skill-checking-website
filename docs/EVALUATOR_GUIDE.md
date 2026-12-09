# Evaluator Rubric & Calibration Guide

## Grading Workflow
1. Open the pending queue at `/evaluations/queue` and inspect submitted repositories or attached files.
2. Score each preset criterion strictly within its configured maximum marks (`Code Correctness`, `Problem Solving`, `Code Quality`, `Error Handling`, `Documentation`).
3. Verify threshold cutoffs before issuing skill badges (`Expert >= 90%`, `Proficient >= 80%`, `Practitioner >= 70%`).
4. Choose `needs_improvement` for actionable revisions without granting premature verification badges.

## Telemetry Endpoints for Reviewers
- `GET /evaluations/api/summary` — Decision distribution (`approved`, `needs_improvement`, `rejected`) and reviewer average percentage.
- `GET /evaluations/api/rubric-presets` — Active 100-point rubric presets per track.
- `GET /assessments/<id>/api/stats` — Pass-rate diagnostics for authored assessments.

- All telemetry additions verified with pytest regression tests.
