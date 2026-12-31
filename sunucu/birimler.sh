#!/bin/bash
# systemd birimleri ve veri klasörü (root, idempotent). kur.sh ve guncelle.sh çağırır.
# Canlı veri depo DIŞINDA durur: depodaki data/canli/ Mac laboratuvarının kopyasıdır; sunucu onu durum diye yüklemesin,
# ve canlı yazımlar git güncellemesini engellemesin.
set -euo pipefail
DIR=/opt/atlas
VERI=/var/lib/atlas/canli
ILK=0; [ -d "$VERI" ] || ILK=1
mkdir -p "$VERI"
if [ "$ILK" = 1 ]; then                       # yalnız sunucunun kendi görüntü kayıtları taşınır (depoda izlenmezler)
  cp -n "$DIR"/data/canli/snap_*.jsonl.gz "$VERI"/ 2>/dev/null || true
fi
chown -R atlas:atlas /var/lib/atlas

ESKI=$(cat /etc/systemd/system/atlas-*.{service,timer} 2>/dev/null | sha256sum)
birim() { cat > "/etc/systemd/system/$1"; }
birim atlas-lab.service <<EOF
[Unit]
Description=ATLAS canli laboratuvar (kagit uzerinde islem; gercek emir yok)
After=network-online.target
Wants=network-online.target
[Service]
User=atlas
WorkingDirectory=$DIR
Environment=ATLAS_VERI=$VERI
Environment=ATLAS_BINANCE=1
Environment=ATLAS_EMEKLI=$(printf 'V%02d,' $(seq 1 24))
ExecStart=/usr/bin/python3 -m lab.run
Restart=always
RestartSec=10
Nice=5
[Install]
WantedBy=multi-user.target
EOF
birim atlas-esitle.service <<EOF
[Unit]
Description=ATLAS veri esitleme (canli-veri dali)
[Service]
Type=oneshot
User=atlas
Environment=ATLAS_VERI=$VERI
ExecStart=/bin/bash $DIR/sunucu/esitle.sh
EOF
birim atlas-esitle.timer <<EOF
[Unit]
Description=ATLAS veri esitleme, saatte bir
[Timer]
OnCalendar=*:07
Persistent=true
[Install]
WantedBy=timers.target
EOF
birim atlas-guncelle.service <<EOF
[Unit]
Description=ATLAS kod guncelleme (uretim dali)
[Service]
Type=oneshot
ExecStart=/bin/bash $DIR/sunucu/guncelle.sh
EOF
birim atlas-guncelle.timer <<EOF
[Unit]
Description=ATLAS kod guncelleme, 10 dakikada bir
[Timer]
OnBootSec=3min
OnUnitActiveSec=10min
[Install]
WantedBy=timers.target
EOF
birim atlas-ms.service <<EOF
[Unit]
Description=ATLAS M1 milisaniye olcumu (Binance acik akis, anahtarsiz, emir yok)
[Service]
Type=oneshot
User=atlas
WorkingDirectory=$DIR
Nice=15
ExecStart=/usr/bin/python3 -m lab.ms_deney $VERI/ms_deney.jsonl 600
TimeoutStartSec=900
EOF
birim atlas-ms.timer <<EOF
[Unit]
Description=ATLAS M1 milisaniye olcumu, saatte 10 dakika
[Timer]
OnCalendar=*:25
[Install]
WantedBy=timers.target
EOF
birim atlas-veto.service <<EOF
[Unit]
Description=ATLAS K1/T1 golge olcumu (haftalik, kayitli goruntulerden)
[Service]
Type=oneshot
User=atlas
WorkingDirectory=$DIR
Nice=19
MemoryMax=300M
TimeoutStartSec=4h
ExecStart=/bin/bash -c 'python3 -m lab.veto $VERI > $VERI/k1_ozet.tmp && mv $VERI/k1_ozet.tmp $VERI/k1_ozet.json'
EOF
birim atlas-veto.timer <<EOF
[Unit]
Description=ATLAS K1/T1 golge olcumu, pazartesi 02:40 UTC
[Timer]
OnCalendar=Mon *-*-* 02:40
Persistent=true
[Install]
WantedBy=timers.target
EOF
systemctl daemon-reload
systemctl enable --now atlas-lab.service atlas-esitle.timer atlas-guncelle.timer atlas-ms.timer atlas-veto.timer
if [ ! -e "$VERI/k1_ozet.json" ]; then systemctl start --no-block atlas-veto.service; fi
YENI=$(cat /etc/systemd/system/atlas-*.{service,timer} | sha256sum)
if [ "$ESKI" != "$YENI" ]; then systemctl restart atlas-lab.service; fi
