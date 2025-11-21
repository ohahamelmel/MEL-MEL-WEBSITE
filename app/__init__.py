from flask import Flask
from dotenv import load_dotenv
from .db import init_db


def create_app() -> Flask:
    # Load variables from .env if present
    load_dotenv()
    
    # Import the app from routes (which now contains all the routes)
    from .routes import app
    
    # Configure the app
    app.config.from_mapping(
        SECRET_KEY="a_very_secret_key_for_hikebook_cebu",
    )

    # Initialize DB (ensures connection params are validated early)
    init_db(app)

    return app


# For `python -m flask --app app run` and direct `python run.py`
app = create_app()


