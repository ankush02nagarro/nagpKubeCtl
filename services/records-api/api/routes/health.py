import logging
import os

from flask import Blueprint, jsonify

from api.database import get_db_connection, release_db_connection

logger = logging.getLogger(__name__)

health_bp = Blueprint("health", __name__)


@health_bp.route("/healthz")
def health_check():
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT 1;")
        cursor.fetchone()
        return jsonify(
            {
                "status": "healthy",
                "database": "connected",
                "pod_name": os.environ.get("HOSTNAME", "unknown-pod"),
            }
        ), 200
    except Exception as exc:
        logger.error("Health check failed: %s", exc)
        return jsonify({"status": "unhealthy", "reason": str(exc)}), 500
    finally:
        if cursor:
            cursor.close()
        if conn:
            release_db_connection(conn)
