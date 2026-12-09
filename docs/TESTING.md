# Testing & Quality Assurance Guide

## Running Automated Checks

```bash
# 1. Offline AST syntax, policy, and security checks
python scripts/check_quality.py

# 2. In-memory Flask smoke verification
python scripts/verify_platform.py

# 3. Full pytest regression suite
pytest -v
```

## Suite Structure
- `tests/test_auth.py` — Login, logout, registration, locking, and token resets.
- `tests/test_rbac_matrix.py` — Anonymous redirects and 403 isolation across blueprints.
- `tests/test_e2e_workflows.py` — End-to-end candidate signup, submission, evaluation, and public certificate check.
- `tests/test_security_headers.py` & `tests/test_csv_security.py` — Header, redirect, path-containment, and formula-injection guards.
- `tests/test_api_endpoints.py` — JSON response schema and authorization coverage across APIs.
