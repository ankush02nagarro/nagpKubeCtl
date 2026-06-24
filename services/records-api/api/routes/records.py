import logging
import os

from flask import Blueprint, jsonify

from api.database import get_db_connection, release_db_connection

logger = logging.getLogger(__name__)

records_bp = Blueprint("records", __name__)


@records_bp.route("/")
@records_bp.route("/api/records")
def get_records():
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, name, description, price, stock, created_at "
            "FROM products ORDER BY id;"
        )
        rows = cursor.fetchall()

        products = [
            {
                "id": row[0],
                "name": row[1],
                "description": row[2],
                "price": float(row[3]),
                "stock": row[4],
                "created_at": row[5].isoformat() if row[5] else None,
            }
            for row in rows
        ]

        return jsonify(
            {
                "status": "success",
                "pod_name": os.environ.get("HOSTNAME", "unknown-pod"),
                "data": products,
            }
        )
    except Exception as exc:
        logger.error("Error fetching records from DB: %s", exc)
        return jsonify({"status": "error", "message": str(exc)}), 500
    finally:
        if cursor:
            cursor.close()
        if conn:
            release_db_connection(conn)
