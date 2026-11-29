# Owner: Jaymin
# login / logout / me + login_required decorator

from functools import wraps

from flask import Blueprint, request, session, jsonify
from werkzeug.security import check_password_hash, generate_password_hash

from backend.db import get_db_connection
from backend.util import error

bp = Blueprint("auth", __name__, url_prefix="/api/auth")

# Used so a wrong username takes as long as a wrong password.
_DUMMY_HASH = generate_password_hash("not-a-real-password")


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "admin_id" not in session:
            return error("Not logged in.", 401)
        return view(*args, **kwargs)
    return wrapped


@bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return error("Username and password are required.", 400)
    username = data.get("username")
    password = data.get("password")
    if not isinstance(username, str) or not isinstance(password, str) \
            or not username or not password:
        return error("Username and password are required.", 400)

    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT admin_id, username, password_hash FROM admins WHERE username = %s",
                (username,),
            )
            admin = cursor.fetchone()
    finally:
        connection.close()

    try:
        ok = check_password_hash(admin["password_hash"] if admin else _DUMMY_HASH, password)
    except ValueError:
        ok = False
    if not admin or not ok:
        return error("Wrong username or password.", 401)

    session.clear()
    session["admin_id"] = admin["admin_id"]
    session["username"] = admin["username"]
    return jsonify({"logged_in": True, "username": admin["username"]}), 200


@bp.route("/logout", methods=["POST"])
@login_required
def logout():
    session.clear()
    return jsonify({"logged_in": False}), 200


@bp.route("/me", methods=["GET"])
def me():
    if "admin_id" in session:
        return jsonify({"logged_in": True, "username": session.get("username")}), 200
    return jsonify({"logged_in": False}), 200
