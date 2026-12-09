"""Blueprint registration helper for SkillProof."""

from app.routes.admin_routes import admin_bp
from app.routes.assessment_routes import assessment_bp
from app.routes.assignment_routes import assignment_bp
from app.routes.attempt_routes import attempt_bp
from app.routes.auth_routes import auth_bp
from app.routes.candidate_routes import candidate_bp
from app.routes.certificate_routes import certificate_bp
from app.routes.dashboard_routes import dashboard_bp
from app.routes.evaluation_routes import evaluation_bp
from app.routes.evaluator_routes import evaluator_bp
from app.routes.feedback_routes import feedback_bp
from app.routes.home_routes import home_bp
from app.routes.notification_routes import notification_bp
from app.routes.organization_routes import organization_bp
from app.routes.practical_task_routes import task_bp
from app.routes.profile_routes import profile_bp
from app.routes.question_routes import question_bp
from app.routes.report_routes import report_bp
from app.routes.skill_routes import skill_bp
from app.routes.submission_routes import submission_bp
from app.routes.verification_routes import verification_bp


def register_blueprints(app) -> None:
    """Attach all 21 modular SkillProof blueprints to the Flask application."""
    for bp in [
        home_bp,
        auth_bp,
        dashboard_bp,
        profile_bp,
        organization_bp,
        skill_bp,
        candidate_bp,
        evaluator_bp,
        assessment_bp,
        question_bp,
        assignment_bp,
        attempt_bp,
        task_bp,
        submission_bp,
        evaluation_bp,
        verification_bp,
        certificate_bp,
        feedback_bp,
        report_bp,
        notification_bp,
        admin_bp,
    ]:
        app.register_blueprint(bp)
