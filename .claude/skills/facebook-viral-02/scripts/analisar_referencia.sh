#!/usr/bin/env bash
# Engenharia reversa técnica de um vídeo de referência.
# Uso: bash analisar_referencia.sh video.mp4 pasta_saida [limiar_cena=0.12]
set -euo pipefail
IN="$1"; OUT="$2"; TH="${3:-0.12}"
HERE="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$OUT/sheets"

echo "== metadados"
ffprobe -v error -show_entries format=duration:stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels \
  -of compact "$IN" | tee "$OUT/info.txt"

echo "== cortes (scene > $TH, analisado em 180 px)"
# não usar -v error aqui: o showinfo só imprime no nível info
ffmpeg -hide_banner -i "$IN" -vf "scale=180:-1,select='gt(scene,$TH)',showinfo" -f null - 2>&1 \
  | grep -o 'pts_time:[0-9.]*' | cut -d: -f2 > "$OUT/cortes.txt" || true
echo "$(wc -l < "$OUT/cortes.txt") cortes: $(tr '\n' ' ' < "$OUT/cortes.txt")"

echo "== folhas de contato (2 fps, 8x3, com timecode)"
ffmpeg -v error -y -i "$IN" -vf "fps=2,scale=200:-1,drawtext=text='%{pts\:hms}':x=4:y=4:fontsize=18:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=8x3" \
  "$OUT/sheets/s%02d.jpg"
ls "$OUT/sheets"

echo "== áudio"
ffmpeg -v error -y -i "$IN" -ac 1 -ar 16000 "$OUT/a.wav"
ffmpeg -hide_banner -i "$OUT/a.wav" -af silencedetect=n=-45dB:d=0.25 -f null - 2>&1 | grep -E 'silence_(start|end)' > "$OUT/silencios.txt" || true
ffmpeg -hide_banner -i "$IN" -af ebur128 -f null - 2>&1 | grep -E 'I:|LRA:' | tail -2 | tee "$OUT/loudness.txt"
echo "Dica: meça o volume dentro de uma pausa para saber se há trilha:"
echo "  ffmpeg -ss <ini> -t 0.3 -i $OUT/a.wav -af volumedetect -f null /dev/null 2>&1 | grep mean_volume"
echo "  (< -55 dB = sem música; -35 a -25 dB = trilha baixa sob a voz)"

echo "== transcrição (faster-whisper)"
python3 -c "import faster_whisper" 2>/dev/null || pip install -q faster-whisper
python3 -I "$HERE/transcrever.py" "$OUT" "${WHISPER_MODEL:-small}"
cat "$OUT/transcript.txt"
