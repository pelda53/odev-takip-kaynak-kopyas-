"""Başlangıç verisi: öğretmen hesabı ve (isteğe bağlı) 8. sınıf matematik örnek ödevleri."""
from datetime import date, timedelta

from werkzeug.security import generate_password_hash

OGRENCILER = [
    ("Ayşe Yılmaz", "ayse"), ("Mehmet Kaya", "mehmet"), ("Zeynep Demir", "zeynep"),
    ("Can Şahin", "can"), ("Elif Aydın", "elif"), ("Burak Çelik", "burak"),
]

ODEVLER = [
    ("EBOB - EKOK problemleri", "Çarpanlar ve Katlar", "Kitaptaki 1-20 arası sorular", -10, "tamam"),
    ("Sütun ve daire grafiği yorumlama", "Veri Analizi", "Verilen tabloları grafiğe dök", -5, "tamam"),
    ("Eşitsizlik çözüm kümesi", "Eşitsizlikler", "Sayı doğrusunda gösterim çalışması", -3, "tamam"),
    ("Karekök hesaplama alıştırmaları", "Kareköklü İfadeler", "Tam kare sayılar ve karekök tahmini", 2, "devam"),
    ("Özdeşlikler ile çarpanlara ayırma", "Cebirsel İfadeler ve Özdeşlikler", "Tam kare ve iki kare farkı", 4, "devam"),
    ("Doğrusal denklem grafikleri", "Doğrusal Denklemler", "Eğim hesaplama ve grafik çizimi", -1, "devam"),
    ("Bilimsel gösterim problemleri", "Üslü İfadeler", "Büyük ve küçük sayıları yazma", 9, "yeni"),
    ("Olasılık deneyi raporu", "Basit Olayların Olma Olasılığı", "Zar ve para atma deneyi", 12, "yeni"),
    ("Üçgen eşitsizliği soruları", "Üçgenler", "Kenar uzunluğu aralıkları", 15, "yeni"),
    ("Prizma ve silindir hacmi", "Geometrik Cisimler", "Hacim ve yüzey alanı soruları", 18, "yeni"),
]


def ensure_seed(db, cfg, log):
    """Öğretmen yoksa oluşturur; SEED_DEMO açıksa ve veri boşsa örnek veriyi ekler."""
    sifre_hash = generate_password_hash(cfg["DEMO_PASSWORD"])
    with db.session() as s:
        ogretmen = s.one("SELECT Id FROM Kullanicilar WHERE Rol = 'ogretmen'")
        if ogretmen is None:
            ogretmen_id = s.insert(
                "INSERT INTO Kullanicilar (AdSoyad, KullaniciAdi, SifreHash, Rol) VALUES (?,?,?,'ogretmen')",
                ("Matematik Öğretmeni", "ogretmen", sifre_hash),
            )
            log.info("Varsayılan öğretmen hesabı oluşturuldu (kullanıcı adı: ogretmen)")
        else:
            ogretmen_id = ogretmen["Id"]

        bos = s.one("SELECT Id FROM Odevler") is None and s.one(
            "SELECT Id FROM Kullanicilar WHERE Rol = 'ogrenci'"
        ) is None
        if not (cfg["SEED_DEMO"] and bos):
            return

        ogrenci_idleri = [
            s.insert(
                "INSERT INTO Kullanicilar (AdSoyad, KullaniciAdi, SifreHash, Rol) VALUES (?,?,?,'ogrenci')",
                (ad, kadi, sifre_hash),
            )
            for ad, kadi in OGRENCILER
        ]
        for i, (baslik, konu, aciklama, gun, tur) in enumerate(ODEVLER):
            tarih = (date.today() + timedelta(days=gun)).isoformat()
            odev_id = s.insert(
                "INSERT INTO Odevler (Baslik, Konu, Aciklama, TeslimTarihi, OlusturanId) VALUES (?,?,?,?,?)",
                (baslik, konu, aciklama, tarih, ogretmen_id),
            )
            for j, ogr_id in enumerate(ogrenci_idleri):
                ilerleme, teslim = 0, 0
                if tur == "tamam":
                    ilerleme, teslim = (7, 0) if (i == 0 and j == len(ogrenci_idleri) - 1) else (10, 1)
                elif tur == "devam":
                    ilerleme = 2 + ((i + j * 2) % 7)
                s.execute(
                    "INSERT INTO Ilerlemeler (OdevId, OgrenciId, Ilerleme, Teslim) VALUES (?,?,?,?)",
                    (odev_id, ogr_id, ilerleme, teslim),
                )
        log.info("Örnek veriler eklendi (%d öğrenci, %d ödev)", len(OGRENCILER), len(ODEVLER))
