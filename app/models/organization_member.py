"""OrganizationMember model linking users and permissions within organizations."""

from datetime import datetime, timezone
from extensions import db


def _utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class OrganizationMember(db.Model):
    """Association between a user and an organization with scoped permissions."""

    __tablename__ = "organization_members"

    id = db.Column(db.Integer, primary_key=True)
    organization_id = db.Column(db.Integer, db.ForeignKey("organizations.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    member_role = db.Column(db.String(40), nullable=False, default="evaluator")
    permissions_json = db.Column(db.Text, default="{}")
    status = db.Column(db.String(30), default="active", nullable=False)
    joined_at = db.Column(db.DateTime, default=_utc_now, nullable=False)

    organization = db.relationship("Organization", back_populates="members")
    user = db.relationship("User", back_populates="organization_memberships")

    __table_args__ = (
        db.UniqueConstraint("organization_id", "user_id", name="uq_org_user_membership"),
    )

    def __repr__(self) -> str:
        return f"<OrganizationMember org={self.organization_id} user={self.user_id}>"
