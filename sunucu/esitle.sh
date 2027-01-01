#!/bin/bash
# Saatte bir: lab'ın özet dosyalarını "canli-veri" dalına gönderir (nöbet buradan okur).
# Büyük dosyalar (snap_*.gz, mum1m_*.gz, signals.jsonl) gönderilmez; sunucuda kalır.
set -euo pipefail
DIR=/opt/atlas
SRC="${ATLAS_VERI:-/var/lib/atlas/canli}"
WT=/home/atlas/canli-veri
# ~/.ssh ayarlarına bağlı kalma: anahtar ve GitHub'ın resmî sunucu anahtarı açıkça verilir
export GIT_SSH_COMMAND="ssh -F /dev/null -i $HOME/.ssh/atlas_deploy -o IdentitiesOnly=yes -o UserKnownHostsFile=$DIR/sunucu/github_known_hosts -o StrictHostKeyChecking=yes"
DOSYALAR="trades.jsonl gaps.jsonl state.json heartbeat.json basit_trades.jsonl basit_gunluk.jsonl basit_kt5.jsonl basit_kesinti.jsonl kesit.jsonl ms_deney.jsonl yukselen.jsonl tarama.jsonl fiyat_kontrol.jsonl k1_golge.jsonl k1_ozet.json probe_binance.json guncelle.log"

if [ ! -e "$WT/.git" ]; then   # worktree'de .git bir DOSYADIR (-d ile sınanırsa ikinci çalıştırma düşer)
  git -C "$DIR" fetch -q origin canli-veri 2>/dev/null || true
  if git -C "$DIR" rev-parse -q --verify origin/canli-veri >/dev/null; then
    git -C "$DIR" worktree add -q "$WT" -B canli-veri origin/canli-veri
  else
    git -C "$DIR" worktree add -q --orphan -b canli-veri "$WT" 2>/dev/null \
      || { git -C "$DIR" worktree add -q --detach "$WT" && git -C "$WT" checkout -q --orphan canli-veri && git -C "$WT" rm -rq . ; }
  fi
fi
mkdir -p "$WT/data/canli"
for f in $DOSYALAR; do if [ -f "$SRC/$f" ]; then cp "$SRC/$f" "$WT/data/canli/$f"; fi; done
tail -n 200 "$SRC/errors.jsonl" > "$WT/data/canli/errors_son200.jsonl" 2>/dev/null || true

# Sır taraması (kural 6): bilinen anahtar/token desenleri varsa gönderme
if grep -rEq "dYThPTx|CT59Zo6|8393444920|AAGyQ7q|-----BEGIN" "$WT/data"; then
  echo "sır deseni bulundu, gönderilmedi" >&2; exit 1
fi
cd "$WT"
git add -A data
git -c user.name="atlas-sunucu" -c user.email="atlas-sunucu@localhost" \
  commit -qm "canlı veri $(date -u '+%F %H:%M') UTC" || exit 0
git push -q origin canli-veri
