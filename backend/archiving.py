# Owner: Jaymin
# archive_expired_items() — run lazily before reads

from backend.config import ARCHIVE_AFTER_DAYS

_COLUMNS = "item_id, label, description, type, photo, photo_mime, created_at"


def archive_items_where(cursor, where_sql, params):
    """Move matching active rows to archive in the caller's transaction."""
    cursor.execute(
        f"INSERT INTO archive_items ({_COLUMNS}, archived_at) "
        f"SELECT {_COLUMNS}, UTC_TIMESTAMP() FROM active_items WHERE {where_sql}",
        params,
    )
    moved = cursor.rowcount
    cursor.execute(f"DELETE FROM active_items WHERE {where_sql}", params)
    return moved


def archive_expired_items(connection):
    """Archive every active item older than ARCHIVE_AFTER_DAYS."""
    with connection.cursor() as cursor:
        moved = archive_items_where(
            cursor,
            "created_at < UTC_TIMESTAMP() - INTERVAL %s DAY",
            (ARCHIVE_AFTER_DAYS,),
        )
    connection.commit()
    return moved
