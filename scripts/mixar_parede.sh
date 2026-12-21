#!/usr/bin/env bash
# Mixa narração + trilha (com ducking sob a voz) + efeitos e monta o MP4 final do episódio I007.
# Pré-requisitos: out/parede.mp4 (npx remotion render Parede out/parede.mp4)
#                 python3 scripts/gerar_audio_parede.py
set -euo pipefail
cd "$(dirname "$0")/.."
VOZ=public/audio/parede-nao-segura.mp3
MUS=public/audio/parede-musica.wav
SFX=public/audio/parede-sfx.wav
MIX=out/parede_mix.m4a

# Trilha abaixa sob a voz (sidechain) e fica ~16 dB abaixo; efeitos ~8 dB abaixo; loudness -14 LUFS.
ffmpeg -v error -y -i "$VOZ" -i "$MUS" -i "$SFX" -filter_complex \
  "[0:a]aformat=sample_rates=44100:channel_layouts=stereo,apad=whole_dur=60.5,asplit=2[voz][sc]; \
   [1:a]volume=0.16[mus]; \
   [mus][sc]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=300[musd]; \
   [2:a]volume=0.42[fx]; \
   [voz][musd][fx]amix=inputs=3:normalize=0:duration=longest,atrim=0:60.5,loudnorm=I=-14:TP=-1.5:LRA=11" \
  -ar 44100 -c:a aac -b:a 256k "$MIX"
ffmpeg -v error -y -i out/parede.mp4 -i "$MIX" -map 0:v -map 1:a -c:v copy -c:a copy -shortest -movflags +faststart out/parede_final.mp4
echo "ok out/parede_final.mp4"
