"""Giriş noktası.

Yerel çalıştırma:   python app.py          (http://localhost:5001)
Üretim (Docker):    gunicorn app:app
"""
import os

from odevtakip import create_app

app = create_app()

if __name__ == "__main__":
    # macOS'te 5000 portunu AirPlay kullandığı için varsayılan 5001
    app.run(
        host=os.getenv("HOST", "127.0.0.1"),
        port=int(os.getenv("PORT", "5001")),
        debug=os.getenv("FLASK_DEBUG") == "1",
    )
