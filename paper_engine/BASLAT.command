#!/bin/bash
# ATLAS kağıt işlem simülasyonu - başlatıcı. Gerçek emir göndermez, API anahtarı kullanmaz.
cd "$(dirname "$0")"
ROOT="$PWD"
mkdir -p run .tools
exec >> run/launcher.log 2>&1
echo "=== $(date) başlatılıyor ==="
ARCH=$(uname -m); [ "$ARCH" = "arm64" ] && T=aarch64-apple-darwin || T=x86_64-apple-darwin
if [ ! -x .tools/uv ]; then
  curl -fsSL -o .tools/uv.tgz "https://github.com/astral-sh/uv/releases/latest/download/uv-$T.tar.gz" \
    && tar -xzf .tools/uv.tgz -C .tools && mv .tools/uv-$T/uv .tools/uv && rm -rf .tools/uv.tgz .tools/uv-$T
fi
export UV_PYTHON_INSTALL_DIR="$ROOT/.tools/python" UV_CACHE_DIR="$ROOT/.tools/cache"
[ -x .venv/bin/python ] || .tools/uv venv --python 3.13 .venv
.tools/uv pip install --python .venv/bin/python -q -r requirements.txt
.venv/bin/python -m pytest -q tests > run/tests.txt 2>&1; echo "testler: $(tail -1 run/tests.txt)"
echo $$ > run/launcher.pid
caffeinate -imsu -w $$ &
while [ ! -f run/STOP ]; do
  echo "=== $(date) motor başlıyor ==="
  .venv/bin/python -m atlas_paper.main "$ROOT/run" >> run/console.log 2>&1
  echo "=== $(date) motor durdu (kod $?), 15 sn sonra yeniden başlıyor ==="
  sleep 15
done
echo "STOP dosyası bulundu, çıkılıyor."
