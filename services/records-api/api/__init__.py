import logging

from flask import Flask

from api.config import Config
from api.routes import health_bp, records_bp

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(levelname)s in %(module)s: %(message)s",
)


def create_app():
    Config.validate()
    application = Flask(__name__)
    application.register_blueprint(records_bp)
    application.register_blueprint(health_bp)
    return application
