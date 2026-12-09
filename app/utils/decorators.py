"""Authentication and role-based access control route decorators."""

from functools import wraps
from flask import abort, flash, redirect, url_for
from flask_login import current_user, login_required


def role_required(*roles):
    """Ensure authenticated user holds one of the allowed platform roles."""

    def decorator(func):
        @wraps(func)
        @login_required
        def wrapper(*args, **kwargs):
            if not current_user.is_active:
                flash("Your account is deactivated. Please contact an administrator.", "danger")
                return redirect(url_for("auth.login"))
            if current_user.role not in roles:
                abort(403)
            return func(*args, **kwargs)

        return wrapper

    return decorator


def active_user_required(func):
    """Require an authenticated and active user account."""

    @wraps(func)
    @login_required
    def wrapper(*args, **kwargs):
        if not current_user.is_active:
            flash("Your account is currently suspended.", "danger")
            return redirect(url_for("auth.login"))
        return func(*args, **kwargs)

    return wrapper
