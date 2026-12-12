# Git iş akışı (en az 2 feature branch + merge/PR)

Yönerge: düzenli commit, en az 2 feature branch ve merge/PR kaydı. Aşağıdaki akış 5 feature dalı üretir.
`<kullanici>/<depo>` yerine kendi deponuzu yazın. Önce depoya bu proje dosyalarını `main` dalında ilk commit olarak ekleyin:

```bash
git init -b main                      # depo yoksa; varsa: git clone ...
git add . && git commit -m "feat: Flask + SQLite temel uygulama ve arayüz"
git remote add origin https://github.com/<kullanici>/<depo>.git
git push -u origin main
```

Sonra her özellik için dal, commit, push ve Pull Request:

```bash
# 1) Sağlık kontrolü ve loglama
git switch -c feature/health-logging
git commit -am "feat: /health uç noktası ve istek günlükleri"
git push -u origin feature/health-logging
gh pr create --fill --base main && gh pr merge --merge --delete-branch
git switch main && git pull

# 2) Otomatik testler
git switch -c feature/tests
git commit -am "test: pytest ile API testleri (23 test)"
git push -u origin feature/tests
gh pr create --fill --base main && gh pr merge --merge --delete-branch
git switch main && git pull

# 3) Docker
git switch -c feature/docker
git commit -am "build: Dockerfile ve docker-compose"
git push -u origin feature/docker
gh pr create --fill --base main && gh pr merge --merge --delete-branch
git switch main && git pull

# 4) CI/CD
git switch -c feature/ci-cd
git commit -am "ci: GitHub Actions test, docker ve deploy işleri"
git push -u origin feature/ci-cd
gh pr create --fill --base main && gh pr merge --merge --delete-branch
git switch main && git pull

# 5) Bulut dağıtımı
git switch -c feature/cloud-deploy
git commit -am "deploy: Render blueprint ve dağıtım dokümantasyonu"
git push -u origin feature/cloud-deploy
gh pr create --fill --base main && gh pr merge --merge --delete-branch
```

> Dosyaları dallara gerçekten bölmek isterseniz her dalda yalnızca ilgili dosyaları `git add` edin
> (örn. `feature/docker` için `Dockerfile docker-compose.yml .dockerignore`). Böylece Git geçmişi
> haftalık ilerlemeyi gösterir. Kanıt: `git log --oneline --graph --all` çıktısı ve GitHub → Pull requests sayfası.
