#!/bin/bash
# ATLAS canlı laboratuvar — sunucu kurulumu (Oracle Cloud Always Free, Ubuntu 22.04/24.04 veya Oracle Linux 8/9).
# Gerçek emir yok, API anahtarı yok: lab yalnız scanner.tradingview.com'u okur (CLAUDE.md kural 1-3).
#
# Kullanım (sunucuda, bir kez):
#   curl -fsSL https://raw.githubusercontent.com/alpay-web/atlas-spot-research/main/sunucu/kur.sh | sudo bash
#
# Yaptıkları:
#   1. python3 + git kurar, "atlas" kullanıcısı açar, depoyu /opt/atlas'a klonlar.
#   2. lab'ı systemd hizmeti olarak başlatır (çökerse 10 sn sonra yeniden başlar, sunucu açılınca kendiliğinden başlar).
#   3. Saatlik veri eşitleme zamanlayıcısını kurar (sunucu/esitle.sh): özet dosyalarını "canli-veri" dalına gönderir.
#   4. Eşitleme için bir SSH anahtarı üretir ve açık anahtarı ekrana yazar (GitHub'a "deploy key" olarak eklenecek).
set -euo pipefail

REPO_HTTPS="https://github.com/alpay-web/atlas-spot-research.git"
REPO_SSH="git@github.com:alpay-web/atlas-spot-research.git"
DIR=/opt/atlas

if command -v apt-get >/dev/null; then
  apt-get update -qq && apt-get install -y -qq python3 git python3-websocket curl >/dev/null
elif command -v dnf >/dev/null; then
  dnf install -y -q python3 git >/dev/null
fi
python3 -c 'import sys; assert sys.version_info >= (3, 10), "Python 3.10+ gerekli"'

id atlas >/dev/null 2>&1 || useradd --system --create-home --shell /bin/bash atlas
if [ ! -d "$DIR/.git" ]; then
  git clone -q "$REPO_HTTPS" "$DIR"
fi
# Lab "uretim" dalından çalışır (varsa); ana sohbet dağıtımı bu dalı ileri alarak yapar.
if git -C "$DIR" ls-remote --exit-code --heads origin uretim >/dev/null 2>&1; then
  git -C "$DIR" fetch -q origin uretim && git -C "$DIR" checkout -q -B uretim origin/uretim
fi
chown -R atlas:atlas "$DIR"

# Eşitleme anahtarı (yalnız bu sunucuda kalır; depoya girmez — kural 6)
[ -f /etc/atlas/deploy_key ] && chmod 644 /etc/atlas/deploy_key
sudo -u atlas bash -c '
  mkdir -p ~/.ssh && chmod 700 ~/.ssh
  if [ -f /etc/atlas/deploy_key ]; then
    install -m 600 /etc/atlas/deploy_key ~/.ssh/atlas_deploy
  fi
  [ -f ~/.ssh/atlas_deploy ] || ssh-keygen -q -t ed25519 -N "" -C "atlas-sunucu" -f ~/.ssh/atlas_deploy
  ssh-keyscan -q github.com >> ~/.ssh/known_hosts 2>/dev/null
  printf "Host github.com\n  IdentityFile ~/.ssh/atlas_deploy\n  IdentitiesOnly yes\n" > ~/.ssh/config
'
sudo -u atlas git -C "$DIR" remote set-url --push origin "$REPO_SSH"
rm -f /etc/atlas/deploy_key   # kopyalandı; açıkta kalmasın

# Sunucu saati (günlük karar 00:10 UTC'ye bağlı)
timedatectl set-ntp true 2>/dev/null || true

bash "$DIR/sunucu/birimler.sh"
bash "$DIR/sunucu/binance_yoklama.sh" || true

sleep 30
echo "---- lab durumu ----"
systemctl --no-pager --lines=5 status atlas-lab.service || true
[ -f /var/lib/atlas/canli/heartbeat.json ] && head -c 200 /var/lib/atlas/canli/heartbeat.json && echo
echo
# Açık anahtarı seri konsola da yaz (Oracle konsolu > Console history'den okunur; özel anahtar sunucudan çıkmaz)
for t in /dev/ttyS0 /dev/console; do
  [ -w "$t" ] && { echo "ATLAS_DEPLOY_PUB $(cat /home/atlas/.ssh/atlas_deploy.pub)"; echo "ATLAS_KUR_BITTI $(date -u '+%FT%TZ')"; } > "$t" 2>/dev/null || true
done
echo "==== GitHub'a eklenecek açık anahtar (Settings > Deploy keys > Add, 'Allow write access' işaretli) ===="
cat /home/atlas/.ssh/atlas_deploy.pub
