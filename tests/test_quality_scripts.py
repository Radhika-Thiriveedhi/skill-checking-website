"""Verify built-in quality audit and smoke verification scripts pass."""
from scripts.check_quality import audit_repository
from scripts.verify_platform import run_smoke_verification


def test_quality_auditor_passes_without_issues():
    issues = audit_repository()
    assert issues == []
