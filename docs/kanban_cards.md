# Kanban kart metinleri

Her kartı GitHub Issue/Project kartında açıp aşağıdaki **Description**, **Acceptance Criteria** ve **Evidence** metinlerini yapıştırın.
Evidence satırlarına gerçek bağlantıları (PR, commit, Actions çalıştırması, ekran görüntüsü) ekleyin.

> `N1…N10`: panonuzda henüz olmayan yeni kartlar (yeni issue olarak açın). `#8*`: panonuzda başlığı görünmeyen 5. Todo kartı olabilir; başlığını kendi kartınıza göre uyarlayın.
> **Durum** sütunu teslim anındaki hedeftir; panoda kartları gerçekten tamamladıkça Done'a taşıyın.

## #4 – GitHub Repository ve Kanban kurulumu
**Kategori:** DevOps · **Hafta:** 1 · **Durum (teslimde):** Done

**Description**
Projenin kaynak kodu için GitHub deposu ve görevleri izleyen Kanban panosu (Todo / In Progress / Done) oluşturulur.

**Acceptance Criteria**
- [ ] Depo oluşturuldu ve README içerir
- [ ] Kanban panosu Todo / In Progress / Done sütunlarıyla kuruldu
- [ ] Tüm proje görevleri panoda kart olarak yer alıyor

**Evidence**
- Depo URL'si ve Kanban URL'si (Project_Links.txt); panonun ekran görüntüsü (evidence/03_agile_kanban)

## #10 – Proje ortamının kurulması
**Kategori:** Software · **Hafta:** 1 · **Durum (teslimde):** Done

**Description**
Geliştirme için gerekli araçlar (Python, Git, editör, Docker) kurulur ve proje klasörü hazırlanır.

**Acceptance Criteria**
- [ ] Python 3 ve Git sürümleri komutla doğrulandı
- [ ] Proje klasörü ve depo yerelde klonlandı

**Evidence**
- python3 --version ve git --version çıktı ekran görüntüsü

## #11 – Python virtual environment ve bağımlılıkların kurulumu
**Kategori:** Software · **Hafta:** 1 · **Durum (teslimde):** Done

**Description**
Sanal ortam (.venv) oluşturulur; requirements.txt ile Flask ve gunicorn kurulur.

**Acceptance Criteria**
- [ ] python3 -m venv .venv çalıştı
- [ ] pip install -r requirements.txt hatasız tamamlandı
- [ ] requirements.txt depoda

**Evidence**
- requirements.txt (depo), pip install çıktısı

## #12 – Flask + SQLite temel yapısının oluşturulması
**Kategori:** Software · **Hafta:** 2 · **Durum (teslimde):** Done

**Description**
Flask uygulama fabrikası (create_app), SQLite veri katmanı ve ilk tablolar (Kullanicilar, Odevler, Ilerlemeler) oluşturulur.

**Acceptance Criteria**
- [ ] python app.py ile uygulama açılıyor
- [ ] SQLite dosyası ve 3 tablo otomatik oluşuyor
- [ ] Örnek 8. sınıf matematik ödevleri yükleniyor

**Evidence**
- odevtakip/__init__.py, odevtakip/db.py; uygulamanın ilk çalışan sürümü commit kaydı

## #5 – DataGrip ile SQLite veritabanı bağlantısı
**Kategori:** Software · **Hafta:** 2 · **Durum (teslimde):** Done

**Description**
data/odevtakip.db dosyasına DataGrip ile bağlanılır; tablolar ve kayıtlar doğrulanır.

**Acceptance Criteria**
- [ ] DataGrip'te SQLite veri kaynağı eklendi
- [ ] 3 tablo ve örnek kayıtlar görüntülendi

**Evidence**
- DataGrip ekran görüntüsü (tablolar + Kullanicilar kayıtları) -> evidence/01_software

## #13 – Ödev ekleme/listeleme/güncelleme/silme özelliklerinin geliştirilmesi
**Kategori:** Software · **Hafta:** 2 · **Durum (teslimde):** Done

**Description**
Öğretmen için ödev CRUD işlemleri: POST/PUT/DELETE /api/odev ve GET /api/veri.

**Acceptance Criteria**
- [ ] Öğretmen ödev ekleyebiliyor, listeleyebiliyor, güncelleyebiliyor, silebiliyor
- [ ] Geçersiz tarih/başlık 400 döndürüyor
- [ ] Öğrenci bu işlemleri yapamıyor (403)

**Evidence**
- tests/test_api.py::test_teacher_can_create_update_and_delete_homework; arayüz ekran görüntüsü

## #9 – Öğrenci Ödev Takip Sistemi – Flask uygulamasının geliştirilmesi (ana kart)
**Kategori:** Software · **Hafta:** 2-3 · **Durum (teslimde):** Done

**Description**
Uygulamanın 5 temel işlevinin (giriş/roller, ödev yönetimi, ilerleme takibi, Kanban görünümü, sınıf istatistikleri) tamamlanması.

**Acceptance Criteria**
- [ ] 5 temel işlev çalışıyor
- [ ] Tüm alt kartlar (#10-#13, N1-N2) Done
- [ ] Canlı demo yapılabiliyor

**Evidence**
- Çalışan uygulama ekran görüntüleri (evidence/01_software); README temel işlevler bölümü

## N1 – Kullanıcı girişi ve rol bazlı yetkilendirme
**Kategori:** Software · **Hafta:** 3 · **Durum (teslimde):** Done

**Description**
Öğretmen ve öğrenci girişi, öğrenci kaydı, oturum yönetimi ve rol kontrolü (401/403).

**Acceptance Criteria**
- [ ] Doğru bilgilerle giriş yapılıyor, yanlışta 401
- [ ] Öğrenci kendi hesabını açabiliyor
- [ ] Öğrenci öğretmen işlemlerine erişemiyor (403)
- [ ] Şifreler özetlenmiş saklanıyor

**Evidence**
- tests/test_api.py (giriş, kayıt, yetki testleri); evidence/04_tests/pytest_sonuc.txt

## N2 – Kanban panosu, ilerleme takibi ve sınıf istatistikleri
**Kategori:** Software · **Hafta:** 3 · **Durum (teslimde):** Done

**Description**
Öğrenci 0-10 ilerleme ve teslim bilgisini girer; öğretmen sınıf ortalamasını ve ödev başına öğrenci durumlarını görür.

**Acceptance Criteria**
- [ ] Öğrenci panosunda sürükle-bırak çalışıyor
- [ ] İlerleme kaydediliyor ve 0-10 aralığına sınırlanıyor
- [ ] Öğretmen ödev başına öğrenci listesini görüyor
- [ ] Öğrenci yalnızca kendi kaydını görüyor

**Evidence**
- tests (ilerleme testleri); ekran görüntüleri: ogrenci_pano.png, ogretmen_pano.png, ogrenci_detay.png

## N3 – Git dallanma ve birleştirme (en az 2 feature branch, PR)
**Kategori:** DevOps · **Hafta:** 3 · **Durum (teslimde):** Done

**Description**
Özellikler feature/* dallarında geliştirilir, Pull Request ile main dalına birleştirilir.

**Acceptance Criteria**
- [ ] En az 2 feature dalı oluşturuldu
- [ ] Dallar PR ile main'e birleştirildi
- [ ] Commit mesajları anlamlı

**Evidence**
- GitHub Pull Requests sayfası ve commit geçmişi (git log --oneline --graph) ekran görüntüsü

## N4 – Otomatik testler (pytest)
**Kategori:** DevOps · **Hafta:** 4 · **Durum (teslimde):** Done

**Description**
API için birim/entegrasyon testleri yazılır (en az 3 gerekli; 23 test yazıldı).

**Acceptance Criteria**
- [ ] En az 3 test çalışıyor
- [ ] Tüm testler başarılı
- [ ] Testler yerelde ve CI'da çalışıyor

**Evidence**
- tests/test_api.py; evidence/04_tests/pytest_sonuc.txt

## #7 – CI/CD ve GitHub Actions
**Kategori:** DevOps · **Hafta:** 4 · **Durum (teslimde):** Done

**Description**
.github/workflows/ci.yml: her push/PR'da testleri çalıştırır; main'de Docker derlemesi ve dağıtım adımlarını yürütür.

**Acceptance Criteria**
- [ ] Workflow depoda
- [ ] Push/PR'da testler otomatik çalışıyor
- [ ] Başarılı pipeline çalıştırması kaydı var

**Evidence**
- Actions sayfasında yeşil çalıştırma ekran görüntüsü ve bağlantısı -> evidence/05_ci

## #6 – Docker ve Docker Compose
**Kategori:** DevOps · **Hafta:** 5 · **Durum (teslimde):** Done

**Description**
Dockerfile ile imaj üretilir; docker compose ile konteyner çalıştırılır; HEALTHCHECK tanımlanır.

**Acceptance Criteria**
- [ ] docker build hatasız
- [ ] Konteyner çalışıyor ve /health 200 dönüyor
- [ ] docker-compose.yml ile tek komutla ayağa kalkıyor

**Evidence**
- docker build ve docker ps çıktıları; scripts/collect_evidence.sh çıktıları -> evidence/06_docker

## #8* – Bulut platformuna dağıtım (Render)
**Kategori:** Cloud · **Hafta:** 6 · **Durum (teslimde):** Done

**Description**
Uygulama Render üzerinde Docker olarak yayınlanır (render.yaml).

**Acceptance Criteria**
- [ ] Uygulama herkese açık URL'de açılıyor
- [ ] Giriş ve temel işlevler bulutta çalışıyor
- [ ] Gizli değerler ortam değişkeniyle verildi

**Evidence**
- Cloud Application URL (Project_Links.txt); tarayıcı ve Render paneli ekran görüntüsü -> evidence/07_cloud

## N5 – Health check, loglama ve izleme
**Kategori:** Cloud · **Hafta:** 7 · **Durum (teslimde):** Done

**Description**
/health uç noktası, istek ve olay günlükleri, Render health check ve Logs sekmesi.

**Acceptance Criteria**
- [ ] /health durum, veritabanı, sürüm ve çalışma süresi döndürüyor
- [ ] Günlükler stdout'a yazılıyor
- [ ] Render Logs'ta istek satırları görülüyor

**Evidence**
- curl <APP_URL>/health çıktısı; Render Logs ekran görüntüsü -> evidence/09_monitoring

## N6 – Temel güvenlik kontrolleri
**Kategori:** DevOps · **Hafta:** 7 · **Durum (teslimde):** Done

**Description**
Şifre özeti, giriş denemesi sınırı, güvenlik başlıkları, HttpOnly/SameSite çerez, root olmayan konteyner, gizli değerlerin ortam değişkeniyle verilmesi.

**Acceptance Criteria**
- [ ] Şifre düz metin saklanmıyor
- [ ] 5 hatalı denemeden sonra 429
- [ ] Güvenlik başlıkları yanıtta
- [ ] Depoda gizli anahtar yok

**Evidence**
- tests (güvenlik testleri); curl -I çıktısı; README Güvenlik bölümü

## N7 – Sürekli dağıtım (CD)
**Kategori:** Cloud · **Hafta:** 7 · **Durum (teslimde):** Done

**Description**
main'e push sonrası testler geçince imaj GHCR'ye gönderilir, Render deploy hook tetiklenir, yeni sürüm /health ile doğrulanır.

**Acceptance Criteria**
- [ ] Deploy işi yalnızca main'de ve testler geçince çalışıyor
- [ ] Render yeni sürümü yayınlıyor
- [ ] Smoke test yeni commit sürümünü doğruluyor

**Evidence**
- Actions deploy işi günlüğü ekran görüntüsü -> evidence/08_cd

## N8 – Dokümantasyon (README ve mimari)
**Kategori:** Docs · **Hafta:** 8 · **Durum (teslimde):** Done

**Description**
README.md ve docs/architecture.md hazırlanır.

**Acceptance Criteria**
- [ ] README: tanım, işlevler, gereksinimler, kurulum, çalıştırma, bağlantılar
- [ ] architecture.md: mimari ve veri modeli

**Evidence**
- README.md ve docs/architecture.md (depo)

## N9 – Final raporu ve kanıt arşivi
**Kategori:** Docs · **Hafta:** 8 · **Durum (teslimde):** Done

**Description**
Final_Project_Report.pdf (4-6 sayfa) ve Project_Evidence.zip hazırlanır.

**Acceptance Criteria**
- [ ] Rapor 7 bölümü içeriyor ve 4-6 sayfa
- [ ] Kanıt arşivi 11 bileşenin kanıtını içeriyor

**Evidence**
- Final_Project_Report.pdf, Project_Evidence.zip

## N10 – Final sunumu ve canlı demo
**Kategori:** Docs · **Hafta:** 8 · **Durum (teslimde):** Done

**Description**
5-7 dakikalık sunum; uygulama, Git, CI/CD, Docker ve bulut dağıtımı canlı gösterilir.

**Acceptance Criteria**
- [ ] Uygulama demosu yapıldı
- [ ] Git deposu, CI/CD, Docker ve bulut çıktıları gösterildi
- [ ] Süre 5-7 dakika

**Evidence**
- Sunum dosyası; demo kaydı veya ekran görüntüleri
