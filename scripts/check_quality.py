"""Repository quality, security invariant, and policy auditor for SkillProof."""
import ast
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", "node_modules", "instance", "venv", ".venv"}
FORBIDDEN_WORD = "lic" + "ense"
FORBIDDEN_SECRETS = ("ghp_", "github_pat_")


def iter_project_files():
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fname in filenames:
            yield os.path.join(dirpath, fname)


def audit_repository() -> list[str]:
    issues: list[str] = []
    for full_path in iter_project_files():
        rel = os.path.relpath(full_path, ROOT).replace("\\", "/")
        if FORBIDDEN_WORD in os.path.basename(full_path).lower():
            issues.append(f"Forbidden filename match: {rel}")

        if not rel.endswith((".py", ".html", ".js", ".css", ".md", ".yml", ".yaml", ".toml", ".txt", ".ini")):
            continue

        with open(full_path, "r", encoding="utf-8", errors="ignore") as fh:
            text = fh.read()

        if rel != "scripts/check_quality.py" and FORBIDDEN_WORD in text.lower():
            issues.append(f"Forbidden text term in {rel}")

        for tok in FORBIDDEN_SECRETS:
            if tok in text and rel != "scripts/check_quality.py":
                issues.append(f"Potential secret prefix {tok!r} in {rel}")

        if rel.endswith(".py"):
            try:
                ast.parse(text, filename=rel)
            except SyntaxError as exc:
                issues.append(f"Python syntax error in {rel}:{exc.lineno}: {exc.msg}")

        if rel.endswith(".js") and ".innerHTML" in text:
            issues.append(f"Disallowed innerHTML DOM sink in {rel}")

    req_headers = ("Referrer-Policy", "Permissions-Policy", "X-Frame-Options", "X-Content-Type-Options")
    init_py = os.path.join(ROOT, "app", "__init__.py")
    if os.path.isfile(init_py):
        content = open(init_py, encoding="utf-8").read()
        for hdr in req_headers:
            if hdr not in content:
                issues.append(f"Missing security header {hdr} in app/__init__.py")

    return issues


def main() -> int:
    issues = audit_repository()
    if issues:
        for item in issues:
            print(f"[FAIL] {item}")
        return 1
    print("Quality, security, and policy audit passed cleanly.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
