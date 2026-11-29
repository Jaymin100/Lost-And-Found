# Owner: Jackson / Jaymin
# active + archive lists, add, archive, photo endpoints

import base64
import binascii

from flask import Blueprint, request, jsonify, Response

from backend.archiving import archive_expired_items, archive_items_where
from backend.auth import login_required
from backend.config import MAX_PHOTO_BYTES
from backend.db import get_db_connection
from backend.public import ITEM_TYPES
from backend.util import error, iso

bp = Blueprint("items", __name__, url_prefix="/api/items")


def _sniff_mime(data):
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return None


def _decode_photo(value):
    """Accepts base64 or a data: URL. Returns (bytes, mime) or raises ValueError / OverflowError."""
    if "," in value and value.startswith("data:"):
        value = value.split(",", 1)[1]
    # Reject before decoding if the base64 text alone is far too big.
    if len(value) > MAX_PHOTO_BYTES * 4 // 3 + 8:
        raise OverflowError
    try:
        data = base64.b64decode(value, validate=True)
    except (binascii.Error, ValueError):
        raise ValueError("Photo is not valid base64.")
    if len(data) > MAX_PHOTO_BYTES:
        raise OverflowError
    mime = _sniff_mime(data)
    if not mime:
        raise ValueError("Photo must be a JPEG, PNG, or WebP image.")
    return data, mime


def _row(r, archived=False):
    out = {
        "id": r["item_id"],
        "label": r["label"],
        "description": r["description"],
        "type": r["type"],
        "has_photo": bool(r["has_photo"]),
        "created_at": iso(r["created_at"]),
    }
    if archived:
        out["archived_at"] = iso(r["archived_at"])
    return out


def _list(table, order_col, archived):
    extra = ", archived_at" if archived else ""
    connection = get_db_connection()
    try:
        archive_expired_items(connection)
        with connection.cursor() as cursor:
            cursor.execute(
                f"SELECT item_id, label, description, type, created_at{extra}, "
                f"(photo IS NOT NULL) AS has_photo FROM {table} ORDER BY {order_col} DESC, item_id DESC"
            )
            rows = cursor.fetchall()
    finally:
        connection.close()
    return jsonify([_row(r, archived) for r in rows]), 200


@bp.route("/active", methods=["GET"])
@login_required
def active():
    return _list("active_items", "created_at", False)


@bp.route("/archive", methods=["GET"])
@login_required
def archive():
    return _list("archive_items", "archived_at", True)


@bp.route("", methods=["POST"])
@login_required
def create():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return error("Missing or invalid item information.", 400)

    label = data.get("label")
    description = data.get("description")
    item_type = data.get("type")
    photo = data.get("photo")

    if not isinstance(label, str) or not label.strip() or len(label.strip()) > 100:
        return error("Label is required (max 100 characters).", 400)
    if description is not None and not isinstance(description, str):
        return error("Description must be text.", 400)
    if item_type not in ITEM_TYPES:
        return error("Type must be one of the allowed item types.", 400)

    photo_bytes = photo_mime = None
    if photo:
        if not isinstance(photo, str):
            return error("Photo must be a base64 string.", 400)
        try:
            photo_bytes, photo_mime = _decode_photo(photo)
        except OverflowError:
            return error("Photo is too large.", 413)
        except ValueError as e:
            return error(str(e), 400)

    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO active_items (label, description, type, photo, photo_mime) "
                "VALUES (%s, %s, %s, %s, %s)",
                (label.strip(), (description or "").strip(), item_type, photo_bytes, photo_mime),
            )
            item_id = cursor.lastrowid
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
    return jsonify({"id": item_id}), 201


@bp.route("/<int:item_id>/archive", methods=["POST"])
@login_required
def archive_one(item_id):
    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            moved = archive_items_where(cursor, "item_id = %s", (item_id,))
        if not moved:
            connection.rollback()
            return error("Item not found.", 404)
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
    return jsonify({"id": item_id, "archived": True}), 200


def _photo(table, item_id):
    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute(f"SELECT photo, photo_mime FROM {table} WHERE item_id = %s", (item_id,))
            row = cursor.fetchone()
    finally:
        connection.close()
    if not row or row["photo"] is None:
        return error("Photo not found.", 404)
    resp = Response(row["photo"], mimetype=row["photo_mime"])
    resp.headers["Cache-Control"] = "private, max-age=3600"
    resp.headers["X-Content-Type-Options"] = "nosniff"
    return resp


@bp.route("/active/<int:item_id>/photo", methods=["GET"])
@login_required
def active_photo(item_id):
    return _photo("active_items", item_id)


@bp.route("/archive/<int:item_id>/photo", methods=["GET"])
@login_required
def archive_photo(item_id):
    return _photo("archive_items", item_id)
