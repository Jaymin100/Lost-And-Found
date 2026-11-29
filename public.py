# Owner: Jaymin
# guest summary + item types
# Additional functions by Mason

from flask import Blueprint, jsonify

from backend.archiving import archive_expired_items
from backend.db import get_db_connection
from backend.util import iso

bp = Blueprint("public", __name__, url_prefix="/api")

ITEM_TYPES = [
    "Clothing", "Electronics", "Keys", "ID / Cards", "Wallet / Purse",
    "Bag / Backpack", "Water Bottle", "Books / Notebooks", "Jewelry", "Other",
]


@bp.route("/item-types", methods=["GET"])
def item_types():
    return jsonify(ITEM_TYPES), 200


@bp.route("/public/summary", methods=["GET"])
def summary():
    connection = get_db_connection()
    try:
        archive_expired_items(connection)
        with connection.cursor() as cursor:
            cursor.execute("SELECT type, COUNT(*) AS n FROM active_items GROUP BY type")
            counts = {t: 0 for t in ITEM_TYPES}
            for row in cursor.fetchall():
                counts[row["type"]] = row["n"]
            cursor.execute(
                "SELECT type, created_at FROM active_items "
                "WHERE created_at >= UTC_TIMESTAMP() - INTERVAL 7 DAY "
                "ORDER BY created_at DESC, item_id DESC"
            )
            recent = [{"type": r["type"], "created_at": iso(r["created_at"])}
                      for r in cursor.fetchall()]
    finally:
        connection.close()
    return jsonify({
        "total": sum(counts.values()),
        "counts_by_type": counts,
        "recent": recent,
    }), 200

@bp.route("/public/items", methods=["GET"])
def public_items():

    connection = get_db_connection()

    try:
        archive_expired_items(connection)

        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT item_id, label, type
                FROM active_items
                ORDER BY created_at DESC
                """
            )

            items = cursor.fetchall()

    finally:
        connection.close()

    return jsonify([
        {
            "id": item["item_id"],
            "label": item["label"],
            "type": item["type"]
        }
        for item in items
    ]), 200
