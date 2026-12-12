#!/usr/bin/env bash
# Teslim kanıtlarını evidence/ klasörüne toplar (Mac/Linux, Docker açık olmalı).
# Kullanım:  bash scripts/collect_evidence.sh [BULUT_URL]
set -u
APP_URL="${1:-}"
OUT=evidence
mkdir -p "$OUT/04_tests" "$OUT/06_docker" "$OUT/09_monitoring" "$OUT/02_git"

echo "== Testler =="
python3 -m pytest -v --cov=odevtakip --cov-report=term-missing 2>&1 | tee "$OUT/04_tests/pytest_sonuc.txt"

echo "== Git geçmişi =="
git log --oneline --graph --all 2>&1 | tee "$OUT/02_git/git_log.txt"
git branch -a 2>&1 | tee "$OUT/02_git/branches.txt"

echo "== Docker =="
{
  docker build -t odev-takip:evidence . 2>&1
  docker rm -f odev-evidence >/dev/null 2>&1
  docker run -d --name odev-evidence -p 8000:8000 -e SECRET_KEY=kanit odev-takip:evidence
  for i in $(seq 1 30); do curl -fsS http://localhost:8000/health >/dev/null 2>&1 && break; sleep 2; done
  echo "--- docker ps ---";   docker ps --filter name=odev-evidence
  echo "--- /health ---";     curl -sS http://localhost:8000/health; echo
  echo "--- konteyner günlükleri ---"; docker logs odev-evidence 2>&1 | tail -30
} 2>&1 | tee "$OUT/06_docker/docker_kaniti.txt"
docker rm -f odev-evidence >/dev/null 2>&1

if [ -n "$APP_URL" ]; then
  echo "== Bulut sağlık kontrolü =="
  {
    echo "--- $APP_URL/health ---"; curl -sS -i "$APP_URL/health"; echo
  } 2>&1 | tee "$OUT/09_monitoring/bulut_health.txt"
fi

echo
echo "Tamam. Kanıtlar '$OUT/' klasöründe. Ayrıca şunların ekran görüntüsünü ekleyin:"
echo "  - GitHub Actions yeşil çalıştırma, Kanban panosu, Render Logs/URL"
