import logging
import os
import sys

logger = logging.getLogger(__name__)


class Config:
    DB_HOST = os.environ.get("DB_HOST", "db-service")
    DB_PORT = os.environ.get("DB_PORT", "5432")
    DB_NAME = os.environ.get("DB_NAME", "products_db")
    DB_USER = os.environ.get("DB_USER", "postgres")
    DB_PASSWORD = os.environ.get("DB_PASSWORD")

    @classmethod
    def validate(cls):
        if not cls.DB_PASSWORD:
            logger.error("DB_PASSWORD environment variable not set!")
            sys.exit(1)
