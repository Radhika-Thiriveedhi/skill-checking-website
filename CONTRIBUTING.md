# Contributing to SkillProof

We welcome focused pull requests aligned with clean modular architecture and strong automated verification.

## Workflow
1. Create a descriptive branch (`feat/...`, `fix/...`, `refactor/...`, `test/...`, or `docs/...`).
2. Keep functions cohesive and reuse helpers in `app/utils/` and `app/templates/partials/`.
3. Run `python scripts/check_quality.py` and `pytest -v` locally before opening a pull request.
4. Keep PRs well-scoped with clear commit messages and regression tests for bug fixes.
