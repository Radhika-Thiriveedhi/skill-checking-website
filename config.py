"""Application configuration classes for SkillProof."""

import os
from datetime import timedelta

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class BaseConfig:
    """Shared base configuration across all environments."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "skillproof-editorial-craft-secret-2026")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        f"sqlite:///{os.path.join(BASE_DIR, 'instance', 'skillproof.db')}",
    )

    # Session & Cookie Hardening
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    REMEMBER_COOKIE_DURATION = timedelta(days=14)
    PERMANENT_SESSION_LIFETIME = timedelta(hours=12)

    # Uploads & Exports
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB upload cap
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
    RESUME_UPLOAD_FOLDER = os.path.join(UPLOAD_FOLDER, "candidate_resumes")
    SUBMISSION_UPLOAD_FOLDER = os.path.join(UPLOAD_FOLDER, "project_submissions")
    ATTACHMENT_UPLOAD_FOLDER = os.path.join(UPLOAD_FOLDER, "assessment_attachments")
    AVATAR_UPLOAD_FOLDER = os.path.join(UPLOAD_FOLDER, "profile_images")

    EXPORT_FOLDER = os.path.join(BASE_DIR, "exports")
    CANDIDATE_REPORT_DIR = os.path.join(EXPORT_FOLDER, "candidate_reports")
    ASSESSMENT_REPORT_DIR = os.path.join(EXPORT_FOLDER, "assessment_reports")
    CERTIFICATE_EXPORT_DIR = os.path.join(EXPORT_FOLDER, "certificates")

    # Pagination & Defaults
    ITEMS_PER_PAGE = 12
    PLATFORM_NAME = "SkillProof"
    AUTO_SEED_DEMO_DATA = True


class DevelopmentConfig(BaseConfig):
    """Local development configuration."""

    DEBUG = True


class TestingConfig(BaseConfig):
    """Automated pytest configuration using isolated temporary SQLite DB."""

    TESTING = True
    WTF_CSRF_ENABLED = False
    AUTO_SEED_DEMO_DATA = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"


class ProductionConfig(BaseConfig):
    """Production deployment configuration."""

    DEBUG = False
    SESSION_COOKIE_SECURE = os.environ.get("SESSION_COOKIE_SECURE", "false").lower() == "true"


config_map = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
