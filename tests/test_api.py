"""Otomatik birim/entegrasyon testleri (pytest).

Her test, geçici bir SQLite dosyası üzerinde sıfırdan oluşturulan uygulamayı kullanır.
"""
from datetime import date, timedelta

YARIN = (date.today() + timedelta(days=1)).isoformat()


def yeni_odev(**ek):
    veri = {"baslik": "Üslü ifadeler testi", "konu": "Üslü İfadeler", "tarih": YARIN, "aciklama": "Sayfa 40"}
    veri.update(ek)
    return veri


# ---------- Sağlık ve genel ----------
def test_health_endpoint_reports_ok(client):
    r = client.get("/health")
    assert r.status_code == 200
    body = r.get_json()
    assert body["status"] == "ok"
    assert body["database"] == "ok"
    assert body["backend"] == "sqlite"
    assert "uptime_seconds" in body and "version" in body


def test_index_page_is_served(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "Matematik" in r.get_data(as_text=True)


def test_security_headers_present(client):
    r = client.get("/health")
    assert r.headers["X-Content-Type-Options"] == "nosniff"
    assert r.headers["X-Frame-Options"] == "DENY"
    assert "default-src 'self'" in r.headers["Content-Security-Policy"]


def test_unknown_api_route_returns_json_404(client):
    r = client.get("/api/yok")
    assert r.status_code == 404
    assert "hata" in r.get_json()


# ---------- Kimlik doğrulama ----------
def test_teacher_login_success(client, giris):
    r = giris(client, "ogretmen", "ogretmen")
    assert r.status_code == 200
    assert r.get_json()["kullanici"]["rol"] == "ogretmen"
    assert client.get("/api/ben").status_code == 200


def test_login_wrong_password_rejected(client, giris):
    r = giris(client, "ogretmen", "ogretmen", sifre="yanlis")
    assert r.status_code == 401


def test_login_role_mismatch_rejected(client, giris):
    # Öğrenci hesabıyla öğretmen girişi yapılamaz
    assert giris(client, "ayse", "ogretmen").status_code == 401


def test_login_is_rate_limited_after_repeated_failures(client, giris):
    for _ in range(3):
        assert giris(client, "ogretmen", "ogretmen", sifre="yanlis").status_code == 401
    # Doğru şifre bile engellenir
    assert giris(client, "ogretmen", "ogretmen").status_code == 429


def test_unauthenticated_requests_are_rejected(client):
    assert client.get("/api/veri").status_code == 401
    assert client.get("/api/ben").status_code == 401
    assert client.post("/api/odev", json=yeni_odev()).status_code == 401


def test_logout_ends_session(ogretmen):
    assert ogretmen.post("/api/cikis").status_code == 200
    assert ogretmen.get("/api/veri").status_code == 401


def test_register_student_and_login(client, giris):
    r = client.post("/api/kayit", json={"ad": "Deniz Arı", "kullanici": "Deniz", "sifre": "abcd1"})
    assert r.status_code == 201
    assert r.get_json()["kullanici"]["rol"] == "ogrenci"
    client.post("/api/cikis")
    assert giris(client, "deniz", "ogrenci", sifre="abcd1").status_code == 200


def test_register_duplicate_and_validation(client):
    assert client.post("/api/kayit", json={"ad": "X", "kullanici": "ayse", "sifre": "abcd"}).status_code == 409
    assert client.post("/api/kayit", json={"ad": "", "kullanici": "yeni1", "sifre": "abcd"}).status_code == 400
    assert client.post("/api/kayit", json={"ad": "A", "kullanici": "ab", "sifre": "abcd"}).status_code == 400
    assert client.post("/api/kayit", json={"ad": "A", "kullanici": "yeni1", "sifre": "123"}).status_code == 400


def test_passwords_are_stored_hashed(app):
    with app.extensions["odevtakip_db"].session() as s:
        satir = s.one("SELECT SifreHash FROM Kullanicilar WHERE KullaniciAdi = 'ogretmen'")
    assert satir["SifreHash"] != "test1234"
    assert satir["SifreHash"].startswith(("scrypt:", "pbkdf2:"))


# ---------- Ödev yönetimi (öğretmen) ----------
def test_teacher_can_create_update_and_delete_homework(ogretmen):
    r = ogretmen.post("/api/odev", json=yeni_odev())
    assert r.status_code == 201
    odev_id = r.get_json()["id"]

    veri = ogretmen.get("/api/veri").get_json()
    assert any(o["id"] == odev_id and o["baslik"] == "Üslü ifadeler testi" for o in veri["odevler"])

    r = ogretmen.put("/api/odev/%d" % odev_id, json=yeni_odev(baslik="Güncellendi"))
    assert r.status_code == 200
    veri = ogretmen.get("/api/veri").get_json()
    assert next(o for o in veri["odevler"] if o["id"] == odev_id)["baslik"] == "Güncellendi"

    assert ogretmen.delete("/api/odev/%d" % odev_id).status_code == 200
    veri = ogretmen.get("/api/veri").get_json()
    assert all(o["id"] != odev_id for o in veri["odevler"])
    assert ogretmen.delete("/api/odev/%d" % odev_id).status_code == 404


def test_homework_validation_errors(ogretmen):
    assert ogretmen.post("/api/odev", json=yeni_odev(baslik="")).status_code == 400
    assert ogretmen.post("/api/odev", json=yeni_odev(tarih="31-12-2026")).status_code == 400
    assert ogretmen.post("/api/odev", json=yeni_odev(konu="")).status_code == 400


def test_student_cannot_manage_homework(ogrenci):
    assert ogrenci.post("/api/odev", json=yeni_odev()).status_code == 403
    assert ogrenci.put("/api/odev/1", json=yeni_odev()).status_code == 403
    assert ogrenci.delete("/api/odev/1").status_code == 403


# ---------- İlerleme takibi (öğrenci) ----------
def test_student_progress_is_saved_and_clamped(ogrenci):
    odev_id = ogrenci.get("/api/veri").get_json()["odevler"][-1]["id"]  # en uzak, henüz başlanmamış ödev

    assert ogrenci.put("/api/ilerleme/%d" % odev_id, json={"ilerleme": 4}).status_code == 200
    veri = ogrenci.get("/api/veri").get_json()
    assert [v for k, v in veri["ilerlemeler"].items() if k.startswith("%d_" % odev_id)][0] == {"ilerleme": 4, "teslim": False}

    ogrenci.put("/api/ilerleme/%d" % odev_id, json={"ilerleme": 99})
    ogrenci.put("/api/ilerleme/%d" % odev_id, json={"ilerleme": -5})
    veri = ogrenci.get("/api/veri").get_json()
    assert [v for k, v in veri["ilerlemeler"].items() if k.startswith("%d_" % odev_id)][0]["ilerleme"] == 0


def test_submitting_sets_progress_to_ten(ogrenci):
    odev_id = ogrenci.get("/api/veri").get_json()["odevler"][-1]["id"]
    assert ogrenci.put("/api/ilerleme/%d" % odev_id, json={"ilerleme": 3, "teslim": True}).status_code == 200
    veri = ogrenci.get("/api/veri").get_json()
    kayit = [v for k, v in veri["ilerlemeler"].items() if k.startswith("%d_" % odev_id)][0]
    assert kayit == {"ilerleme": 10, "teslim": True}


def test_progress_for_unknown_homework_returns_404(ogrenci):
    assert ogrenci.put("/api/ilerleme/9999", json={"ilerleme": 5}).status_code == 404


def test_progress_rejects_non_numeric_value(ogrenci):
    assert ogrenci.put("/api/ilerleme/1", json={"ilerleme": "abc"}).status_code == 400


def test_teacher_cannot_update_student_progress(ogretmen):
    assert ogretmen.put("/api/ilerleme/1", json={"ilerleme": 5}).status_code == 403


def test_student_sees_only_own_progress_teacher_sees_all(app, ogretmen, ogrenci):
    ogr_veri = ogrenci.get("/api/veri").get_json()
    og_veri = ogretmen.get("/api/veri").get_json()
    assert ogr_veri["ogrenciler"] == []                      # öğrenci diğer öğrencileri göremez
    assert len(og_veri["ogrenciler"]) == 6                    # öğretmen tüm sınıfı görür
    ogr_ids = {k.split("_")[1] for k in ogr_veri["ilerlemeler"]}
    assert len(ogr_ids) == 1                                  # yalnızca kendi kayıtları
    assert len(og_veri["ilerlemeler"]) > len(ogr_veri["ilerlemeler"])


def test_deleting_homework_removes_its_progress(app, ogretmen):
    odev_id = ogretmen.get("/api/veri").get_json()["odevler"][0]["id"]
    ogretmen.delete("/api/odev/%d" % odev_id)
    with app.extensions["odevtakip_db"].session() as s:
        kalan = s.one("SELECT COUNT(*) AS n FROM Ilerlemeler WHERE OdevId = ?", (odev_id,))
    assert kalan["n"] == 0
