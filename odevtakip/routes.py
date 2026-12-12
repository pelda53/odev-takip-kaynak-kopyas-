"""HTTP uç noktaları: kimlik doğrulama, ödevler, ilerleme ve health check."""
import time
from datetime import date
from functools import wraps

from flask import Blueprint, current_app, jsonify, request, session
from werkzeug.security import check_password_hash, generate_password_hash

from .db import iso

bp = Blueprint("api", __name__)


def _db():
    return current_app.extensions["odevtakip_db"]


def _limiter():
    return current_app.extensions["odevtakip_limiter"]


def _log():
    return current_app.logger


def gerekli(rol=None):
    def dekor(f):
        @wraps(f)
        def sarmal(*args, **kwargs):
            if "kid" not in session:
                return jsonify(hata="Önce giriş yapmalısın."), 401
            if rol and session.get("rol") != rol:
                _log().warning("yetkisiz erişim user=%s rol=%s yol=%s", session["kid"], session.get("rol"), request.path)
                return jsonify(hata="Bu işlem için yetkin yok."), 403
            return f(*args, **kwargs)

        return sarmal

    return dekor


def _kullanici_json(row):
    return {"id": row["Id"], "ad": row["AdSoyad"], "kullanici": row["KullaniciAdi"], "rol": row["Rol"]}


def _oturum_ac(row):
    session.clear()
    session.permanent = True
    session["kid"] = row["Id"]
    session["rol"] = row["Rol"]


# ---------- Sayfa ve sağlık ----------
@bp.get("/")
def anasayfa():
    return current_app.send_static_file("index.html")


@bp.get("/health")
def health():
    from . import __version__, STARTED_AT

    try:
        _db().ping()
        db_ok = True
    except Exception:
        _log().exception("health: veritabanı kontrolü başarısız")
        db_ok = False
    body = {
        "status": "ok" if db_ok else "degraded",
        "database": "ok" if db_ok else "error",
        "backend": _db().backend,
        "version": __version__,
        "commit": current_app.config["APP_COMMIT"],
        "uptime_seconds": int(time.time() - STARTED_AT),
    }
    return jsonify(body), 200 if db_ok else 503


# ---------- Kimlik doğrulama ----------
@bp.post("/api/giris")
def giris():
    v = request.get_json(silent=True) or {}
    kadi = (v.get("kullanici") or "").strip().lower()
    anahtar = "%s|%s" % (request.remote_addr, kadi)
    if _limiter().blocked(anahtar):
        _log().warning("giriş engellendi (çok fazla deneme) kullanici=%s", kadi)
        return jsonify(hata="Çok fazla hatalı deneme. Birkaç dakika sonra tekrar dene."), 429
    with _db().session() as s:
        row = s.one(
            "SELECT Id, AdSoyad, KullaniciAdi, SifreHash, Rol FROM Kullanicilar WHERE KullaniciAdi = ? AND Rol = ?",
            (kadi, v.get("rol")),
        )
    if not row or not check_password_hash(row["SifreHash"], v.get("sifre") or ""):
        _limiter().fail(anahtar)
        _log().warning("giriş başarısız kullanici=%s", kadi)
        return jsonify(hata="Kullanıcı adı veya şifre hatalı."), 401
    _limiter().reset(anahtar)
    _oturum_ac(row)
    _log().info("giriş başarılı kullanici=%s rol=%s", kadi, row["Rol"])
    return jsonify(kullanici=_kullanici_json(row))


@bp.post("/api/kayit")
def kayit():
    v = request.get_json(silent=True) or {}
    ad = (v.get("ad") or "").strip()
    kadi = (v.get("kullanici") or "").strip().lower()
    sifre = v.get("sifre") or ""
    if not ad:
        return jsonify(hata="Lütfen ad soyad gir."), 400
    if len(kadi) < 3:
        return jsonify(hata="Kullanıcı adı en az 3 karakter olmalı."), 400
    if len(sifre) < 4:
        return jsonify(hata="Şifre en az 4 karakter olmalı."), 400
    try:
        with _db().session() as s:
            if s.one("SELECT Id FROM Kullanicilar WHERE KullaniciAdi = ?", (kadi,)):
                return jsonify(hata="Bu kullanıcı adı zaten alınmış."), 409
            yeni_id = s.insert(
                "INSERT INTO Kullanicilar (AdSoyad, KullaniciAdi, SifreHash, Rol) VALUES (?,?,?,'ogrenci')",
                (ad[:100], kadi[:50], generate_password_hash(sifre)),
            )
            row = s.one("SELECT Id, AdSoyad, KullaniciAdi, Rol FROM Kullanicilar WHERE Id = ?", (yeni_id,))
    except _db().integrity_errors:
        return jsonify(hata="Bu kullanıcı adı zaten alınmış."), 409
    _oturum_ac(row)
    _log().info("yeni öğrenci kaydı kullanici=%s", kadi)
    return jsonify(kullanici=_kullanici_json(row)), 201


@bp.post("/api/cikis")
def cikis():
    session.clear()
    return jsonify(tamam=True)


@bp.get("/api/ben")
@gerekli()
def ben():
    with _db().session() as s:
        row = s.one("SELECT Id, AdSoyad, KullaniciAdi, Rol FROM Kullanicilar WHERE Id = ?", (session["kid"],))
    if not row:
        session.clear()
        return jsonify(hata="Oturum geçersiz."), 401
    return jsonify(kullanici=_kullanici_json(row))


# ---------- Veri ----------
@bp.get("/api/veri")
@gerekli()
def veri():
    with _db().session() as s:
        odevler = [
            {
                "id": r["Id"], "baslik": r["Baslik"], "konu": r["Konu"],
                "aciklama": r["Aciklama"] or "", "tarih": iso(r["TeslimTarihi"]),
            }
            for r in s.query("SELECT Id, Baslik, Konu, Aciklama, TeslimTarihi FROM Odevler ORDER BY TeslimTarihi, Id")
        ]
        if session["rol"] == "ogretmen":
            ogrenciler = [
                {"id": r["Id"], "ad": r["AdSoyad"]}
                for r in s.query("SELECT Id, AdSoyad FROM Kullanicilar WHERE Rol = 'ogrenci' ORDER BY AdSoyad")
            ]
            satirlar = s.query("SELECT OdevId, OgrenciId, Ilerleme, Teslim FROM Ilerlemeler")
        else:
            ogrenciler = []
            satirlar = s.query(
                "SELECT OdevId, OgrenciId, Ilerleme, Teslim FROM Ilerlemeler WHERE OgrenciId = ?", (session["kid"],)
            )
    ilerlemeler = {
        "%s_%s" % (r["OdevId"], r["OgrenciId"]): {"ilerleme": int(r["Ilerleme"]), "teslim": bool(r["Teslim"])}
        for r in satirlar
    }
    return jsonify(odevler=odevler, ogrenciler=ogrenciler, ilerlemeler=ilerlemeler)


# ---------- Ödev işlemleri (öğretmen) ----------
def _odev_verisi():
    v = request.get_json(silent=True) or {}
    baslik = (v.get("baslik") or "").strip()
    konu = (v.get("konu") or "").strip()
    aciklama = (v.get("aciklama") or "").strip()
    try:
        tarih = date.fromisoformat(v.get("tarih") or "")
    except (TypeError, ValueError):
        return None, "Geçerli bir teslim tarihi gir."
    if not baslik or not konu:
        return None, "Başlık ve konu zorunludur."
    return (baslik[:200], konu[:100], aciklama[:500], tarih.isoformat()), None


@bp.post("/api/odev")
@gerekli("ogretmen")
def odev_ekle():
    degerler, hata = _odev_verisi()
    if hata:
        return jsonify(hata=hata), 400
    with _db().session() as s:
        yeni_id = s.insert(
            "INSERT INTO Odevler (Baslik, Konu, Aciklama, TeslimTarihi, OlusturanId) VALUES (?,?,?,?,?)",
            degerler + (session["kid"],),
        )
    _log().info("ödev eklendi id=%s baslik=%r", yeni_id, degerler[0])
    return jsonify(id=yeni_id), 201


@bp.put("/api/odev/<int:odev_id>")
@gerekli("ogretmen")
def odev_guncelle(odev_id):
    degerler, hata = _odev_verisi()
    if hata:
        return jsonify(hata=hata), 400
    with _db().session() as s:
        if not s.one("SELECT Id FROM Odevler WHERE Id = ?", (odev_id,)):
            return jsonify(hata="Ödev bulunamadı."), 404
        s.execute(
            "UPDATE Odevler SET Baslik = ?, Konu = ?, Aciklama = ?, TeslimTarihi = ? WHERE Id = ?",
            degerler + (odev_id,),
        )
    _log().info("ödev güncellendi id=%s", odev_id)
    return jsonify(tamam=True)


@bp.delete("/api/odev/<int:odev_id>")
@gerekli("ogretmen")
def odev_sil(odev_id):
    with _db().session() as s:
        silinen = s.execute("DELETE FROM Odevler WHERE Id = ?", (odev_id,))
    if not silinen:
        return jsonify(hata="Ödev bulunamadı."), 404
    _log().info("ödev silindi id=%s", odev_id)
    return jsonify(tamam=True)


# ---------- İlerleme (öğrenci) ----------
@bp.put("/api/ilerleme/<int:odev_id>")
@gerekli("ogrenci")
def ilerleme_kaydet(odev_id):
    v = request.get_json(silent=True) or {}
    try:
        ilerleme = max(0, min(10, int(v.get("ilerleme", 0))))
    except (TypeError, ValueError):
        return jsonify(hata="İlerleme 0 ile 10 arasında olmalı."), 400
    teslim = 1 if v.get("teslim") else 0
    if teslim:
        ilerleme = 10
    ogrenci = session["kid"]
    with _db().session() as s:
        if not s.one("SELECT Id FROM Odevler WHERE Id = ?", (odev_id,)):
            return jsonify(hata="Ödev bulunamadı."), 404
        guncellenen = s.execute(
            "UPDATE Ilerlemeler SET Ilerleme = ?, Teslim = ?, GuncellemeTarihi = CURRENT_TIMESTAMP "
            "WHERE OdevId = ? AND OgrenciId = ?",
            (ilerleme, teslim, odev_id, ogrenci),
        )
        if not guncellenen:
            s.execute(
                "INSERT INTO Ilerlemeler (OdevId, OgrenciId, Ilerleme, Teslim) VALUES (?,?,?,?)",
                (odev_id, ogrenci, ilerleme, teslim),
            )
    _log().info("ilerleme kaydedildi odev=%s ogrenci=%s ilerleme=%s teslim=%s", odev_id, ogrenci, ilerleme, teslim)
    return jsonify(tamam=True)
