import logging
import threading

from psycopg2 import pool

from api.config import Config

logger = logging.getLogger(__name__)

pool_lock = threading.Lock()
_db_pool = None


def init_db_pool():
    global _db_pool
    if _db_pool is not None:
        return

    with pool_lock:
        if _db_pool is not None:
            return

        try:
            logger.info(
                "Connecting to database at %s:%s/%s as user %s",
                Config.DB_HOST,
                Config.DB_PORT,
                Config.DB_NAME,
                Config.DB_USER,
            )
            _db_pool = pool.SimpleConnectionPool(
                1,
                10,
                host=Config.DB_HOST,
                database=Config.DB_NAME,
                user=Config.DB_USER,
                password=Config.DB_PASSWORD,
                port=Config.DB_PORT,
            )
            logger.info("Database connection pool initialized successfully.")
        except Exception as exc:
            logger.error("Error initializing connection pool: %s", exc)
            raise


def get_db_connection():
    if _db_pool is None:
        init_db_pool()
    return _db_pool.getconn()


def release_db_connection(conn):
    if _db_pool and conn:
        _db_pool.putconn(conn)
