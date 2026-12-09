"""Flask application factory, extension binding, error handlers, and template helpers."""

import os
from datetime import datetime, timezone
from flask import Flask, render_template
from config import config_map
from extensions import csrf, db, login_manager
from app.routes import register_blueprints
from app.utils.date_helpers import format_date, format_datetime, time_ago


def create_app(config_name: str = "default") -> Flask:
    """Build and configure the SkillProof Flask application."""
    flask_app = Flask(__name__, instance_relative_config=True)
    cfg = config_map.get(config_name, config_map["default"])
    flask_app.config.from_object(cfg)

    # Ensure required local folders exist
    for folder_key in (
        "UPLOAD_FOLDER",
        "RESUME_UPLOAD_FOLDER",
        "SUBMISSION_UPLOAD_FOLDER",
        "ATTACHMENT_UPLOAD_FOLDER",
        "AVATAR_UPLOAD_FOLDER",
        "EXPORT_FOLDER",
        "CANDIDATE_REPORT_DIR",
        "ASSESSMENT_REPORT_DIR",
        "CERTIFICATE_EXPORT_DIR",
    ):
        os.makedirs(flask_app.config[folder_key], exist_ok=True)
    os.makedirs(flask_app.instance_path, exist_ok=True)

    # Initialize extensions
    db.init_app(flask_app)
    login_manager.init_app(flask_app)
    csrf.init_app(flask_app)

    # Import all models so SQLAlchemy metadata is registered
    import app.models  # noqa: F401

    register_blueprints(flask_app)

    # Template filters
    flask_app.jinja_env.filters["format_date"] = format_date
    flask_app.jinja_env.filters["format_datetime"] = format_datetime
    flask_app.jinja_env.filters["time_ago"] = time_ago

    @flask_app.context_processor
    def inject_globals():
        return {
            "platform_name": flask_app.config.get("PLATFORM_NAME", "SkillProof"),
            "current_year": datetime.now(timezone.utc).year,
        }

    # Security headers
    @flask_app.after_request
    def apply_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("Permissions-Policy", "geolocation=(), microphone=(), camera=()")
        response.headers.setdefault("Cross-Origin-Opener-Policy", "same-origin")
        return response

    # Error handlers
    @flask_app.errorhandler(403)
    def forbidden_error(error):
        return render_template("errors/403.html"), 403

    @flask_app.errorhandler(404)
    def not_found_error(error):
        return render_template("errors/404.html"), 404

    @flask_app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template("errors/500.html"), 500

    with flask_app.app_context():
        db.create_all()
        if flask_app.config.get("AUTO_SEED_DEMO_DATA", False):
            from migrations.seed import seed_demo_data

            seed_demo_data()

    return flask_app
