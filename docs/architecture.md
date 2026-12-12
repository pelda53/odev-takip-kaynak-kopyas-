# Mimari

## Genel görünüm

```mermaid
flowchart LR
    T[Öğretmen / Öğrenci<br/>Tarayıcı] -- HTTPS --> R[Render PaaS<br/>Docker konteyneri]
    subgraph Konteyner
        G[gunicorn] --> F[Flask: odevtakip]
        F --> D[(SQLite<br/>/data/odevtakip.db)]
    end
    R --- G
    GH[GitHub<br/>depo + Kanban] -- push --> A[GitHub Actions<br/>test, docker build]
    A -- imaj --> GHCR[(GHCR)]
    A -- deploy hook --> R
    A -- /health doğrulama --> R
```

Uygulama tek bir Flask sürecidir. Arayüz (`static/index.html`) JSON API'yi `fetch` ile çağırır; sayfa sunucu tarafında şablonlanmaz.

## Katmanlar

| Katman | Dosya | Sorumluluk |
|---|---|---|
| Arayüz | `static/index.html` | Giriş ekranı, Kanban panoları, istatistikler; yalnızca API ile konuşur |
| HTTP/API | `odevtakip/routes.py` | Uç noktalar, rol denetimi (`gerekli`), doğrulama, günlükleme |
| Uygulama fabrikası | `odevtakip/__init__.py` | Ayarlar, oturum çerezi, günlükleme, güvenlik başlıkları, hata yakalama |
| Güvenlik | `odevtakip/security.py` | Giriş denemesi sınırlayıcı, güvenlik başlıkları |
| Veri erişimi | `odevtakip/db.py` | SQLite (varsayılan) ve SQL Server için ortak `?` parametreli sorgu arayüzü |
| Başlangıç verisi | `odevtakip/seed.py` | Öğretmen hesabı ve 8. sınıf matematik örnek ödevleri |
| Ayarlar | `odevtakip/config.py` | Tüm ayarlar ortam değişkenlerinden |

## Veri modeli

```mermaid
erDiagram
    Kullanicilar ||--o{ Odevler : "olusturur (OlusturanId)"
    Kullanicilar ||--o{ Ilerlemeler : "ogrenci (OgrenciId)"
    Odevler ||--o{ Ilerlemeler : "icerir (OdevId, ON DELETE CASCADE)"

    Kullanicilar {
        int Id PK
        text AdSoyad
        text KullaniciAdi UK
        text SifreHash
        text Rol "ogretmen | ogrenci"
        datetime OlusturmaTarihi
    }
    Odevler {
        int Id PK
        text Baslik
        text Konu
        text Aciklama
        date TeslimTarihi
        int OlusturanId FK
    }
    Ilerlemeler {
        int OdevId PK,FK
        int OgrenciId PK,FK
        int Ilerleme "0-10"
        bool Teslim
        datetime GuncellemeTarihi
    }
```

Öğrencinin bir ödev için kaydı yoksa ilerleme 0 sayılır; ilk güncellemede satır oluşturulur (UPDATE, etkilenen satır yoksa INSERT).

## API ve yetkilendirme

| Uç nokta | Öğretmen | Öğrenci | Anonim |
|---|---|---|---|
| `GET /health` | ✔ | ✔ | ✔ |
| `POST /api/giris`, `/api/kayit` | – | – | ✔ |
| `GET /api/veri` | tüm sınıf | yalnızca kendi ilerlemesi | 401 |
| `POST/PUT/DELETE /api/odev…` | ✔ | 403 | 401 |
| `PUT /api/ilerleme/<id>` | 403 | ✔ (kendi kaydı) | 401 |

Oturum, imzalı çerezde (`kid`, `rol`) tutulur. Öğrenci kimliği her zaman oturumdan alınır; istekten alınmaz, bu yüzden bir öğrenci başkasının kaydını değiştiremez.

## Dağıtım ve DevOps akışı

1. Geliştirici feature dalında çalışır, Pull Request açar.
2. **CI** (`.github/workflows/ci.yml`): pytest (Python 3.12 ve 3.13), kapsam raporu; ardından Docker imajı derlenir, konteyner çalıştırılıp `/health` doğrulanır.
3. `main` dalına birleşince **CD**: imaj GHCR'ye gönderilir, Render deploy hook tetiklenir, yeni commit sürümü canlı `/health` yanıtında görünene kadar beklenir (smoke test).
4. **İzleme**: `/health` (Render health check de bunu kullanır) ve stdout günlükleri (Render → Logs).

## Tasarım kararları

- **SQLite varsayılan**: yönerge SQLite'ı yeterli sayar; bulutta, CI'da ve Docker'da ek servis gerektirmez. SQL Server isteğe bağlı olarak aynı kodla desteklenir.
- **Tek imaj, çevre değişkeniyle yapılandırma**: aynı imaj yerelde, CI'da ve Render'da çalışır.
- **`--preload` ile gunicorn**: şema kurulumu ve örnek veri yalnızca ana süreçte, bir kez çalışır.
- **Sınırlamalar**: Render ücretsiz planında dosya sistemi kalıcı değildir (SQLite verisi yeniden başlatmada sıfırlanır); giriş sınırlayıcı süreç belleğindedir (süreç başına sayar).
