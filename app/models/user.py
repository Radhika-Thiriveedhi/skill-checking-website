"""User model representing authentication credentials and platform roles."""

from datetime import datetime, timezone
from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash
from extensions import db, login_manager


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class User(UserMixin, db.Model):
    """Core user account supporting Candidate, Evaluator, Org Admin, and Super Admin."""

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(30), nullable=False, default="candidate", index=True)
    avatar_path = db.Column(db.String(255), nullable=True)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    is_verified = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=_utc_now, nullable=False)
    updated_at = db.Column(db.DateTime, default=_utc_now, onupdate=_utc_now, nullable=False)
    last_login_at = db.Column(db.DateTime, nullable=True)

    # Relationships
    candidate_profile = db.relationship(
        "CandidateProfile", back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    evaluator_profile = db.relationship(
        "EvaluatorProfile", back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    organization_memberships = db.relationship(
        "OrganizationMember", back_populates="user", cascade="all, delete-orphan"
    )
    candidate_skills = db.relationship(
        "CandidateSkill", back_populates="candidate", cascade="all, delete-orphan"
    )
    notifications = db.relationship(
        "Notification",
        back_populates="user",
        cascade="all, delete-orphan",
        order_by="desc(Notification.created_at)",
    )

    def set_password(self, password: str) -> None:
        """Hash and store user password securely."""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        """Verify plaintext password against stored hash."""
        return check_password_hash(self.password_hash, password)

    @property
    def role_label(self) -> str:
        """Human-readable display name for the user's role."""
        labels = {
            "candidate": "Candidate",
            "evaluator": "Evaluator",
            "org_admin": "Organization Admin",
            "super_admin": "Super Admin",
        }
        return labels.get(self.role, self.role.replace("_", " ").title())

    @property
    def is_candidate(self) -> bool:
        return self.role == "candidate"

    @property
    def is_evaluator(self) -> bool:
        return self.role == "evaluator"

    @property
    def is_org_admin(self) -> bool:
        return self.role == "org_admin"

    @property
    def is_super_admin(self) -> bool:
        return self.role == "super_admin"

    @property
    def unread_notifications_count(self) -> int:
        from app.models.notification import Notification
        return Notification.query.filter_by(user_id=self.id, is_read=False).count()

    @property
    def initials(self) -> str:
        parts = [p[0].upper() for p in (self.full_name or "U").split() if p]
        return "".join(parts[:2]) or "SP"

    def primary_organization(self):
        """Return the user's first active organization if any."""
        for membership in self.organization_memberships:
            if membership.status == "active" and membership.organization:
                return membership.organization
        if self.evaluator_profile and self.evaluator_profile.organization:
            return self.evaluator_profile.organization
        return None

    def __repr__(self) -> str:
        return f"<User {self.username} ({self.role})>"


@login_manager.user_loader
def load_user(user_id: str):
    """Flask-Login user loader callback."""
    return db.session.get(User, int(user_id))
