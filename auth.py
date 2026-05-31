from functools import wraps
from flask import Blueprint, redirect, render_template, request, session, url_for
import msal
import config

auth_bp = Blueprint("auth", __name__)


def _build_msal_app():
    return msal.ConfidentialClientApplication(
        config.CLIENT_ID,
        authority=config.AUTHORITY,
        client_credential=config.CLIENT_SECRET,
    )


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("user"):
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)
    return decorated


@auth_bp.route("/login")
def login():
    if session.get("user"):
        return redirect(url_for("index"))
    return render_template("login.html")


@auth_bp.route("/login/start")
def login_start():
    auth_url = _build_msal_app().get_authorization_request_url(
        config.SCOPES,
        redirect_uri=config.REDIRECT_URI,
    )
    return redirect(auth_url)


@auth_bp.route("/auth/callback")
def callback():
    code = request.args.get("code")
    error = request.args.get("error")

    if error:
        return render_template("login.html", error=f"Authentication error: {error}")

    if not code:
        return render_template("login.html", error="No authorization code received.")

    result = _build_msal_app().acquire_token_by_authorization_code(
        code,
        scopes=config.SCOPES,
        redirect_uri=config.REDIRECT_URI,
    )

    if "error" in result:
        return render_template("login.html", error=result.get("error_description", "Login failed."))

    claims = result.get("id_token_claims", {})
    session["user"] = {
        "name": claims.get("name", "Unknown"),
        "email": claims.get("preferred_username", ""),
        "oid": claims.get("oid", ""),
        "roles": claims.get("roles", []),
    }

    return redirect(url_for("index"))


@auth_bp.route("/logout")
def logout():
    session.clear()
    logout_url = (
        f"https://login.microsoftonline.com/{config.TENANT_ID}/oauth2/v2.0/logout"
        f"?post_logout_redirect_uri={url_for('auth.login', _external=True)}"
    )
    return redirect(logout_url)
