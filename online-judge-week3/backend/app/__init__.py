from flask import Flask
from dotenv import load_dotenv

load_dotenv()


def create_app():
    app = Flask(__name__)

    app.config["MAX_CONTENT_LENGTH"] = 110 * 1024

    from .routes import api
    app.register_blueprint(api)

    return app