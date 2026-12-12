import pytest

from odevtakip import create_app

SIFRE = "test1234"


@pytest.fixture
def app(tmp_path):
    return create_app(
        {
            "TESTING": True,
            "SQLITE_PATH": str(tmp_path / "test.db"),
            "SEED_DEMO": True,
            "DEMO_PASSWORD": SIFRE,
            "SECRET_KEY": "test-anahtari",
            "LOGIN_MAX_ATTEMPTS": 3,
            "LOGIN_WINDOW_SECONDS": 60,
            "LOG_LEVEL": "WARNING",
        }
    )


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def giris():
    """giris(client, 'ogretmen', 'ogretmen') -> yanıt"""

    def _giris(client, kullanici, rol, sifre=SIFRE):
        return client.post("/api/giris", json={"kullanici": kullanici, "rol": rol, "sifre": sifre})

    return _giris


@pytest.fixture
def ogretmen(client, giris):
    assert giris(client, "ogretmen", "ogretmen").status_code == 200
    return client


@pytest.fixture
def ogrenci(app, giris):
    c = app.test_client()
    assert giris(c, "ayse", "ogrenci").status_code == 200
    return c
