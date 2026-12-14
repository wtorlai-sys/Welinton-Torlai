"""Monta o vídeo final do episódio 02 (1080x1920, 30 fps, H.264, -14 LUFS).

Pré-requisitos: clips/NN.mp4 (Higgsfield), overlay/ (overlay.py), audio/trilha.wav e sfx.wav (trilha.py).
Uso: python3 montar.py  -> ../final/lente_de_contato.mp4
"""
import os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.dirname(HERE)
SEG = os.path.join(HERE, "seg")
FINAL = os.path.join(EP, "final")
FPS = 30

# cena: (início, fim, inverter?, deslocamento no clipe em s)
# LENTO: cenas em que só o começo do clipe presta; usa os primeiros X s esticados para caber na cena
CENAS = {
    "01": (0.00, 2.80, False, 0.0), "02": (2.80, 6.35, False, 0.3), "03": (6.35, 9.85, False, 0.0),
    "04": (9.85, 12.15, False, 0.3), "05": (12.15, 15.10, True, 0.0), "06": (15.10, 16.90, False, 0.0),
    "07": (16.90, 19.15, False, 0.0), "08": (19.15, 20.85, True, 0.0), "09": (20.85, 24.70, False, 0.0),
    "10": (24.70, 27.50, False, 0.0), "11": (27.50, 31.30, False, 0.0), "12": (31.30, 34.35, False, 0.5),
    "13": (34.35, 38.35, False, 0.0), "14": (38.35, 41.85, False, 0.3), "15": (41.85, 45.20, False, 0.3),
    "16": (45.20, 47.60, False, 0.0), "17": (47.60, 50.60, False, 0.0), "18": (50.60, 52.75, False, 0.0),
    "19": (52.75, 56.25, False, 0.0), "20": (56.25, 59.70, False, 0.0), "21": (59.70, 64.13, False, 0.0),
}

LENTO = {"18": 1.2}

def run(cmd):
    subprocess.run(cmd, check=True)

def frames(a, b):
    return int(round(b * FPS)) - int(round(a * FPS))

def segmento(k):
    a, b, rev, off = CENAS[k]
    n = frames(a, b)
    src = os.path.join(HERE, "clips", f"{k}.mp4")
    vf = []
    if rev:
        vf.append("reverse")
    vf += [f"trim=start={off}", "setpts=PTS-STARTPTS"]
    if k in LENTO:
        vf += [f"trim=end={LENTO[k]}", f"setpts=PTS*{(b - a) / LENTO[k]:.4f}"]
    vf += [f"fps={FPS}",
           "scale=1080:-2:flags=lanczos", "crop=1080:1920",
           f"tpad=stop_mode=clone:stop={n}", f"trim=end_frame={n}", "setsar=1", "format=yuv420p"]
    out = os.path.join(SEG, f"{k}.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-i", src, "-an", "-vf", ",".join(vf),
         "-c:v", "libx264", "-crf", "14", "-preset", "medium", out])
    return out

def main():
    os.makedirs(SEG, exist_ok=True); os.makedirs(FINAL, exist_ok=True)
    lst = os.path.join(SEG, "list.txt")
    with open(lst, "w") as f:
        for k in sorted(CENAS):
            f.write(f"file '{segmento(k)}'\n")
    mudo = os.path.join(SEG, "mudo.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", mudo])

    # áudio: voz normalizada + trilha (-20 dB, ducking) + sfx; master -14 LUFS / -1 dBTP
    mix = os.path.join(SEG, "mix.wav")
    run(["ffmpeg", "-v", "error", "-y",
         "-i", os.path.join(EP, "audio", "narracao.mp3"),
         "-i", os.path.join(HERE, "audio", "trilha.wav"),
         "-i", os.path.join(HERE, "audio", "sfx.wav"),
         "-filter_complex",
         "[0:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-16:TP=-2:LRA=9,apad=whole_dur=64.13,asplit=2[voz][sc];"
         "[1:a]volume=0.32[mus];[mus][sc]sidechaincompress=threshold=0.03:ratio=5:attack=30:release=400[musd];"
         "[2:a]volume=0.55[fx];"
         "[voz][musd][fx]amix=inputs=3:normalize=0:duration=first,atrim=0:64.13,"
         "loudnorm=I=-14:TP=-1.5:LRA=11",
         "-ar", "48000", mix])

    final = os.path.join(FINAL, "lente_de_contato.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-i", mudo,
         "-framerate", str(FPS), "-i", os.path.join(HERE, "overlay", "f_%05d.png"), "-i", mix,
         "-filter_complex", "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]",
         "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-crf", "17", "-preset", "slow",
         "-profile:v", "high", "-c:a", "aac", "-b:a", "256k", "-t", "64.13",
         "-movflags", "+faststart", final])
    print("ok", final)

if __name__ == "__main__":
    main()
