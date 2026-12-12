"""Uygulama ayarları: tamamı ortam değişkenlerinden okunur (12-factor)."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _bool(value, default=False):
    if value is None:
        return default
    return str(value).strip().lower() in ("1", "true", "yes", "on")


def load_config(env=None):
    env = os.environ if env is None else env
    return {
        # Veritabanı: varsayılan SQLite (bulutta ve CI'da ek kurulum gerektirmez)
        "DB_BACKEND": env.get("DB_BACKEND", "sqlite").lower(),
        "SQLITE_PATH": env.get("SQLITE_PATH", os.path.join(ROOT, "data", "odevtakip.db")),
        # Opsiyonel SQL Server ayarları (DB_BACKEND=mssql iken kullanılır)
        "DB_SERVER": env.get("DB_SERVER", "localhost,1433"),
        "DB_NAME": env.get("DB_NAME", "OdevTakip"),
        "DB_USER": env.get("DB_USER", "sa"),
        "DB_PASSWORD": env.get("DB_PASSWORD", ""),
        "DB_DRIVER": env.get("DB_DRIVER", "ODBC Driver 18 for SQL Server"),
        "MSSQL_WAIT_SECONDS": int(env.get("MSSQL_WAIT_SECONDS", "60")),
        # Güvenlik
        "SECRET_KEY": env.get("SECRET_KEY"),
        "COOKIE_SECURE": _bool(env.get("COOKIE_SECURE")),
        "LOGIN_MAX_ATTEMPTS": int(env.get("LOGIN_MAX_ATTEMPTS", "5")),
        "LOGIN_WINDOW_SECONDS": int(env.get("LOGIN_WINDOW_SECONDS", "300")),
        # Başlangıç verisi
        "SEED_DEMO": _bool(env.get("SEED_DEMO"), True),
        "DEMO_PASSWORD": env.get("DEMO_PASSWORD", "1234"),
        # Gözlemlenebilirlik
        "LOG_LEVEL": env.get("LOG_LEVEL", "INFO").upper(),
        "APP_COMMIT": env.get("RENDER_GIT_COMMIT") or env.get("GIT_SHA") or "unknown",
    }
