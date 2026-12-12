"""8. Sınıf Matematik Ödev Takip Sistemi - Flask uygulama fabrikası."""
import logging
import os
import secrets
import sys
import time
from datetime import timedelta

from flask import Flask, g, jsonify, request, session
from werkzeug.exceptions import HTTPException

from .config import ROOT, load_config
from .db import Database
from .routes import bp
from .security import SECURITY_HEADERS, LoginLimiter
from .seed import ensure_seed

__version__ = "1.0.0"
STARTED_AT = time.time()


def _logging_kur(app, seviye):
    for h in list(app.logger.handlers):
        app.logger.removeHandler(h)
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s [%(name)s] %(message)s"))
    app.logger.addHandler(handler)
    app.logger.setLevel(seviye)
    app.logger.propagate = False


def create_app(overrides=None):
    cfg = load_config()
    if overrides:
        cfg.update(overrides)

    app = Flask(__name__, static_folder=os.path.join(ROOT, "static"), static_url_path="")
    _logging_kur(app, cfg["LOG_LEVEL"])

    secret = cfg.get("SECRET_KEY")
    if not secret:
        secret = secrets.token_hex(32)
        app.logger.warning("SECRET_KEY tanımlı değil; geçici anahtar üretildi (yeniden başlatmada oturumlar kapanır).")
    app.config.update(
        SECRET_KEY=secret,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=cfg["COOKIE_SECURE"],
        PERMANENT_SESSION_LIFETIME=timedelta(hours=8),
        APP_COMMIT=cfg["APP_COMMIT"],
        TESTING=bool(cfg.get("TESTING", False)),
    )
    app.json.ensure_ascii = False

    if cfg["COOKIE_SECURE"] and cfg["DEMO_PASSWORD"] == "1234":
        app.logger.warning("Üretim ortamında varsayılan DEMO_PASSWORD (1234) kullanılıyor; değiştirin.")

    db = Database(cfg)
    db.init_schema()
    ensure_seed(db, cfg, app.logger)
    app.extensions["odevtakip_db"] = db
    app.extensions["odevtakip_limiter"] = LoginLimiter(cfg["LOGIN_MAX_ATTEMPTS"], cfg["LOGIN_WINDOW_SECONDS"])
    app.register_blueprint(bp)

    @app.before_request
    def _baslat():
        g.t0 = time.perf_counter()

    @app.after_request
    def _bitir(resp):
        ms = (time.perf_counter() - g.get("t0", time.perf_counter())) * 1000
        seviye = logging.DEBUG if request.path == "/health" else logging.INFO
        app.logger.log(
            seviye, "%s %s -> %s %.0fms user=%s", request.method, request.path, resp.status_code, ms, session.get("kid", "-")
        )
        for ad, deger in SECURITY_HEADERS.items():
            resp.headers.setdefault(ad, deger)
        return resp

    @app.errorhandler(Exception)
    def _hata(err):
        if isinstance(err, HTTPException):
            if request.path.startswith("/api/"):
                return jsonify(hata=err.description), err.code
            return err
        app.logger.exception("beklenmeyen hata")
        return jsonify(hata="Sunucu hatası."), 500

    app.logger.info("Uygulama başlatıldı sürüm=%s arka_uç=%s", __version__, db.backend)
    return app
