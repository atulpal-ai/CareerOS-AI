"""CareerOS AI - production-oriented Flask application factory."""
from __future__ import annotations

import logging
import os
import secrets
from logging.handlers import RotatingFileHandler
from pathlib import Path

from flask import Flask, jsonify, session
from werkzeug.middleware.proxy_fix import ProxyFix

from database.db import init_db
from routes.auth import auth_bp
from routes.main import main_bp
from routes.resume import resume_bp
from routes.placement import placement_bp
from routes.api import api_bp

BASE_DIR = Path(__file__).resolve().parent


def _configure_logging(app: Flask) -> None:
    log_dir = BASE_DIR / "logs"
    log_dir.mkdir(exist_ok=True)
    handler = RotatingFileHandler(log_dir / "careeros.log", maxBytes=2_000_000, backupCount=5, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s"))
    handler.setLevel(logging.INFO)
    app.logger.addHandler(handler)
    app.logger.setLevel(logging.INFO)


def _secret_key() -> str:
    env = os.getenv("CAREEROS_SECRET_KEY")
    if env:
        return env
    path = BASE_DIR / "instance" / "secret.key"   # persisted so sessions survive restarts and workers agree
    path.parent.mkdir(exist_ok=True)
    if path.exists():
        return path.read_text().strip()
    key = secrets.token_hex(32); path.write_text(key)
    return key


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__, static_folder="assets", static_url_path="/assets", template_folder="templates")
    app.config.from_mapping(
        SECRET_KEY=_secret_key(),
        DATABASE_PATH=os.getenv("CAREEROS_DATABASE_PATH", str(BASE_DIR / "database" / "careeros.db")),
        UPLOAD_FOLDER=os.getenv("CAREEROS_UPLOAD_FOLDER", str(BASE_DIR / "uploads")),
        MAX_CONTENT_LENGTH=int(os.getenv("CAREEROS_MAX_UPLOAD_MB", "10")) * 1024 * 1024,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE=os.getenv("CAREEROS_SESSION_SAMESITE", "Lax"),
        SESSION_COOKIE_SECURE=os.getenv("CAREEROS_SESSION_SECURE", "0") == "1",
        PREFERRED_URL_SCHEME="https",
    )
    if test_config:
        app.config.update(test_config)

    Path(app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)
    init_db(app.config["DATABASE_PATH"])
    _configure_logging(app)
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(resume_bp)
    app.register_blueprint(placement_bp)
    app.register_blueprint(api_bp)

    @app.context_processor
    def inject_csrf():
        token = session.get("csrf_token")
        if not token:
            token = secrets.token_urlsafe(32)
            session["csrf_token"] = token
        return {"csrf_token": token}

    @app.errorhandler(413)
    def request_too_large(_error):
        return jsonify(error="Uploaded file is too large. Maximum size is 10 MB."), 413

    @app.errorhandler(404)
    def not_found(_error):
        return render_error_page("The requested page was not found.", 404)

    @app.errorhandler(500)
    def server_error(error):
        app.logger.exception("Unhandled application error: %s", error)
        return render_error_page("Something went wrong. Please try again.", 500)

    def health_payload():
        from database.db import fetch_one
        from services.ml_service import prediction_service
        try:
            fetch_one("SELECT 1")
            db_ok = True
        except Exception:
            db_ok = False
        return {"status": "healthy" if db_ok and prediction_service.available else "degraded", "database": db_ok, "ml_model": prediction_service.available}

    @app.get("/health")
    def health():
        payload = health_payload()
        return jsonify(payload), 200 if payload["status"] == "healthy" else 503

    return app


def render_error_page(message: str, code: int):
    from flask import render_template
    return render_template("error.html", message=message, code=code), code


app = create_app()

if __name__ == "__main__":
    app.run(host=os.getenv("HOST", "127.0.0.1"), port=int(os.getenv("PORT", "5000")), debug=os.getenv("FLASK_DEBUG", "0") == "1")
