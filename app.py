from flask import Flask, redirect, render_template, session, url_for
from auth import auth_bp, login_required
import config

app = Flask(__name__)
app.secret_key = config.FLASK_SECRET_KEY
app.register_blueprint(auth_bp)


@app.route("/")
def index():
    if not session.get("user"):
        return redirect(url_for("auth.login"))
    roles = session["user"].get("roles", [])
    if "Administrator" in roles:
        return redirect(url_for("admin_dashboard"))
    return redirect(url_for("user_dashboard"))


@app.route("/user")
@login_required
def user_dashboard():
    roles = session["user"].get("roles", [])
    if "Administrator" in roles:
        return redirect(url_for("admin_dashboard"))
    return render_template("user_dashboard.html", user=session["user"])


@app.route("/admin")
@login_required
def admin_dashboard():
    roles = session["user"].get("roles", [])
    if "Administrator" not in roles:
        return redirect(url_for("user_dashboard"))
    return render_template("admin_dashboard.html", user=session["user"])


if __name__ == "__main__":
    app.run(debug=True)
