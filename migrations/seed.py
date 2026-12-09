"""Realistic domain seed dataset for SkillProof demo and local evaluation."""

import json
from datetime import timedelta
from extensions import db
from app.models.activity_log import ActivityLog
from app.models.assessment import Assessment
from app.models.assessment_assignment import AssessmentAssignment
from app.models.assessment_attempt import AssessmentAttempt
from app.models.assessment_option import AssessmentOption
from app.models.assessment_question import AssessmentQuestion
from app.models.assessment_section import AssessmentSection
from app.models.candidate_answer import CandidateAnswer
from app.models.candidate_profile import CandidateProfile
from app.models.candidate_skill import CandidateSkill
from app.models.certificate import Certificate
from app.models.evaluation import Evaluation
from app.models.evaluation_criteria import EvaluationCriteria
from app.models.evaluator_profile import EvaluatorProfile
from app.models.feedback import Feedback
from app.models.notification import Notification
from app.models.organization import Organization
from app.models.organization_member import OrganizationMember
from app.models.practical_task import PracticalTask
from app.models.project_submission import ProjectSubmission
from app.models.skill import Skill
from app.models.skill_category import SkillCategory
from app.models.skill_verification import SkillVerification
from app.models.user import User
from app.utils.constants import RUBRIC_PRESETS
from app.utils.date_helpers import utc_now


def seed_demo_data() -> None:
    """Populate initial organizations, users, skills, assessments, and evaluations if DB is empty."""
    if User.query.first() is not None:
        return

    now = utc_now()

    # 1. Users across all 4 roles
    super_admin = User(
        full_name="Kavitha Rao",
        username="kavitha_admin",
        email="admin@skillproof.io",
        role="super_admin",
    )
    super_admin.set_password("Admin@123")

    org_admin = User(
        full_name="Meera Nair",
        username="meera_nair",
        email="meera.nair@kaverisystems.in",
        role="org_admin",
    )
    org_admin.set_password("OrgAdmin@123")

    eval_python = User(
        full_name="Arjun Menon",
        username="arjun_menon",
        email="arjun.menon@kaverisystems.in",
        role="evaluator",
    )
    eval_python.set_password("Evaluator@123")

    eval_sql = User(
        full_name="Clara Osei",
        username="clara_osei",
        email="clara.osei@northstarlabs.co",
        role="evaluator",
    )
    eval_sql.set_password("Evaluator@123")

    cand_rohan = User(
        full_name="Rohan Deshmukh",
        username="rohan_deshmukh",
        email="rohan.deshmukh@example.com",
        role="candidate",
    )
    cand_rohan.set_password("Candidate@123")

    cand_ananya = User(
        full_name="Ananya Iyer",
        username="ananya_iyer",
        email="ananya.iyer@example.com",
        role="candidate",
    )
    cand_ananya.set_password("Candidate@123")

    cand_dev = User(
        full_name="Dev Kulkarni",
        username="dev_kulkarni",
        email="dev.kulkarni@example.com",
        role="candidate",
    )
    cand_dev.set_password("Candidate@123")

    db.session.add_all([super_admin, org_admin, eval_python, eval_sql, cand_rohan, cand_ananya, cand_dev])
    db.session.flush()

    # 2. Organizations & Members
    org_kaveri = Organization(
        name="Kaveri Systems",
        slug="kaveri-systems",
        industry="Distributed Backend & Cloud Platforms",
        location="Bengaluru, India",
        website="https://kaverisystems.example.com",
        contact_email="talent@kaverisystems.in",
        description="Engineering product studio evaluating practical architecture, code reliability, and clean APIs.",
        created_by=org_admin.id,
        is_verified=True,
    )
    org_northstar = Organization(
        name="Northstar Craft Labs",
        slug="northstar-craft-labs",
        industry="Data Engineering & Applied Analytics",
        location="Toronto, Canada",
        website="https://northstarlabs.example.com",
        contact_email="guild@northstarlabs.co",
        description="Applied data consultancy verifying SQL performance tuning, schema craft, and technical writing.",
        created_by=super_admin.id,
        is_verified=True,
    )
    db.session.add_all([org_kaveri, org_northstar])
    db.session.flush()

    db.session.add_all([
        OrganizationMember(organization_id=org_kaveri.id, user_id=org_admin.id, member_role="admin"),
        OrganizationMember(organization_id=org_kaveri.id, user_id=eval_python.id, member_role="evaluator"),
        OrganizationMember(organization_id=org_kaveri.id, user_id=cand_rohan.id, member_role="candidate"),
        OrganizationMember(organization_id=org_northstar.id, user_id=eval_sql.id, member_role="evaluator"),
        OrganizationMember(organization_id=org_northstar.id, user_id=cand_ananya.id, member_role="candidate"),
    ])

    # 3. Profiles
    db.session.add_all([
        CandidateProfile(
            user_id=cand_rohan.id,
            headline="Backend Python & Flask Developer · Clean APIs & Resilient Queues",
            bio="Focused on maintainable Python services, SQLite/PostgreSQL schema design, and deterministic test suites.",
            location="Pune, India",
            education="B.Tech Computer Science, COEP Technological University",
            experience_years=2.5,
            experience_summary="Built internal inventory APIs, automated ETL scripts, and Flask web tooling.",
            github_url="https://github.com/rohan-deshmukh-dev",
            linkedin_url="https://linkedin.com/in/rohan-deshmukh",
            availability_status="Open to Verification & Roles",
            is_public=True,
        ),
        CandidateProfile(
            user_id=cand_ananya.id,
            headline="Data & SQL Engineer · Query Tuning & Analytics Pipelines",
            bio="Passionate about normalized relational schemas, indexing strategies, and clean Python data pipelines.",
            location="Chennai, India",
            education="M.Sc Data Science, Chennai Mathematical Institute",
            experience_years=3.0,
            experience_summary="Optimized reporting SQL latency by 65% across multi-tenant financial ledgers.",
            github_url="https://github.com/ananya-iyer-data",
            availability_status="Actively Interviewing",
            is_public=True,
        ),
        CandidateProfile(
            user_id=cand_dev.id,
            headline="Full-Stack Craftsperson · JavaScript, Accessibility & Flask",
            bio="Builds responsive, human-centered web interfaces with semantic HTML and clean backend endpoints.",
            location="Hyderabad, India",
            education="B.E. Information Technology",
            experience_years=1.5,
            experience_summary="Shipped accessible dashboard prototypes and REST integrations.",
            github_url="https://github.com/dev-kulkarni-ui",
            availability_status="Open to Verification & Roles",
            is_public=True,
        ),
        EvaluatorProfile(
            user_id=eval_python.id,
            title="Principal Backend Architect",
            specialty="Python, Flask, API Resilience & Testing",
            years_experience=9,
            organization_id=org_kaveri.id,
            credentials_summary="Led production Python platform teams; reviewed 240+ practical engineering submissions.",
            bio="Evaluates code for clarity under failure, thoughtful boundary handling, and readable abstractions.",
        ),
        EvaluatorProfile(
            user_id=eval_sql.id,
            title="Staff Data Systems Engineer",
            specialty="SQL Optimization, Relational Modeling & Analytics",
            years_experience=8,
            organization_id=org_northstar.id,
            credentials_summary="Specializes in high-throughput query planning and practical database engineering.",
            bio="Believes real SQL mastery shows in edge-case safety, clean indexing, and readable CTEs.",
        ),
    ])

    # 4. Skill Categories & Skills
    cat_backend = SkillCategory(name="Backend Engineering", slug="backend-engineering", icon="bi-terminal", color_token="pine")
    cat_data = SkillCategory(name="Data & Databases", slug="data-databases", icon="bi-database", color_token="terracotta")
    cat_frontend = SkillCategory(name="Frontend & UI Craft", slug="frontend-ui-craft", icon="bi-layout-text-window", color_token="ochre")
    cat_tooling = SkillCategory(name="DevOps & Collaboration", slug="devops-collaboration", icon="bi-git", color_token="charcoal")
    db.session.add_all([cat_backend, cat_data, cat_frontend, cat_tooling])
    db.session.flush()

    sk_python = Skill(category_id=cat_backend.id, name="Python", slug="python", difficulty_level="Intermediate", passing_score_threshold=70, description="Idiomatic Python 3, error handling, modular design, and testing.")
    sk_flask = Skill(category_id=cat_backend.id, name="Flask", slug="flask", difficulty_level="Intermediate", passing_score_threshold=70, description="Blueprints, SQLAlchemy ORM, session security, and REST endpoints.")
    sk_sql = Skill(category_id=cat_data.id, name="SQL & Query Design", slug="sql-query-design", difficulty_level="Intermediate", passing_score_threshold=70, description="Normalization, window functions, joins, and query optimization.")
    sk_js = Skill(category_id=cat_frontend.id, name="JavaScript & DOM", slug="javascript-dom", difficulty_level="Intermediate", passing_score_threshold=70, description="ES6+ state management, async fetch workflows, and accessibility.")
    sk_git = Skill(category_id=cat_tooling.id, name="Git & Code Review", slug="git-code-review", difficulty_level="Beginner", passing_score_threshold=65, description="Branching workflows, clear commits, and constructive code review.")
    db.session.add_all([sk_python, sk_flask, sk_sql, sk_js, sk_git])
    db.session.flush()

    db.session.add_all([
        CandidateSkill(candidate_id=cand_rohan.id, skill_id=sk_python.id, self_rating="Advanced", years_used=2.5, evidence_note="Production Flask APIs and pytest automation", is_verified=True, verified_level="Proficient"),
        CandidateSkill(candidate_id=cand_rohan.id, skill_id=sk_flask.id, self_rating="Intermediate", years_used=2.0, evidence_note="Blueprint modularization & SQLite services"),
        CandidateSkill(candidate_id=cand_rohan.id, skill_id=sk_sql.id, self_rating="Intermediate", years_used=2.0, evidence_note="Reporting queries and schema migrations"),
        CandidateSkill(candidate_id=cand_rohan.id, skill_id=sk_git.id, self_rating="Advanced", years_used=2.5, evidence_note="PR workflows and rebasing"),
        CandidateSkill(candidate_id=cand_ananya.id, skill_id=sk_sql.id, self_rating="Expert", years_used=3.0, evidence_note="Multi-tenant ledger tuning", is_verified=True, verified_level="Expert"),
        CandidateSkill(candidate_id=cand_ananya.id, skill_id=sk_python.id, self_rating="Intermediate", years_used=2.0, evidence_note="Data validation pipelines"),
        CandidateSkill(candidate_id=cand_dev.id, skill_id=sk_js.id, self_rating="Advanced", years_used=1.5, evidence_note="Interactive accessible widgets"),
    ])

    # 5. Assessments & Questions
    ass_python = Assessment(
        title="Practical Python & Defensive Engineering",
        slug="practical-python-defensive-engineering",
        description="Evaluates core Python fluency, exception handling, data structures, and clean modular problem solving.",
        instructions="Answer all 4 questions within 25 minutes. Objective MCQs are graded instantly; descriptive design answers are reviewed by an evaluator.",
        organization_id=org_kaveri.id,
        skill_id=sk_python.id,
        created_by=eval_python.id,
        difficulty="Intermediate",
        duration_minutes=25,
        total_marks=40,
        passing_marks=26,
        is_published=True,
    )
    ass_sql = Assessment(
        title="Relational SQL Modeling & Window Analytics",
        slug="relational-sql-modeling-window-analytics",
        description="Covers relational joins, aggregation traps, indexing selectivity, and analytical window functions.",
        instructions="Read SQL snippets carefully and select the safest, most performant option.",
        organization_id=org_northstar.id,
        skill_id=sk_sql.id,
        created_by=eval_sql.id,
        difficulty="Intermediate",
        duration_minutes=20,
        total_marks=30,
        passing_marks=20,
        is_published=True,
    )
    ass_flask = Assessment(
        title="Flask Web Architecture & Security Fundamentals",
        slug="flask-web-architecture-security",
        description="Tests application factory patterns, SQLAlchemy session boundaries, CSRF safety, and file upload hardening.",
        instructions="Complete all questions cleanly without external reference.",
        organization_id=org_kaveri.id,
        skill_id=sk_flask.id,
        created_by=eval_python.id,
        difficulty="Intermediate",
        duration_minutes=20,
        total_marks=30,
        passing_marks=20,
        is_published=True,
    )
    db.session.add_all([ass_python, ass_sql, ass_flask])
    db.session.flush()

    sec_py1 = AssessmentSection(assessment_id=ass_python.id, title="Core Language & Reliability", order_index=1)
    sec_py2 = AssessmentSection(assessment_id=ass_python.id, title="Applied Architecture", order_index=2)
    db.session.add_all([sec_py1, sec_py2])
    db.session.flush()

    # Python Questions
    q1 = AssessmentQuestion(
        assessment_id=ass_python.id,
        section_id=sec_py1.id,
        skill_id=sk_python.id,
        question_type="mcq",
        prompt="Why should mutable objects like [] or {} never be used as default function parameter values in Python?",
        code_context="def append_item(val, target=[]):\n    target.append(val)\n    return target",
        marks=10,
        order_index=1,
        explanation="Default argument expressions are evaluated once at function definition time, so all calls share the same list instance.",
    )
    q2 = AssessmentQuestion(
        assessment_id=ass_python.id,
        section_id=sec_py1.id,
        skill_id=sk_python.id,
        question_type="mcq",
        prompt="Which standard library pattern guarantees deterministic file handle cleanup even if an exception occurs inside the block?",
        marks=10,
        order_index=2,
        explanation="The `with` context manager invokes `__exit__` reliably on both normal completion and exceptions.",
    )
    q3 = AssessmentQuestion(
        assessment_id=ass_python.id,
        section_id=sec_py1.id,
        skill_id=sk_python.id,
        question_type="mcq",
        prompt="When building a retry wrapper around an external API call, which strategy prevents synchronized retry storms?",
        marks=10,
        order_index=3,
        explanation="Exponential backoff with random jitter spreads client retries across time.",
    )
    q4 = AssessmentQuestion(
        assessment_id=ass_python.id,
        section_id=sec_py2.id,
        skill_id=sk_python.id,
        question_type="descriptive",
        prompt="Describe how you would structure error handling and idempotency for a Python webhook worker processing payment events.",
        marks=10,
        order_index=4,
        expected_keywords="idempotency key, retry, dead-letter, logging, database transaction",
        explanation="Look for unique event ID deduplication, transactional boundaries, bounded retries, and structured logging.",
    )
    db.session.add_all([q1, q2, q3, q4])
    db.session.flush()

    db.session.add_all([
        AssessmentOption(question_id=q1.id, option_label="A", option_text="The default list is created once at function definition and shared across calls.", is_correct=True, order_index=1),
        AssessmentOption(question_id=q1.id, option_label="B", option_text="Python throws a SyntaxError in strict mode.", is_correct=False, order_index=2),
        AssessmentOption(question_id=q1.id, option_label="C", option_text="Mutable defaults automatically convert into tuples.", is_correct=False, order_index=3),
        AssessmentOption(question_id=q1.id, option_label="D", option_text="It prevents garbage collection of local variables.", is_correct=False, order_index=4),

        AssessmentOption(question_id=q2.id, option_label="A", option_text="Using a global file reference inside a loop", is_correct=False, order_index=1),
        AssessmentOption(question_id=q2.id, option_label="B", option_text="Opening the file via a `with open(...) as f:` context manager", is_correct=True, order_index=2),
        AssessmentOption(question_id=q2.id, option_label="C", option_text="Relying on `__del__` during interpreter shutdown", is_correct=False, order_index=3),
        AssessmentOption(question_id=q2.id, option_label="D", option_text="Using `os.fork()` before reading", is_correct=False, order_index=4),

        AssessmentOption(question_id=q3.id, option_label="A", option_text="Tight `while True` loop with zero sleep", is_correct=False, order_index=1),
        AssessmentOption(question_id=q3.id, option_label="B", option_text="Fixed 1-second sleep on every worker simultaneously", is_correct=False, order_index=2),
        AssessmentOption(question_id=q3.id, option_label="C", option_text="Exponential backoff combined with randomized jitter and a max retry cap", is_correct=True, order_index=3),
        AssessmentOption(question_id=q3.id, option_label="D", option_text="Silently swallowing HTTP 5xx exceptions", is_correct=False, order_index=4),
    ])

    # SQL Questions
    sq1 = AssessmentQuestion(
        assessment_id=ass_sql.id,
        skill_id=sk_sql.id,
        question_type="mcq",
        prompt="Which window function ranks tied rows without leaving gaps in subsequent rank numbers?",
        marks=15,
        order_index=1,
    )
    sq2 = AssessmentQuestion(
        assessment_id=ass_sql.id,
        skill_id=sk_sql.id,
        question_type="mcq",
        prompt="Why can filtering on a right-table column in the WHERE clause turn a LEFT JOIN into an effective INNER JOIN?",
        marks=15,
        order_index=2,
    )
    db.session.add_all([sq1, sq2])
    db.session.flush()
    db.session.add_all([
        AssessmentOption(question_id=sq1.id, option_label="A", option_text="ROW_NUMBER()", is_correct=False, order_index=1),
        AssessmentOption(question_id=sq1.id, option_label="B", option_text="DENSE_RANK()", is_correct=True, order_index=2),
        AssessmentOption(question_id=sq1.id, option_label="C", option_text="RANK()", is_correct=False, order_index=3),
        AssessmentOption(question_id=sq1.id, option_label="D", option_text="NTILE(4)", is_correct=False, order_index=4),

        AssessmentOption(question_id=sq2.id, option_label="A", option_text="WHERE predicates reject rows where the right-table columns are NULL", is_correct=True, order_index=1),
        AssessmentOption(question_id=sq2.id, option_label="B", option_text="LEFT JOIN automatically drops duplicate indexes", is_correct=False, order_index=2),
        AssessmentOption(question_id=sq2.id, option_label="C", option_text="SQL engines treat WHERE and ON identically for outer joins", is_correct=False, order_index=3),
    ])

    # Flask Questions
    fq1 = AssessmentQuestion(
        assessment_id=ass_flask.id,
        skill_id=sk_flask.id,
        question_type="mcq",
        prompt="Which Werkzeug helper sanitizes user-supplied filenames before saving uploads to disk?",
        marks=15,
        order_index=1,
    )
    fq2 = AssessmentQuestion(
        assessment_id=ass_flask.id,
        skill_id=sk_flask.id,
        question_type="mcq",
        prompt="What is the key advantage of the Flask Application Factory (`create_app()`) pattern?",
        marks=15,
        order_index=2,
    )
    db.session.add_all([fq1, fq2])
    db.session.flush()
    db.session.add_all([
        AssessmentOption(question_id=fq1.id, option_label="A", option_text="werkzeug.utils.secure_filename", is_correct=True, order_index=1),
        AssessmentOption(question_id=fq1.id, option_label="B", option_text="os.path.join directly", is_correct=False, order_index=2),
        AssessmentOption(question_id=fq1.id, option_label="C", option_text="flask.jsonify", is_correct=False, order_index=3),

        AssessmentOption(question_id=fq2.id, option_label="A", option_text="Allows instantiating isolated app instances per environment (dev, testing, prod)", is_correct=True, order_index=1),
        AssessmentOption(question_id=fq2.id, option_label="B", option_text="Bypasses SQLAlchemy migrations automatically", is_correct=False, order_index=2),
        AssessmentOption(question_id=fq2.id, option_label="C", option_text="Removes the need for Blueprints", is_correct=False, order_index=3),
    ])

    # 6. Practical Tasks
    task_python = PracticalTask(
        title="Build a Resilient Webhook Retry Worker in Python",
        description="Design and implement a modular Python CLI/worker that ingests JSON webhook payloads, guarantees idempotency, handles transient failures with exponential backoff, and includes pytest coverage.",
        instructions=(
            "1. Accept JSON webhook events with a unique `event_id`.\n"
            "2. Persist processed event IDs in SQLite so duplicate deliveries are safely skipped.\n"
            "3. Simulate transient 503 responses and retry up to 3 times using exponential backoff + jitter.\n"
            "4. Include a clean README explaining architectural decisions and unit tests."
        ),
        deliverables="GitHub repository URL, source archive (.zip or .py), and unit test run summary.",
        assessment_id=ass_python.id,
        skill_id=sk_python.id,
        organization_id=org_kaveri.id,
        created_by=eval_python.id,
        difficulty="Intermediate",
        max_score=100,
        deadline_days=7,
        due_date=now + timedelta(days=7),
        rubric_template_json=json.dumps(RUBRIC_PRESETS["python"]),
    )
    task_sql = PracticalTask(
        title="Multi-Tenant Analytics Ledger Schema & Query Pack",
        description="Normalize an unindexed reporting spreadsheet into a clean relational SQL schema and write analytical window queries for cohort retention.",
        instructions=(
            "1. Provide DDL statements with foreign keys and composite indexes.\n"
            "2. Write 3 analytical queries using CTEs and DENSE_RANK / SUM OVER.\n"
            "3. Explain index trade-offs in a short markdown writeup."
        ),
        deliverables="SQL migration script + EXPLAIN notes + GitHub repository link.",
        assessment_id=ass_sql.id,
        skill_id=sk_sql.id,
        organization_id=org_northstar.id,
        created_by=eval_sql.id,
        difficulty="Intermediate",
        max_score=100,
        deadline_days=10,
        due_date=now + timedelta(days=10),
        rubric_template_json=json.dumps(RUBRIC_PRESETS["sql"]),
    )
    task_frontend = PracticalTask(
        title="Accessible Candidate Triage Board (HTML/CSS/JS)",
        description="Build a keyboard-accessible review queue board with live filtering, semantic landmarks, and zero layout shift.",
        instructions="Provide clean semantic HTML5, responsive CSS grid layout, and vanilla ES6 state filtering.",
        deliverables="GitHub link and live preview or static zip.",
        skill_id=sk_js.id,
        organization_id=org_kaveri.id,
        created_by=eval_python.id,
        difficulty="Beginner",
        max_score=100,
        deadline_days=7,
        due_date=now + timedelta(days=7),
        rubric_template_json=json.dumps(RUBRIC_PRESETS["frontend"]),
    )
    db.session.add_all([task_python, task_sql, task_frontend])
    db.session.flush()

    # 7. Assignments, Attempts, Submissions, Evaluations, Verifications & Certificates
    assign1 = AssessmentAssignment(
        assessment_id=ass_python.id,
        candidate_id=cand_rohan.id,
        assigned_by=eval_python.id,
        organization_id=org_kaveri.id,
        due_date=now + timedelta(days=5),
        status="completed",
        notes="Complete prior to technical architecture review.",
    )
    assign2 = AssessmentAssignment(
        assessment_id=ass_flask.id,
        candidate_id=cand_rohan.id,
        assigned_by=eval_python.id,
        organization_id=org_kaveri.id,
        due_date=now + timedelta(days=6),
        status="assigned",
        notes="Required for full-stack backend track.",
    )
    assign3 = AssessmentAssignment(
        assessment_id=ass_sql.id,
        candidate_id=cand_ananya.id,
        assigned_by=eval_sql.id,
        organization_id=org_northstar.id,
        due_date=now + timedelta(days=4),
        status="completed",
    )
    db.session.add_all([assign1, assign2, assign3])
    db.session.flush()

    attempt_rohan = AssessmentAttempt(
        assessment_id=ass_python.id,
        assignment_id=assign1.id,
        candidate_id=cand_rohan.id,
        attempt_number=1,
        status="graded",
        started_at=now - timedelta(days=3, hours=1),
        submitted_at=now - timedelta(days=3),
        expires_at=now - timedelta(days=3) + timedelta(minutes=25),
        objective_score=30.0,
        subjective_score=8.0,
        total_score=38.0,
        max_score=40.0,
        percentage=95.0,
        passed=True,
    )
    attempt_ananya = AssessmentAttempt(
        assessment_id=ass_sql.id,
        assignment_id=assign3.id,
        candidate_id=cand_ananya.id,
        attempt_number=1,
        status="graded",
        started_at=now - timedelta(days=2, hours=1),
        submitted_at=now - timedelta(days=2),
        expires_at=now - timedelta(days=2) + timedelta(minutes=20),
        objective_score=30.0,
        subjective_score=0.0,
        total_score=30.0,
        max_score=30.0,
        percentage=100.0,
        passed=True,
    )
    db.session.add_all([attempt_rohan, attempt_ananya])
    db.session.flush()

    # Answers for Rohan's Python attempt
    q1_correct = next(o for o in q1.options if o.is_correct)
    q2_correct = next(o for o in q2.options if o.is_correct)
    q3_correct = next(o for o in q3.options if o.is_correct)
    db.session.add_all([
        CandidateAnswer(attempt_id=attempt_rohan.id, question_id=q1.id, selected_option_id=q1_correct.id, is_correct=True, marks_awarded=10.0),
        CandidateAnswer(attempt_id=attempt_rohan.id, question_id=q2.id, selected_option_id=q2_correct.id, is_correct=True, marks_awarded=10.0),
        CandidateAnswer(attempt_id=attempt_rohan.id, question_id=q3.id, selected_option_id=q3_correct.id, is_correct=True, marks_awarded=10.0),
        CandidateAnswer(
            attempt_id=attempt_rohan.id,
            question_id=q4.id,
            answer_text="Store incoming event_id in a UNIQUE SQLite table inside a transaction, apply exponential backoff with jitter on 5xx responses, and route exhausted events to a dead-letter table.",
            marks_awarded=8.0,
            evaluator_note="Clear transactional deduplication strategy.",
        ),
    ])

    # Project Submissions (one evaluated, one pending in queue!)
    sub_rohan = ProjectSubmission(
        task_id=task_python.id,
        candidate_id=cand_rohan.id,
        version_number=1,
        title="Idempotent Webhook Worker with SQLite Dead-Letter Queue",
        summary="Implemented a Python 3.11 retry worker with SQLite uniqueness guarantees, jittered exponential backoff, structured logging, and 12 pytest unit tests covering duplicate payloads and 503 retries.",
        github_url="https://github.com/rohan-deshmukh-dev/webhook-retry-worker",
        tech_stack="Python 3.11, SQLite, pytest, dataclasses",
        status="approved",
        submitted_at=now - timedelta(days=2),
    )
    sub_dev_pending = ProjectSubmission(
        task_id=task_frontend.id,
        candidate_id=cand_dev.id,
        version_number=1,
        title="Keyboard-First Evaluation Triage UI",
        summary="Built a responsive ARIA-compliant queue view with pure CSS grid cards, instant text filter, and keyboard shortcuts for moving between queue items.",
        github_url="https://github.com/dev-kulkarni-ui/triage-board-ui",
        tech_stack="HTML5, CSS3 Grid, Vanilla JS ES6",
        status="submitted",
        submitted_at=now - timedelta(hours=6),
    )
    sub_ananya_sql = ProjectSubmission(
        task_id=task_sql.id,
        candidate_id=cand_ananya.id,
        version_number=1,
        title="Multi-Tenant Ledger Normalization & Cohort Window Queries",
        summary="Normalized flat ledger events into accounts, transactions, and tenant partitions with covering indexes and DENSE_RANK monthly cohort retention queries.",
        github_url="https://github.com/ananya-iyer-data/sql-ledger-analytics",
        tech_stack="SQL, SQLite/PostgreSQL, CTEs, Window Functions",
        status="approved",
        submitted_at=now - timedelta(days=1),
    )
    db.session.add_all([sub_rohan, sub_dev_pending, sub_ananya_sql])
    db.session.flush()

    # Evaluations + Itemized Rubric Criteria
    eval_rohan = Evaluation(
        submission_id=sub_rohan.id,
        evaluator_id=eval_python.id,
        candidate_id=cand_rohan.id,
        total_score=88.0,
        max_score=100.0,
        percentage=88.0,
        decision="approved",
        strengths="Clean separation between queue storage and retry strategy; thorough pytest edge cases.",
        improvements="Consider adding configurable max-jitter ceiling via environment variables.",
        summary_comments="Strong production-minded Python engineering. Approved for Proficient verification.",
        evaluated_at=now - timedelta(days=1),
    )
    eval_ananya = Evaluation(
        submission_id=sub_ananya_sql.id,
        evaluator_id=eval_sql.id,
        candidate_id=cand_ananya.id,
        total_score=94.0,
        max_score=100.0,
        percentage=94.0,
        decision="approved",
        strengths="Exemplary schema normalization and concise window query readability.",
        improvements="Could add partition pruning notes for >100M row tables.",
        summary_comments="Distinction-level relational modeling and query optimization.",
        evaluated_at=now - timedelta(hours=18),
    )
    db.session.add_all([eval_rohan, eval_ananya])
    db.session.flush()

    db.session.add_all([
        EvaluationCriteria(evaluation_id=eval_rohan.id, criterion_name="Code Correctness", max_marks=30, awarded_marks=27, remarks="Idempotency checks verified", order_index=1),
        EvaluationCriteria(evaluation_id=eval_rohan.id, criterion_name="Problem Solving", max_marks=25, awarded_marks=22, remarks="Clean jittered backoff", order_index=2),
        EvaluationCriteria(evaluation_id=eval_rohan.id, criterion_name="Code Quality", max_marks=20, awarded_marks=18, remarks="Well-typed dataclasses", order_index=3),
        EvaluationCriteria(evaluation_id=eval_rohan.id, criterion_name="Error Handling", max_marks=15, awarded_marks=13, remarks="Dead-letter handling tested", order_index=4),
        EvaluationCriteria(evaluation_id=eval_rohan.id, criterion_name="Documentation", max_marks=10, awarded_marks=8, remarks="Clear README examples", order_index=5),

        EvaluationCriteria(evaluation_id=eval_ananya.id, criterion_name="Query Accuracy & Joins", max_marks=30, awarded_marks=29, remarks="Zero join fan-out errors", order_index=1),
        EvaluationCriteria(evaluation_id=eval_ananya.id, criterion_name="Schema Normalization", max_marks=25, awarded_marks=24, remarks="Clean 3NF ledger tables", order_index=2),
        EvaluationCriteria(evaluation_id=eval_ananya.id, criterion_name="Indexing & Performance", max_marks=20, awarded_marks=18, remarks="Smart composite indexes", order_index=3),
        EvaluationCriteria(evaluation_id=eval_ananya.id, criterion_name="Edge-Case Data Safety", max_marks=15, awarded_marks=14, remarks="CHECK constraints included", order_index=4),
        EvaluationCriteria(evaluation_id=eval_ananya.id, criterion_name="SQL Readability", max_marks=10, awarded_marks=9, remarks="Well-named CTEs", order_index=5),
    ])

    # Skill Verifications & Certificates
    verif_rohan = SkillVerification(
        candidate_id=cand_rohan.id,
        skill_id=sk_python.id,
        evaluator_id=eval_python.id,
        organization_id=org_kaveri.id,
        assessment_attempt_id=attempt_rohan.id,
        evaluation_id=eval_rohan.id,
        verification_level="Proficient",
        badge_title="Verified Python · Proficient",
        score_achieved=88.0,
        status="verified",
        verification_code="SPV-2026-PYT-8841A",
        notes="Verified through Practical Python assessment and Webhook Retry Worker review.",
        verified_at=now - timedelta(days=1),
    )
    verif_ananya = SkillVerification(
        candidate_id=cand_ananya.id,
        skill_id=sk_sql.id,
        evaluator_id=eval_sql.id,
        organization_id=org_northstar.id,
        assessment_attempt_id=attempt_ananya.id,
        evaluation_id=eval_ananya.id,
        verification_level="Expert",
        badge_title="Verified SQL & Query Design · Expert",
        score_achieved=94.0,
        status="verified",
        verification_code="SPV-2026-SQL-9412B",
        notes="Verified with Distinction on multi-tenant relational modeling.",
        verified_at=now - timedelta(hours=18),
    )
    db.session.add_all([verif_rohan, verif_ananya])
    db.session.flush()

    cert_rohan = Certificate(
        verification_id=verif_rohan.id,
        candidate_id=cand_rohan.id,
        skill_id=sk_python.id,
        issued_by=eval_python.id,
        organization_id=org_kaveri.id,
        certificate_code="SP-2026-PYT-7K9M",
        title="Python Practical Competency Certificate",
        level="Proficient",
        score=88.0,
        is_valid=True,
        issued_at=now - timedelta(days=1),
    )
    cert_ananya = Certificate(
        verification_id=verif_ananya.id,
        candidate_id=cand_ananya.id,
        skill_id=sk_sql.id,
        issued_by=eval_sql.id,
        organization_id=org_northstar.id,
        certificate_code="SP-2026-SQL-4R2N",
        title="SQL & Query Design Competency Certificate",
        level="Expert",
        score=94.0,
        is_valid=True,
        issued_at=now - timedelta(hours=18),
    )
    db.session.add_all([cert_rohan, cert_ananya])

    # Feedback & Notifications & Activity Logs
    db.session.add_all([
        Feedback(
            sender_id=eval_python.id,
            recipient_id=cand_rohan.id,
            submission_id=sub_rohan.id,
            evaluation_id=eval_rohan.id,
            category="code_review",
            rating=5,
            subject="Webhook Retry Worker Architecture Feedback",
            message="Great job isolating the retry strategy from SQLite persistence. Your pytest suite cleanly exercises edge cases.",
            is_read=False,
        ),
        Notification(
            user_id=cand_rohan.id,
            title="Python Skill Verified · Proficient",
            message="Arjun Menon verified your Python competency (88.0%). Certificate SP-2026-PYT-7K9M is ready.",
            category="verification",
            link_url="/certificates",
        ),
        Notification(
            user_id=cand_rohan.id,
            title="New Assessment Assigned: Flask Web Architecture",
            message="Kaveri Systems assigned a 20-minute Flask assessment to your queue.",
            category="assignment",
            link_url="/assignments",
        ),
        Notification(
            user_id=eval_python.id,
            title="Pending Submission in Queue",
            message="Dev Kulkarni submitted 'Keyboard-First Evaluation Triage UI' for review.",
            category="submission",
            link_url="/evaluations/queue",
        ),
        ActivityLog(
            user_id=eval_python.id,
            action="verified_skill",
            entity_type="skill_verification",
            entity_id=verif_rohan.id,
            details="Issued Proficient Python verification for Rohan Deshmukh",
        ),
        ActivityLog(
            user_id=eval_sql.id,
            action="issued_certificate",
            entity_type="certificate",
            entity_id=cert_ananya.id,
            details="Issued Expert SQL certificate SP-2026-SQL-4R2N to Ananya Iyer",
        ),
    ])

    db.session.commit()
