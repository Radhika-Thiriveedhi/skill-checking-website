"""Authentication, multi-role registration, demo switching, and password reset routes."""

from urllib.parse import urlparse
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user
from extensions import db
from app.forms.auth_forms import (
    CandidateRegisterForm,
    EvaluatorRegisterForm,
    ForgotPasswordForm,
    LoginForm,
    RegisterForm,
    ResetPasswordForm,
)
from app.models.candidate_profile import CandidateProfile
from app.models.evaluator_profile import EvaluatorProfile
from app.models.organization import Organization
from app.models.organization_member import OrganizationMember
from app.models.user import User
from app.services.notification_service import log_activity
from app.utils.date_helpers import utc_now
from app.utils.token_generator import generate_reset_token, verify_reset_token
from app.utils.validators import unique_slug

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


def _create_user_account(full_name: str, username: str, email: str, password: str, role: str) -> User:
    user = User(
        full_name=full_name.strip(),
        username=username.strip().lower(),
        email=email.strip().lower(),
        role=role,
        is_active=True,
        is_verified=True,
    )
    user.set_password(password)
    db.session.add(user)
    db.session.flush()
    return user


def _check_unique_credentials(username: str, email: str) -> str | None:
    if User.query.filter_by(email=email.strip().lower()).first():
        return "An account with this email already exists."
    if User.query.filter_by(username=username.strip().lower()).first():
        return "This username is already taken. Please choose another."
    return None


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.index"))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.strip().lower()).first()
        if not user or not user.check_password(form.password.data):
            flash("Invalid email address or password.", "danger")
        elif not user.is_active:
            flash("This account is currently deactivated. Contact an administrator.", "warning")
        else:
            user.last_login_at = utc_now()
            log_activity(user.id, "user_login", "user", user.id, f"Signed in ({user.role})", request.remote_addr)
            db.session.commit()
            login_user(user, remember=form.remember_me.data)
            next_page = request.args.get("next")
            parsed_next = urlparse(next_page) if next_page else None
            if (
                next_page
                and parsed_next
                and not parsed_next.netloc
                and not parsed_next.scheme
                and next_page.startswith("/")
                and not next_page.startswith("//")
            ):
                return redirect(next_page)
            return redirect(url_for("dashboard.index"))
    return render_template("auth/login.html", form=form)


@auth_bp.route("/demo-login/<string:role>")
def demo_login(role: str):
    """Convenient one-click sign-in to pre-seeded demo personas."""
    demo_emails = {
        "candidate": "rohan.deshmukh@example.com",
        "evaluator": "arjun.menon@kaverisystems.in",
        "org_admin": "meera.nair@kaverisystems.in",
        "super_admin": "admin@skillproof.io",
    }
    email = demo_emails.get(role)
    if not email:
        flash("Unknown demo role requested.", "warning")
        return redirect(url_for("auth.login"))
    user = User.query.filter_by(email=email).first()
    if not user:
        flash("Demo accounts are not seeded yet.", "warning")
        return redirect(url_for("auth.login"))
    user.last_login_at = utc_now()
    db.session.commit()
    login_user(user)
    flash(f"Signed in as {user.full_name} ({user.role_label}).", "success")
    return redirect(url_for("dashboard.index"))


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.index"))

    form = RegisterForm()
    if form.validate_on_submit():
        err = _check_unique_credentials(form.username.data, form.email.data)
        if err:
            flash(err, "danger")
            return render_template("auth/register.html", form=form)

        user = _create_user_account(
            form.full_name.data, form.username.data, form.email.data, form.password.data, form.role.data
        )
        if user.role == "candidate":
            db.session.add(CandidateProfile(user_id=user.id))
        elif user.role == "evaluator":
            db.session.add(EvaluatorProfile(user_id=user.id))
        elif user.role == "org_admin" and form.organization_name.data:
            org = Organization(
                name=form.organization_name.data.strip(),
                slug=unique_slug(Organization, form.organization_name.data),
                created_by=user.id,
                contact_email=user.email,
                is_verified=True,
            )
            db.session.add(org)
            db.session.flush()
            db.session.add(OrganizationMember(organization_id=org.id, user_id=user.id, member_role="admin"))

        log_activity(user.id, "user_registered", "user", user.id, f"Registered as {user.role}")
        db.session.commit()
        login_user(user)
        flash("Welcome to SkillProof! Your account has been created.", "success")
        return redirect(url_for("dashboard.index"))
    return render_template("auth/register.html", form=form)


@auth_bp.route("/register/candidate", methods=["GET", "POST"])
def candidate_register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.index"))

    form = CandidateRegisterForm()
    if form.validate_on_submit():
        err = _check_unique_credentials(form.username.data, form.email.data)
        if err:
            flash(err, "danger")
            return render_template("auth/candidate_register.html", form=form)

        user = _create_user_account(
            form.full_name.data, form.username.data, form.email.data, form.password.data, "candidate"
        )
        profile = CandidateProfile(
            user_id=user.id,
            headline=(form.headline.data or "Practical Software Candidate").strip(),
            location=(form.location.data or "").strip(),
            github_url=(form.github_url.data or "").strip(),
        )
        db.session.add(profile)
        log_activity(user.id, "candidate_registered", "user", user.id, "Candidate signup")
        db.session.commit()
        login_user(user)
        flash("Candidate profile created! Add your skills and begin assessments.", "success")
        return redirect(url_for("dashboard.candidate_dashboard"))
    return render_template("auth/candidate_register.html", form=form)


@auth_bp.route("/register/evaluator", methods=["GET", "POST"])
def evaluator_register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.index"))

    form = EvaluatorRegisterForm()
    orgs = Organization.query.filter_by(is_active=True).order_by(Organization.name.asc()).all()
    form.organization_id.choices = [(0, "Independent / No Organization")] + [(o.id, o.name) for o in orgs]

    if form.validate_on_submit():
        err = _check_unique_credentials(form.username.data, form.email.data)
        if err:
            flash(err, "danger")
            return render_template("auth/evaluator_register.html", form=form)

        user = _create_user_account(
            form.full_name.data, form.username.data, form.email.data, form.password.data, "evaluator"
        )
        org_id = form.organization_id.data if form.organization_id.data and form.organization_id.data > 0 else None
        try:
            years = int(form.years_experience.data or 3)
        except ValueError:
            years = 3
        db.session.add(
            EvaluatorProfile(
                user_id=user.id,
                title=form.title.data.strip(),
                specialty=form.specialty.data.strip(),
                years_experience=years,
                organization_id=org_id,
                bio=(form.bio.data or "").strip(),
            )
        )
        if org_id:
            db.session.add(OrganizationMember(organization_id=org_id, user_id=user.id, member_role="evaluator"))
        log_activity(user.id, "evaluator_registered", "user", user.id, "Evaluator signup")
        db.session.commit()
        login_user(user)
        flash("Evaluator workspace ready! You can create assessments and review projects.", "success")
        return redirect(url_for("dashboard.evaluator_dashboard"))
    return render_template("auth/evaluator_register.html", form=form)


@auth_bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    form = ForgotPasswordForm()
    reset_url = None
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.strip().lower()).first()
        if user:
            token = generate_reset_token(user.email)
            reset_url = url_for("auth.reset_password", token=token, _external=False)
            flash("Password reset link generated below (local preview mode).", "success")
        else:
            flash("If an account exists for that email, reset instructions are ready.", "info")
    return render_template("auth/forgot_password.html", form=form, reset_url=reset_url, reset_mode=False)


@auth_bp.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token: str):
    email = verify_reset_token(token)
    if not email:
        flash("That password reset token is invalid or has expired.", "danger")
        return redirect(url_for("auth.forgot_password"))

    form = ResetPasswordForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=email).first()
        if user:
            user.set_password(form.password.data)
            log_activity(user.id, "password_reset", "user", user.id, "Reset password via token")
            db.session.commit()
            flash("Password updated. You may now sign in.", "success")
            return redirect(url_for("auth.login"))
    return render_template("auth/forgot_password.html", form=form, reset_mode=True, token=token)


@auth_bp.route("/logout", methods=["GET", "POST"])
@login_required
def logout():
    logout_user()
    flash("You have been signed out.", "info")
    return redirect(url_for("home.index"))
