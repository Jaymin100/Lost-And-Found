# Owner: Jackson / Jaymin
# Flask app object (named `app`); registers all routes and serves public/

from flask import Flask, send_from_directory, request

from backend import auth, items, public
from backend.config import SECRET_KEY, MAX_PHOTO_BYTES
from backend.util import error

if not SECRET_KEY:
    raise RuntimeError("SECRET_KEY is not set. Copy .env.example to .env and fill it in.")

app = Flask(__name__, static_folder="public", static_url_path="")
app.config.update(
    SECRET_KEY=SECRET_KEY,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    # Base64 inflates by ~4/3; leave room for the other JSON fields.
    MAX_CONTENT_LENGTH=MAX_PHOTO_BYTES * 4 // 3 + 64 * 1024,
)

app.register_blueprint(auth.bp)
app.register_blueprint(items.bp)
app.register_blueprint(public.bp)


@app.route("/")
def home():
    return send_from_directory("public", "index.html")


@app.errorhandler(413)
def too_large(_e):
    return error("Photo is too large.", 413)


@app.errorhandler(404)
def not_found(_e):
    if request.path.startswith("/api/"):
        return error("Not found.", 404)
    return send_from_directory("public", "index.html")


@app.errorhandler(405)
def bad_method(_e):
    return error("Method not allowed.", 405)


@app.errorhandler(Exception)
def server_error(e):
    from werkzeug.exceptions import HTTPException
    if isinstance(e, HTTPException):
        return error(e.description, e.code)
    app.logger.exception("Unhandled error")
    return error("Server error.", 500)
