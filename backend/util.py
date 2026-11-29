# Shared helpers: JSON error shape and ISO-8601 UTC dates.

from flask import jsonify


def error(message, status):
    return jsonify({"error": message}), status


def iso(dt):
    """Naive UTC datetime from MySQL -> '2026-11-09T18:42:00Z'."""
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ") if dt else None
