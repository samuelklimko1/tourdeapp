from flask import Flask
from flask_cors import CORS

from .config import Config
from .extensions import db
from .routes import product_bp
from .stop_seed import seed_stops
from .stops import stops_bp
from .team import seed_team, team_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    # Allow a frontend dev server on another port (e.g. localhost:3000) to call the API.
    CORS(app)

    app.register_blueprint(product_bp, url_prefix="/api/product")
    app.register_blueprint(stops_bp, url_prefix="/api/v1/stops")
    app.register_blueprint(team_bp, url_prefix="/api/v1")

    @app.get("/api/v1/health")
    def health():
        return {"status": "ok"}

    with app.app_context():
        db.create_all()
        seed_team()
        seed_stops()

    return app
