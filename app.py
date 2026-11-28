# Owner: Jackson / Jaymin
# Flask app object (named `app`); registers all routes and serves public/

from flask import Flask, send_from_directory, jsonify, request
from backend.items import (
    add_item,
    get_active_items,
    get_archived_items,
    update_item,
    remove_item,
    claim_item,
    get_public_summary
)

# Create the Flask application.
app = Flask(__name__, static_folder="public", static_url_path="")

# Serve the public frontend.
@app.route("/")
def home():
    return send_from_directory("public", "index.html")

# Retrieve all active items.
@app.route("/api/items/active", methods=["GET"])
def active_items():
    try:
        items = get_active_items()
        return jsonify(items), 200

    except Exception:
        return jsonify({"error": "Unable to retrieve active items."}), 500

# Retrieve all archived items.
@app.route("/api/items/archive", methods=["GET"])
def archived_items():
    try:
        items = get_archived_items()
        return jsonify(items), 200

    except Exception:
        return jsonify({"error": "Unable to retrieve archived items."}), 500

# Add a new item
@app.route("/api/items", methods=["POST"])
def create_item():
    data = request.get_json()

    # Make sure the request contains valid JSON object data.
    if not isinstance(data, dict) or not data:
        return jsonify({"error": "Missing or invalid item information."}), 400

    try:
        item_id = add_item(
            data.get("item_name"),
            data.get("description"),
            data.get("category"),
            data.get("location"),
            data.get("date_found"),
            data.get("status", "Found")
        )

        return jsonify({
            "message": "Item added successfully.",
            "item_id": item_id
        }), 201

    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    except Exception:
        return jsonify({"error": "Unable to add item."}), 500

# Update an existing item.
@app.route("/api/items/<int:item_id>", methods=["PUT"])
def edit_item(item_id):
    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "Missing item information."}), 400

    try:
        result = update_item(
            item_id,
            data.get("item_name"),
            data.get("description"),
            data.get("category"),
            data.get("location"),
            data.get("date_found"),
            data.get("status", "Found")
        )

        return jsonify({"message": result}), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    except Exception:
        return jsonify({"error": "Unable to update item."}), 500

# Remove an existing item.
@app.route("/api/items/<int:item_id>", methods=["DELETE"])
def delete_item(item_id):
    try:
        result = remove_item(item_id)
        return jsonify({"message": result}), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    except Exception:
        return jsonify({"error": "Unable to remove item."}), 500

# Mark an existing item as claimed.
@app.route("/api/items/<int:item_id>/claim", methods=["POST"])
def claim_existing_item(item_id):

    try:
        result = claim_item(item_id)
        return jsonify({"message": result}), 200

    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    except Exception:
        return jsonify({"error": "Unable to claim item."}), 500

# Provide summary information for the guest homepage.
@app.route("/api/public/summary", methods=["GET"])
def public_summary():
    try:
        summary = get_public_summary()
        return jsonify(summary), 200

    except Exception:
        return jsonify({"error": "Unable to retrieve public summary."}), 500