"""Organization listing, creation, editing, and member management routes."""

from flask import Blueprint, abort, flash, jsonify, redirect, render_template, url_for
from flask_login import current_user, login_required
from extensions import db
from app.forms.organization_forms import OrganizationForm, OrganizationMemberForm
from app.models.organization import Organization
from app.models.user import User
from app.services.organization_service import (
    add_or_update_member,
    create_organization,
    get_organization_stats,
    update_organization,
)
from app.utils.constants import ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN
from app.utils.decorators import role_required
from app.utils.permissions import can_manage_organization
from app.utils.route_helpers import extract_organization_payload

organization_bp = Blueprint("organizations", __name__, url_prefix="/organizations")


@organization_bp.route("/")
@login_required
def organization_list():
    organizations = Organization.query.order_by(Organization.name.asc()).all()
    return render_template("organizations/organization_list.html", organizations=organizations)


@organization_bp.route("/add", methods=["GET", "POST"])
@role_required(ROLE_ORG_ADMIN, ROLE_SUPER_ADMIN)
def add_organization():
    form = OrganizationForm()
    if form.validate_on_submit():
        org = create_organization(extract_organization_payload(form), creator_id=current_user.id)
        flash(f"Organization '{org.name}' created.", "success")
        return redirect(url_for("organizations.organization_details", org_id=org.id))
    return render_template("organizations/add_organization.html", form=form)


@organization_bp.route("/<int:org_id>")
@login_required
def organization_details(org_id: int):
    org = db.session.get(Organization, org_id)
    if not org:
        abort(404)
    stats = get_organization_stats(org.id)
    can_manage = can_manage_organization(current_user, org)
    return render_template(
        "organizations/organization_details.html",
        organization=org,
        stats=stats,
        can_manage=can_manage,
    )


@organization_bp.route("/<int:org_id>/edit", methods=["GET", "POST"])
@login_required
def edit_organization(org_id: int):
    org = db.session.get(Organization, org_id)
    if not org:
        abort(404)
    if not can_manage_organization(current_user, org):
        abort(403)

    form = OrganizationForm(obj=org)
    if form.validate_on_submit():
        update_organization(org, extract_organization_payload(form), actor_id=current_user.id)
        flash("Organization updated.", "success")
        return redirect(url_for("organizations.organization_details", org_id=org.id))
    return render_template("organizations/edit_organization.html", form=form, organization=org)


@organization_bp.route("/<int:org_id>/members", methods=["GET", "POST"])
@login_required
def organization_members(org_id: int):
    org = db.session.get(Organization, org_id)
    if not org:
        abort(404)
    if not can_manage_organization(current_user, org):
        abort(403)

    form = OrganizationMemberForm()
    users = User.query.filter_by(is_active=True).order_by(User.full_name.asc()).all()
    form.user_id.choices = [(u.id, f"{u.full_name} ({u.role_label})") for u in users]

    if form.validate_on_submit():
        add_or_update_member(org, form.user_id.data, form.member_role.data, current_user.id)
        flash("Organization member roster updated.", "success")
        return redirect(url_for("organizations.organization_members", org_id=org.id))

    return render_template("organizations/organization_members.html", organization=org, form=form)



@organization_bp.route("/api/list")
@login_required
def api_organization_list():
    orgs = Organization.query.order_by(Organization.name.asc()).all()
    return jsonify(
        {
            "count": len(orgs),
            "organizations": [
                {"id": o.id, "name": o.name, "industry": o.industry, "is_verified": o.is_verified}
                for o in orgs
            ],
        }
    )


@organization_bp.route("/<int:org_id>/api/stats")
@login_required
def api_organization_stats(org_id: int):
    org = db.session.get(Organization, org_id)
    if not org:
        return jsonify({"error": "Not found"}), 404
    return jsonify({"organization_id": org.id, "name": org.name, "stats": get_organization_stats(org.id)})
