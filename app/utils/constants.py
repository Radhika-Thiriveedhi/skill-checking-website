"""Platform-wide constants, roles, rubric presets, and file allowlists."""

ROLE_CANDIDATE = "candidate"
ROLE_EVALUATOR = "evaluator"
ROLE_ORG_ADMIN = "org_admin"
ROLE_SUPER_ADMIN = "super_admin"

VALID_ROLES = [
    ROLE_CANDIDATE,
    ROLE_EVALUATOR,
    ROLE_ORG_ADMIN,
    ROLE_SUPER_ADMIN,
]

ROLE_LABELS = {
    ROLE_CANDIDATE: "Candidate",
    ROLE_EVALUATOR: "Evaluator",
    ROLE_ORG_ADMIN: "Organization Admin",
    ROLE_SUPER_ADMIN: "Super Admin",
}

DIFFICULTY_LEVELS = ["Beginner", "Intermediate", "Advanced"]
SKILL_RATINGS = ["Beginner", "Intermediate", "Advanced", "Expert"]
VERIFICATION_LEVELS = ["Foundational", "Practitioner", "Proficient", "Expert"]

SUBMISSION_STATUSES = [
    "submitted",
    "under_review",
    "approved",
    "needs_improvement",
    "rejected",
]

EVALUATION_DECISIONS = [
    ("approved", "Approve & Verify Skill"),
    ("needs_improvement", "Request Improvements"),
    ("rejected", "Reject Submission"),
]

ALLOWED_RESUME_EXTENSIONS = {"pdf", "doc", "docx"}
ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}
ALLOWED_SUBMISSION_EXTENSIONS = {
    "py", "js", "ts", "html", "css", "sql", "java", "c", "cpp", "go", "rs",
    "json", "md", "txt", "zip", "tar", "gz", "pdf", "csv", "yml", "yaml",
}

RUBRIC_PRESETS = {
    "python": [
        {"name": "Code Correctness", "max_marks": 30},
        {"name": "Problem Solving", "max_marks": 25},
        {"name": "Code Quality", "max_marks": 20},
        {"name": "Error Handling", "max_marks": 15},
        {"name": "Documentation", "max_marks": 10},
    ],
    "sql": [
        {"name": "Query Accuracy & Joins", "max_marks": 30},
        {"name": "Schema Normalization", "max_marks": 25},
        {"name": "Indexing & Performance", "max_marks": 20},
        {"name": "Edge-Case Data Safety", "max_marks": 15},
        {"name": "SQL Readability", "max_marks": 10},
    ],
    "frontend": [
        {"name": "Semantic HTML & Accessibility", "max_marks": 25},
        {"name": "Visual Craft & Responsiveness", "max_marks": 25},
        {"name": "JavaScript State & Interactivity", "max_marks": 25},
        {"name": "Cross-Browser Polish", "max_marks": 15},
        {"name": "Documentation", "max_marks": 10},
    ],
    "communication": [
        {"name": "Clarity & Structure", "max_marks": 30},
        {"name": "Technical Accuracy", "max_marks": 25},
        {"name": "Audience Empathy", "max_marks": 20},
        {"name": "Actionable Examples", "max_marks": 15},
        {"name": "Conciseness", "max_marks": 10},
    ],
    "default": [
        {"name": "Technical Correctness", "max_marks": 30},
        {"name": "Architecture & Problem Solving", "max_marks": 25},
        {"name": "Code & Output Quality", "max_marks": 20},
        {"name": "Reliability & Edge Cases", "max_marks": 15},
        {"name": "Documentation & Clarity", "max_marks": 10},
    ],
}
