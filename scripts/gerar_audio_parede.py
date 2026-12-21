"""Trilha musical + efeitos sonoros do episódio I007 "Não é a parede que segura esse prédio".

Tudo sintetizado por código (sem samples de terceiros), determinístico (seed fixa).
Tempos dos cues = planos de src/episodes/parede/Video.tsx (segundos).
Saídas: public/audio/parede-musica.wav e public/audio/parede-sfx.wav (estéreo 44,1 kHz).
A mixagem com a narração é feita por scripts/mixar_parede.sh.

Uso: python3 scripts/gerar_audio_parede.py   (requer só numpy)
"""
import wave
from pathlib import Path

import numpy as np

SR = 44100
DUR = 60.5
N = int(DUR * SR)
ROOT = Path(__file__).resolve().parent.parent
rng = np.random.default_rng(7)


def t_axis(d):
    return np.arange(int(d * SR)) / SR


def bandpass(x, lo, hi, soft=0.15):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    g = np.ones_like(f)
    if lo > 0:
        g *= 1 / (1 + np.exp(np.clip(-(f - lo) / (lo * soft + 1), -60, 60)))
    if hi < SR / 2:
        g *= 1 / (1 + np.exp(np.clip((f - hi) / (hi * soft + 1), -60, 60)))
    return np.fft.irfft(X * g, len(x))


def noise(d):
    return rng.standard_normal(int(d * SR))


def env(d, a=0.005, r=None, shape=3.0):
    t = t_axis(d)
    e = np.minimum(1, t / max(a, 1e-4))
    r = r if r is not None else d
    return e * np.exp(-shape * np.maximum(0, t - a) / r)


def bell(d, p=1.0):
    t = t_axis(d)
    return np.sin(np.pi * np.clip(t / d, 0, 1)) ** p


def sweep(f0, f1, d):
    t = t_axis(d)
    f = f0 * (f1 / f0) ** (t / d)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def tone(freqs, d, decay=2.0, a=0.003, harm=(1.0, 0.5, 0.25)):
    t = t_axis(d)
    out = np.zeros_like(t)
    for f in freqs:
        for k, h in enumerate(harm):
            out += h * np.sin(2 * np.pi * f * (k + 1) * t) * np.exp(-decay * (k + 1) * t)
    return out * env(d, a, d, 0.5)


def norm(x, peak=1.0):
    return x / (np.max(np.abs(x)) + 1e-9) * peak


class Track:
    def __init__(self):
        self.m = np.zeros((2, N))

    def place(self, x, at, gain=0.5, pan=0.0):
        i = int(at * SR)
        if i >= N:
            return
        l, r = x * (1 - max(0, pan)), x * (1 + min(0, pan))
        n = max(0, min(len(l), N - i))
        self.m[0, i:i + n] += l[:n] * gain
        self.m[1, i:i + n] += r[:n] * gain


def save(track, name, peak=0.9):
    x = track.m / (np.max(np.abs(track.m)) + 1e-9) * peak
    pcm = (x.T * 32767).astype('<i2')
    out = ROOT / 'public' / 'audio' / name
    with wave.open(str(out), 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print('ok', out)


# ------------------------------------------------------------------ música
BPM = 112
BEAT = 60 / BPM
NOTE = {n: 440 * 2 ** ((i - 9) / 12) for i, n in enumerate(['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'])}


def hz(name, octave):
    return NOTE[name] * 2 ** (octave - 4)


def pluck(f, d=0.45):
    """Pizzicato/marimba: senoides com harmônicos que decaem rápido."""
    t = t_axis(d)
    x = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-12 * t) + 0.15 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-18 * t)
    return x * env(d, 0.002, d, 5)


def bass(f, d):
    t = t_axis(d)
    x = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 2 * f * t)
    return x * env(d, 0.01, d, 2.5)


def kick():
    d = 0.25
    return sweep(120, 45, d) * env(d, 0.002, d, 6)


def hat(open_=False):
    d = 0.12 if open_ else 0.05
    return bandpass(noise(d), 6000, 14000) * env(d, 0.001, d, 5)


def pad(freqs, d):
    t = t_axis(d)
    x = sum(np.sin(2 * np.pi * f * t + i) + 0.3 * np.sin(2 * np.pi * f * 2.003 * t) for i, f in enumerate(freqs))
    fade = np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.4)
    return x * fade


MAJOR = [('C', ['C', 'E', 'G']), ('A', ['A', 'C', 'E']), ('F', ['F', 'A', 'C']), ('G', ['G', 'B', 'D'])]
MINOR = [('A', ['A', 'C', 'E']), ('F', ['F', 'A', 'C']), ('D', ['D', 'F', 'A']), ('E', ['E', 'G#', 'B'])]


def music_section(trk, start, end, prog, drums=True, density=1.0, gain=1.0):
    """Preenche [start, end) com compassos de 4 tempos sobre a progressão."""
    bar = 4 * BEAT
    k = 0
    t0 = start
    while t0 < end - 0.01:
        root, chord = prog[k % len(prog)]
        # baixo: tempos 1 e 3
        for b in (0, 2):
            at = t0 + b * BEAT
            if at < end:
                trk.place(bass(hz(root, 2), BEAT * 1.8), at, 0.55 * gain)
        # arpejo pizzicato em colcheias (padrão determinístico)
        pattern = [0, 1, 2, 1, 0, 2, 1, 2]
        for i, p in enumerate(pattern):
            at = t0 + i * BEAT / 2
            if at >= end or (density < 1 and i % 2):
                continue
            octv = 5 if i % 4 == 2 else 4
            trk.place(pluck(hz(chord[p], octv)), at, 0.22 * gain, pan=(-0.3 if i % 2 else 0.3))
        # pad suave
        trk.place(pad([hz(n, 3) for n in chord], min(bar, end - t0)), t0, 0.05 * gain)
        if drums:
            for b in range(4):
                at = t0 + b * BEAT
                if at >= end:
                    break
                if b in (0, 2):
                    trk.place(kick(), at, 0.5 * gain)
                trk.place(hat(open_=(b == 3)), at + BEAT / 2, 0.12 * gain, pan=0.2)
                trk.place(hat(), at, 0.06 * gain, pan=-0.2)
        t0 += bar
        k += 1


music = Track()
music_section(music, 0.0, 2.24, MAJOR, drums=False, density=0.5)          # intro: só arpejo
music_section(music, 2.24, 41.5, MAJOR)                                     # explicação
music_section(music, 42.56, 50.9, MINOR, density=0.5, gain=0.9)             # alvenaria / perigo
music_section(music, 50.9, 59.4, MAJOR)                                     # resolução
music.place(pluck(hz('C', 5), 1.6) + pluck(hz('E', 5), 1.6) + pluck(hz('G', 5), 1.6), 59.4, 0.3)  # acorde final
music.place(bass(hz('C', 2), 1.1), 59.4, 0.5)
# corte seco antes do "Não." (41,5–42,56) e fade no fim
t = np.arange(N) / SR
gate = np.ones(N)
gate[(t >= 41.5) & (t < 42.56)] = 0
fade_in = np.clip((t - 42.56) / 0.05, 0, 1)
gate = np.where(t >= 42.56, fade_in, gate)
gate *= np.clip((60.45 - t) / 0.6, 0, 1)
music.m *= gate

# ------------------------------------------------------------------ efeitos
sfx = Track()


def whoosh(d=0.5, lo=400, hi=4000):
    return norm(bandpass(noise(d), lo, hi) * bell(d, 1.6))


def thud(f=60, d=0.5):
    return norm(sweep(f * 2, f, d) * env(d, 0.003, d, 5) + bandpass(noise(d), 60, 600) * env(d, 0.001, d, 9) * 0.5)


def plim(f=1567.98, d=1.0):
    return norm(tone([f, f * 1.5], d, decay=2.5, harm=(1, 0.3, 0.1)))


def metal(d=0.7):
    t = t_axis(d)
    x = sum(np.sin(2 * np.pi * f * t) * np.exp(-4 * t) for f in (1240, 1873, 2611, 3307))
    return norm(x + bandpass(noise(d), 3000, 9000) * env(d, 0.001, d, 8) * 0.8)


def crack(d=0.35):
    x = bandpass(noise(d), 1500, 9000) * env(d, 0.0005, d, 14)
    for k in range(5):
        i = int((0.02 + 0.04 * k) * SR)
        x[i:i + 200] += rng.standard_normal(200) * (1 - k * 0.15)
    return norm(x)


def creak(d=0.8):
    t = t_axis(d)
    f = 180 + 60 * np.sin(2 * np.pi * 3 * t)
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5
    return norm(bandpass(x, 300, 2500) * bell(d, 0.8))


def click():
    return norm(tone([2200], 0.08, decay=40, harm=(1, 0.4)))


def press(d=0.5):
    return norm(bandpass(noise(d), 80, 500) * bell(d, 0.5) + sweep(90, 60, d) * env(d, 0.05, d, 2) * 0.6)


def pop(f=700):
    d = 0.12
    return norm(sweep(f, f * 2.2, d) * env(d, 0.002, d, 5))


def plop(f=320):
    d = 0.1
    return norm(sweep(f * 1.6, f, d) * env(d, 0.002, d, 6))


def rumble(d=1.2):
    return norm(bandpass(noise(d), 30, 200) * bell(d, 0.7))


def wind(d=2.0):
    t = t_axis(d)
    x = bandpass(noise(d), 300, 1800) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * t))
    return norm(x * bell(d, 0.6))


def horn(d=0.5):
    t = t_axis(d)
    x = np.sign(np.sin(2 * np.pi * 330 * t)) + np.sign(np.sin(2 * np.pi * 415 * t))
    return norm(bandpass(x, 200, 1200) * bell(d, 0.3))


def rewind(d=0.65):
    t = t_axis(d)
    f = 1800 - 1400 * t / d
    x = np.sin(2 * np.pi * np.cumsum(f * (1 + 0.3 * np.sin(2 * np.pi * 30 * t))) / SR)
    return norm(x * bell(d, 0.5) + bandpass(noise(d), 2000, 7000) * 0.3)


def boing(d=0.45):
    t = t_axis(d)
    f = 220 * (1 + 0.6 * np.exp(-6 * t) * np.sin(2 * np.pi * 9 * t))
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, 0.003, d, 3))


def impact(d=0.9):
    return norm(thud(45, d) * 1.2 + bandpass(noise(d), 200, 3000) * env(d, 0.001, d, 12) * 0.6)


# plano 1–2
sfx.place(wind(2.6), 0.0, 0.18)
for k in range(4):
    sfx.place(whoosh(0.45, 500, 5000), 3.0 + k * 0.34, 0.35, pan=(-0.2 if k % 2 else 0.2))
sfx.place(thud(55, 0.6), 4.5, 0.55)
# 3: revelação
sfx.place(plim(), 7.12, 0.35)
# 4: pesos caindo
for k, at in enumerate((8.77, 9.05, 9.33, 9.61)):
    sfx.place(thud(70 + k * 6, 0.35), at, 0.45, pan=(-0.25 + 0.17 * k))
sfx.place(pop(500), 10.02, 0.3)
# 5–7: fluxo de carga
sfx.place(whoosh(0.7, 200, 2000), 11.3, 0.3)
sfx.place(whoosh(0.6, 200, 2000), 13.56, 0.3)
sfx.place(whoosh(1.4, 120, 1200), 15.3, 0.35)
sfx.place(pop(420), 17.52, 0.3)
sfx.place(thud(40, 1.0), 18.38, 0.6)
# 8: aço
sfx.place(metal(), 22.34, 0.35)
# 9: esmagar / esticar
sfx.place(press(), 23.9, 0.45)
sfx.place(click(), 24.3, 0.25)
sfx.place(creak(0.4), 25.0, 0.2)
sfx.place(crack(), 25.36, 0.5)
# 10–11: viga
sfx.place(thud(60, 0.4), 27.4, 0.35)
sfx.place(creak(0.9), 27.5, 0.3)
sfx.place(crack(0.3), 28.92, 0.4)
sfx.place(metal(0.4), 30.8, 0.2)
sfx.place(click(), 31.88, 0.35)
sfx.place(whoosh(0.3, 1500, 9000), 32.62, 0.35)
# 12: paredes voltam, vento, barulho
for k in range(10):
    sfx.place(plop(280 + 25 * (k % 4)), 33.05 + k * 0.13, 0.25, pan=(-0.3 if k % 2 else 0.3))
sfx.place(pop(600), 34.68, 0.25)
sfx.place(wind(1.4), 36.95, 0.35)
sfx.place(horn(0.45), 37.8, 0.18)
sfx.place(thud(80, 0.3), 38.15, 0.25)
# 13: marreta e NÃO
sfx.place(whoosh(0.4, 300, 2500), 40.2, 0.3)
sfx.place(impact(), 41.9, 0.7)
# 14–15: alvenaria, perigo, rebobina
sfx.place(plim(784, 1.2), 46.02, 0.3)
sfx.place(pop(380), 48.55, 0.3)
sfx.place(crack(0.5), 49.0, 0.5)
sfx.place(rumble(1.0), 49.25, 0.6)
sfx.place(rewind(), 50.25, 0.35)
# 16–18
sfx.place(boing(), 52.5, 0.35)
sfx.place(whoosh(0.4), 53.3, 0.2)
sfx.place(pop(800), 55.88, 0.3)
sfx.place(pop(650), 58.3, 0.35)
sfx.place(pop(900), 59.1, 0.35)

save(music, 'parede-musica.wav')
save(sfx, 'parede-sfx.wav')
