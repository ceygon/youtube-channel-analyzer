#!/bin/bash
if [ -z "$1" ]; then
  echo "Kullanım: ./youtube_analyze.sh <kanal_url_veya_handle>"
  exit 1
fi

TARGET="$1"
# Kanal isminden güvenli bir klasör adı oluştur (Örn: @KanalAdi -> KanalAdi_Zaman)
SAFE_TARGET=$(echo "$TARGET" | tr -cd '[:alnum:]_-')
TIMESTAMP=$(date +"%Y-%m-%d_%H%M%S")
OUTDIR="/root/youtube-research/runs/${SAFE_TARGET}_${TIMESTAMP}"

mkdir -p "$OUTDIR"
cd "$OUTDIR" || exit 1

echo "========================================="
echo " $TARGET YouTube analizi başlıyor..."
echo " Çıktı klasörü: $OUTDIR"
echo "========================================="

echo "[1/2] Videolar çekiliyor (yt-dlp)..."
python3 /root/youtube-research/fetch_youtube.py "$TARGET"

echo "[2/2] Zengin CSV oluşturuluyor (AI analiz ~2 dk)..."
python3 /root/youtube-research/enrich_youtube.py

echo "========================================="
echo "TAMAMLANDI! --> $OUTDIR/videos_rich.csv"
echo "indirmek için:"
echo "scp root@45.155.124.223:$OUTDIR/videos_rich.csv C:\Users\u2133568\Desktop\youtube_${SAFE_TARGET}.csv"
echo "========================================="
