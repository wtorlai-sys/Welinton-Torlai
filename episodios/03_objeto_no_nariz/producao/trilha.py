"""Sintetiza trilha de fundo + SFX do episódio 03 (determinístico, ruído com seed fixa).

Saída: producao/audio/trilha.wav e producao/audio/sfx.wav (48 kHz, estéreo, 61,47 s).
Trilha: pad suave e curioso (Ré maior/Si menor), pulso leve; grave de suspense 45,95–56,0 s.
"""
import os
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR, DUR = 48000, 61.47
N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(20261214)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "audio")

def note(f):
    return 440.0 * 2 ** ((f - 69) / 12)

def env(start, end, a=0.4, r=0.6):
    e = np.zeros(N)
    i0, i1 = int(start * SR), min(N, int(end * SR))
    seg = np.ones(i1 - i0)
    na, nr = int(a * SR), int(r * SR)
    seg[:na] = np.linspace(0, 1, na) if na else seg[:na]
    seg[-nr:] *= np.linspace(1, 0, nr)
    e[i0:i1] = seg
    return e

def pad(chord, start, end, amp=0.06):
    out = np.zeros(N)
    e = env(start, end, 0.8, 0.8)
    for m in chord:
        f = note(m)
        for det in (-0.12, 0.12):
            out += np.sin(2 * np.pi * f * (1 + det / 100) * t) * 0.5
    return out * e * amp / len(chord)

def lowpass(x, fc):
    return sosfilt(butter(2, fc, "low", fs=SR, output="sos"), x)

def bandpass(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x)

music = np.zeros(N)
# progressão leve (4 s por acorde): D - Bm - G - A
prog = [[62, 66, 69, 74], [59, 62, 66, 71], [55, 59, 62, 67], [57, 61, 64, 69]]
light = [(0.0, 45.95), (56.0, 61.47)]
for s0, s1 in light:
    k, x = 0, s0
    while x < s1:
        music += pad(prog[k % 4], x, min(s1, x + 4.2))
        x += 4.0; k += 1
# pulso suave (pluck) em colcheias no trecho leve
for s0, s1 in light:
    x, k = s0 + 0.25, 0
    while x < s1 - 0.3:
        f = note([74, 78, 81, 78][k % 4])
        i0 = int(x * SR); L = int(0.35 * SR)
        if i0 + L < N:
            tt = np.arange(L) / SR
            music[i0:i0 + L] += 0.025 * np.sin(2 * np.pi * f * tt) * np.exp(-tt * 9)
        x += 0.5; k += 1
# suspense: drone grave + pad menor
music += pad([38, 45], 45.95, 56.0, amp=0.09)
music += pad([50, 53, 57], 45.95, 56.0, amp=0.035)
music = lowpass(music, 3500)

sfx = np.zeros(N)
def add(sig, at, gain):
    i0 = int(at * SR); i1 = min(N, i0 + len(sig))
    sfx[i0:i1] += sig[: i1 - i0] * gain

def whoosh(d=0.7):
    L = int(d * SR); n = rng.standard_normal(L)
    e = np.sin(np.linspace(0, np.pi, L)) ** 2
    lo = bandpass(n, 300, 1200); hi = bandpass(n, 1500, 5000)
    mix = np.linspace(0, 1, L)
    return (lo * (1 - mix) + hi * mix) * e

def pop():
    L = int(0.12 * SR); tt = np.arange(L) / SR
    f = 900 * np.exp(-tt * 18) + 300
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 30)

def drip():
    L = int(0.25 * SR); tt = np.arange(L) / SR
    f = 600 + 1400 * tt / 0.25
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 22)

def tick():
    L = int(0.05 * SR); tt = np.arange(L) / SR
    return np.sin(2 * np.pi * 2200 * tt) * np.exp(-tt * 90)

def hum(d=1.2):
    L = int(d * SR); tt = np.arange(L) / SR
    e = np.minimum(1, tt / 0.15) * np.exp(-tt * 1.2)
    return (np.sin(2 * np.pi * 110 * tt) + 0.4 * np.sin(2 * np.pi * 220 * tt)) * e

def puff(d=0.35):
    L = int(d * SR); n = rng.standard_normal(L); tt = np.arange(L) / SR
    return bandpass(n, 200, 2500) * np.minimum(1, tt / 0.02) * np.exp(-tt * 9)

add(whoosh(0.4), 3.45, 0.15)       # cotonete fantasma entra
add(whoosh(0.8), 5.55, 0.35)       # mergulho #1 (cena 03)
add(pop(), 9.95, 0.25)             # "beijo"
add(whoosh(1.4), 17.3, 0.12)       # sopro devagar
add(puff(), 20.2, 0.5)             # sopro curto e rápido
add(whoosh(0.6), 22.0, 0.2)        # ar sobe
add(pop(), 25.75, 0.55)            # a conta sai voando
add(whoosh(0.5), 25.8, 0.3)
add(pop(), 28.46, 0.35)            # cartão 154
for i in range(6):
    add(tick(), 30.72 + i * 0.06, 0.14)   # 6 contas pulam
add(pop(), 30.72, 0.3)
add(tick(), 38.85, 0.2)            # pinça escorrega
add(tick(), 38.95, 0.2)
add(drip(), 43.4, 0.3)             # balão enche
add(whoosh(0.6), 44.66, 0.3)       # puxa tudo
add(hum(1.6), 45.95, 0.35)         # virada: luz fria
add(whoosh(0.8), 48.9, 0.35)       # mergulho #2 (cena 21)
add(hum(1.8), 51.8, 0.25)          # queimadura
add(tick(), 53.5, 0.2)             # ímãs encaixam
add(tick(), 53.56, 0.2)

os.makedirs(OUT, exist_ok=True)
fade = np.ones(N); fade[-int(0.05 * SR):] = np.linspace(1, 0, int(0.05 * SR))  # corte seco
for name, x in (("trilha", music * fade), ("sfx", sfx * fade)):
    st = np.stack([x, x], axis=1)
    st = st / max(1e-9, np.abs(st).max()) * 0.5
    wavfile.write(os.path.join(OUT, f"{name}.wav"), SR, (st * 32767).astype(np.int16))
print("ok")
