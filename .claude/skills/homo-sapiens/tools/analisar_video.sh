#!/usr/bin/env bash
# Uso: tools/analisar_video.sh <video.mp4> <pasta_saida>
# Gera medições objetivas de um vídeo de referência (ver workflows/engenharia_reversa.md).
set -euo pipefail
V="$1"; O="$2"; mkdir -p "$O"
DIR="$(cd "$(dirname "$0")" && pwd)"
{
  echo "arquivo: $V"
  ffprobe -v error -show_entries format=duration:stream=codec_type,width,height,r_frame_rate -of compact "$V"
  ffmpeg -nostats -i "$V" -af ebur128 -f null - 2>&1 | grep -A1 "Integrated loudness" | tail -1 | sed 's/^ */loudness: /'
} > "$O/info.txt"
ffmpeg -nostats -i "$V" -vf "select='gt(scene,0.12)',showinfo" -f null - 2>&1 \
  | grep -o 'pts_time:[0-9.]*' | cut -d: -f2 > "$O/cortes.txt" || true
ffmpeg -v error -y -i "$V" -vf "fps=1,scale=180:-1,tile=8x8" -frames:v 1 "$O/contato.jpg"
ffmpeg -v error -y -i "$V" -vf "select='lt(t,3)',fps=4,scale=200:-1,tile=6x2" -frames:v 1 "$O/gancho.jpg"
if python3 -c "import faster_whisper" 2>/dev/null; then
  python3 -I "$DIR/transcrever.py" "$V" "$O/transcricao.json" > "$O/transcricao.txt"
else
  echo "faster-whisper não instalado (pip install faster-whisper) — transcrição pulada" > "$O/transcricao.txt"
fi
cat "$O/info.txt"; echo "cortes: $(wc -l < "$O/cortes.txt")"; echo "saída em $O"
