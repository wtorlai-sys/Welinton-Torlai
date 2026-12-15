"""Monta o vídeo final do episódio 03 (1080x1920, 30 fps, H.264, -14 LUFS).

Pré-requisitos: seg/NN.mp4 (cenas.py), overlay/ (overlay.py), audio/trilha.wav e sfx.wav (trilha.py).
Uso: python3 montar.py  -> ../final/objeto_no_nariz.mp4
"""
import os, subprocess
from cenas import CENAS

HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.dirname(HERE)
SEG = os.path.join(HERE, "seg")
FINAL = os.path.join(EP, "final")
FPS = 30

def run(cmd):
    subprocess.run(cmd, check=True)

def frames(a, b):
    return int(round(b * FPS)) - int(round(a * FPS))

def main():
    os.makedirs(SEG, exist_ok=True); os.makedirs(FINAL, exist_ok=True)
    lst = os.path.join(SEG, "list.txt")
    with open(lst, "w") as f:
        for k in sorted(CENAS):
            f.write(f"file '{os.path.join(SEG, k + '.mp4')}'\n")
    mudo = os.path.join(SEG, "mudo.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", mudo])

    # áudio: voz normalizada + trilha (-20 dB, ducking) + sfx; master -14 LUFS / -1 dBTP
    mix = os.path.join(SEG, "mix.wav")
    run(["ffmpeg", "-v", "error", "-y",
         "-i", os.path.join(EP, "audio", "narracao.mp3"),
         "-i", os.path.join(HERE, "audio", "trilha.wav"),
         "-i", os.path.join(HERE, "audio", "sfx.wav"),
         "-filter_complex",
         "[0:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-16:TP=-2:LRA=9,apad=whole_dur=61.47,asplit=2[voz][sc];"
         "[1:a]volume=0.32[mus];[mus][sc]sidechaincompress=threshold=0.03:ratio=5:attack=30:release=400[musd];"
         "[2:a]volume=0.55[fx];"
         "[voz][musd][fx]amix=inputs=3:normalize=0:duration=first,atrim=0:61.47,"
         "loudnorm=I=-14:TP=-1.5:LRA=11",
         "-ar", "48000", mix])

    final = os.path.join(FINAL, "objeto_no_nariz.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-i", mudo,
         "-framerate", str(FPS), "-i", os.path.join(HERE, "overlay", "f_%05d.png"), "-i", mix,
         "-filter_complex", "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]",
         "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-crf", "17", "-preset", "slow",
         "-profile:v", "high", "-c:a", "aac", "-b:a", "256k", "-t", "61.47",
         "-movflags", "+faststart", final])
    print("ok", final)

if __name__ == "__main__":
    main()
