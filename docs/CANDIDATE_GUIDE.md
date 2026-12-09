# Candidate Readiness & Portfolio Guide

## How to Earn Verified Badges & Certificates
1. Claim relevant technical skills under `/skills/candidate` with concise experience notes.
2. Complete published MCQ and descriptive assessments cleanly within the countdown window.
3. Submit real-world practical code via `/submissions/submit` with clean source files (`.py`, `.js`, `.sql`, `.zip`, `.md`, `.pdf`).
4. Track your readiness score (`0–100`) and verified ratio via `/candidates/api/readiness`.

## Candidate Portfolio Endpoints
- `GET /candidates/api/readiness` — Readiness index, tier, and skill verification ratio.
- `GET /attempts/api/my-history` — Timed assessment scores and pass outcomes.
- `GET /skills/<id>/api/details` — Skill passing threshold and benchmark verification stats.
- `GET /certificates/api/verify/<code>` — Shareable public proof of certification validity.

- Candidate track APIs and validators verified via automated pytest suite.
