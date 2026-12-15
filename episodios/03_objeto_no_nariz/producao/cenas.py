"""Renderiza a trilha de vídeo (sem legendas) do episódio 03, cena a cena.

Imagens-base (img/p*.png, Higgsfield) + clipes curtos (clips/NN.mp4, Higgsfield)
+ animação feita aqui em código (ar, conta, sonda, balão, bateria, ímãs, diagrama).
Uso: python3 cenas.py [cena ...]   -> seg/NN.mp4 (1080x1920, 30 fps)
Determinístico: partículas com semente fixa, nada de relógio.
"""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "img")
SEG = os.path.join(HERE, "seg")
W, H, FPS = 1080, 1920, 30
SS = 2                                  # supersample das placas (coordenadas da placa x2)
PW, PH = 752, 1344                      # tamanho das placas geradas

CENAS = {  # cena: (início, fim)
    "01": (0.00, 3.40), "02": (3.40, 5.50), "03": (5.50, 7.75), "04": (7.75, 9.65),
    "05": (9.65, 11.05), "06": (11.05, 14.05), "07": (14.05, 17.10), "08": (17.10, 19.55),
    "09": (19.55, 21.55), "10": (21.55, 24.35), "11": (24.35, 25.70), "12": (25.70, 27.20),
    "13": (27.20, 32.50), "14": (32.50, 34.60), "15": (34.60, 35.80), "16": (35.80, 38.10),
    "17": (38.10, 40.20), "18": (40.20, 42.95), "19": (42.95, 45.95), "20": (45.95, 48.90),
    "21": (48.90, 50.35), "22": (50.35, 53.20), "23": (53.20, 56.00), "24": (56.00, 61.47),
}

_cache = {}
def plate(name):
    if name not in _cache:
        im = Image.open(os.path.join(IMG, name + ".png")).convert("RGBA")
        _cache[name] = im.resize((PW * SS, PH * SS), Image.LANCZOS)
    return _cache[name]

def sprite(name, diam):
    key = (name, int(diam))
    if key not in _cache:
        im = Image.open(os.path.join(IMG, f"cut_{name}.png")).convert("RGBA")
        s = diam / max(im.size)
        _cache[key] = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    return _cache[key]

def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)

def lerp(a, b, k):
    return a + (b - a) * k

def cam(img, z, cx, cy, shake=(0, 0)):
    """Recorte 9:16 da placa (coordenadas da placa original) com zoom z, centrado em (cx, cy)."""
    ww = PW / z
    hh = ww * H / W
    cx = min(max(cx, ww / 2), PW - ww / 2)
    cy = min(max(cy, hh / 2), PH - hh / 2)
    x0 = min(max(0, (cx - ww / 2 + shake[0]) * SS), (PW - ww) * SS)
    y0 = min(max(0, (cy - hh / 2 + shake[1]) * SS), (PH - hh) * SS)
    return img.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + ww * SS, y0 + hh * SS))

def paste(base, spr, x, y, alpha=1.0):
    """Cola sprite centrado em (x, y) em coordenadas da placa."""
    if alpha < 1:
        spr = spr.copy(); spr.putalpha(spr.getchannel("A").point(lambda v: int(v * alpha)))
    base.alpha_composite(spr, (int(x * SS - spr.width / 2), int(y * SS - spr.height / 2)))

def glow(base, x, y, r, color, a):
    lay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse(((x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS), fill=color + (int(255 * a),))
    base.alpha_composite(lay.filter(ImageFilter.GaussianBlur(r * SS * 0.45)))

def tint_cold(im, k):
    if k <= 0:
        return im
    rgb = im.convert("RGB")
    g = ImageEnhance.Color(rgb).enhance(1 - 0.55 * k)
    g = ImageEnhance.Brightness(g).enhance(1 - 0.18 * k)
    blue = Image.new("RGB", rgb.size, (40, 70, 110))
    return Image.blend(g, blue, 0.18 * k).convert("RGBA")

# ---------- caminhos no corte sagital (coordenadas da placa p03) ----------
NOSTRIL = (690, 542)
BEAD_IN = (648, 565)
BEAD_DEEP = (585, 576)
AIR_PATH = [(640, 742), (520, 728), (380, 722), (260, 735), (214, 800), (210, 860)]   # boca -> garganta
UP_PATH = [(210, 860), (205, 760), (210, 660), (280, 625), (420, 608), (540, 590), (BEAD_DEEP[0] - 30, BEAD_DEEP[1])]

def along(path, u):
    seg = [math.dist(path[i], path[i + 1]) for i in range(len(path) - 1)]
    L = sum(seg); d = min(max(u, 0), 1) * L
    for i, s in enumerate(seg):
        if d <= s or i == len(seg) - 1:
            k = d / s if s else 0
            return lerp(path[i][0], path[i + 1][0], k), lerp(path[i][1], path[i + 1][1], k)
        d -= s

RNG = np.random.RandomState(7)
PART = RNG.rand(90, 3)

def air(base, path, t, speed, n, spread=10, alpha=0.85, head=1.0):
    lay = Image.new("RGBA", base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(n):
        ph, ox, oy = PART[i]
        u = (ph + t * speed) % 1.0
        if u > head:
            continue
        x, y = along(path, u)
        x += (ox - .5) * spread * 2; y += (oy - .5) * spread * 2
        r = 5 + 4 * ox
        a = int(255 * alpha * min(1, u * 6) * (1 - max(0, u - .85) / .15))
        d.ellipse(((x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS), fill=(235, 252, 255, a))
    base.alpha_composite(lay.filter(ImageFilter.GaussianBlur(2.5)))

# ---------- clipes ----------
def clip_frames(k):
    src = os.path.join(HERE, "clips", f"{k}.mp4")
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-an", "-vf",
                        "scale=1080:-2:flags=lanczos,crop=1080:1920", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                       capture_output=True, check=True)
    arr = np.frombuffer(p.stdout, np.uint8).reshape(-1, H, W, 3)
    return arr

def from_clip(k, n):
    fr = clip_frames(k)
    dur = len(fr) / 24.0
    sd = n / FPS
    rate = min(1.0, dur / sd)
    for i in range(n):
        j = min(len(fr) - 1, int((i / FPS) * rate * 24))
        yield Image.fromarray(fr[j])

# ---------- cenas ----------
def s02(t, T):      # cotonete fantasma se aproxima
    b = plate("p01_nariz").copy()
    k = ease(t / 1.0); tremble = math.sin(t * 60) * 2 if 1.0 < t < 1.7 else 0
    adv = k * 0.75 + (ease((t - 1.7) / 0.4) * 0.12)
    x = lerp(560, 382, adv) + tremble; y = lerp(760, 556, adv)      # ponta do algodão
    swab(b, x, y, 0.55, 320, 330, (16, 24))
    return cam(b, lerp(1.0, 1.08, t / T), 405, 600)

def s03(t, T):      # mergulho: conta vai para o fundo
    if t < 0.4:
        b = plate("p01_nariz").copy()
        swab(b, 405, 582, 0.55, 320, 330, (16, 24))
        f = cam(b, lerp(1.08, 2.6, ease(t / 0.4)), 405, 558)
        return f
    b = plate("p03_corte").copy()
    k = ease((t - 0.6) / 1.1)
    bx, by = lerp(*[BEAD_IN[0], BEAD_DEEP[0]], k), lerp(BEAD_IN[1], BEAD_DEEP[1], k)
    paste(b, sprite("conta", 40 * SS), bx, by)
    fade = 1 - ease((t - 1.75) / 0.4)
    if fade > 0:   # ponta do cotonete fantasma empurrando por trás
        swab(b, bx + 24, by - 4, 0.5 * fade)
    z = lerp(2.4, 1.7, ease((t - 0.4) / 0.6))
    f = cam(b, z, 600, 600)
    if t < 0.55:
        f = Image.blend(f.convert("RGB"), Image.new("RGB", (W, H), (234, 247, 250)), 1 - (t - 0.4) / 0.15).convert("RGBA")
    return f

def swab(b, x, y, a, dx=260, dy=-70, r=(18, 11)):
    """Cotonete fantasma desenhado: ponta de algodão em (x, y), haste saindo pela narina."""
    lay = Image.new("RGBA", b.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.line((x * SS, y * SS, (x + dx) * SS, (y + dy) * SS), fill=(250, 250, 250, 255), width=9 * SS)
    d.ellipse(((x - r[0]) * SS, (y - r[1]) * SS, (x + r[0]) * SS, (y + r[1]) * SS), fill=(255, 255, 255, 255))
    lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    b.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.5)))

def kb(name, z0, z1, cx, cy, cx1=None, cy1=None):
    def fn(t, T):
        k = ease(t / T)
        return cam(plate(name), lerp(z0, z1, k), lerp(cx, cx1 or cx, k), lerp(cy, cy1 or cy, k))
    return fn

def s06(t, T):
    b = plate("p06_dedo").copy()
    if t > 1.6:
        a = 0.35 + 0.25 * math.sin((t - 1.6) * 6)
        glow(b, 325, 730, 34, (255, 255, 255), a)
    return cam(b, lerp(1.0, 1.1, ease(t / T)), 420, 720)

def corte_base(bead=BEAD_DEEP, cold=0):
    b = plate("p03_corte").copy()
    paste(b, sprite("conta", 40 * SS), *bead)
    return b

def s08(t, T):      # sopro devagar até resistência
    b = corte_base()
    air(b, AIR_PATH, t, 0.35, 40, head=min(1, t / 1.2))
    p = ease((t - 1.0) / 1.2)
    glow(b, 220, 780, 45 + 25 * p, (255, 255, 255), 0.25 * p)
    return cam(b, 1.25, 420, 720)

def s09(t, T):      # sopro curto e rápido
    b = corte_base()
    air(b, AIR_PATH, t, 1.6, 70, alpha=0.95)
    glow(b, 214, 820, 70, (255, 255, 255), 0.35)
    sh = (math.sin(t * 50) * 3 * (1 - t / T), 0)
    return cam(b, 1.25, 420, 720, sh)

def s10(t, T):      # ar rebate e sobe
    b = corte_base()
    k = min(1, t / 1.2)
    air(b, UP_PATH, t, 0.9, 60, head=k)
    if t < 1.0:
        glow(b, 212, 865, 40, (255, 255, 255), 0.5 * (1 - t))
    z = lerp(1.25, 1.6, ease((t - 1.0) / 1.8))
    return cam(b, z, lerp(420, 450, ease(t / T)), lerp(720, 640, ease(t / T)))

def s11(t, T):      # ar empurra a conta por trás
    b = plate("p03_corte").copy()
    air(b, UP_PATH, t + 2.8, 1.2, 70)
    push = 6 * math.sin(t * 30) * ease(t / T)
    glow(b, BEAD_DEEP[0] - 28, BEAD_DEEP[1], 30, (255, 255, 255), 0.5 * ease(t / T))
    paste(b, sprite("conta", 40 * SS), BEAD_DEEP[0] + push, BEAD_DEEP[1])
    return cam(b, lerp(1.6, 2.1, ease(t / T)), 560, 600)

def s12(t, T):      # a conta sai voando (frontal)
    b = plate("p02_limpo").copy()
    def pos(k):
        return lerp(398, 60, k), lerp(560, 260, k) - 80 * math.sin(k * math.pi), lerp(44, 230, k ** 1.4)
    k = min(1.0, t / 0.6) ** 1.3
    for g in range(5):     # rastro
        kk = k - 0.05 * (g + 1)
        if 0 < kk < 1 and k < 1:
            x, y, d = pos(kk); paste(b, sprite("conta", d * SS), x, y, 0.22 - g * 0.04)
    if k < 1:
        x, y, d = pos(k); paste(b, sprite("conta", d * SS), x, y)
    sh = (math.sin(t * 70) * 5 * max(0, 1 - t / 0.5), math.cos(t * 55) * 4 * max(0, 1 - t / 0.5))
    return cam(b, lerp(1.12, 1.0, ease(t / T)), 405, 600, sh)

GRAD = None
def gradient():
    global GRAD
    if GRAD is None:
        y = np.linspace(0, 1, H)[:, None, None]
        top, bot = np.array([142, 219, 208]), np.array([234, 247, 250])
        GRAD = Image.fromarray((top * (1 - y) + bot * y).repeat(W, 1).astype(np.uint8)).convert("RGBA")
    return GRAD

def s13(t, T):      # 154 crianças -> 6 de cada 10
    tt = CENAS["13"][0] + t
    b = gradient().copy(); d = ImageDraw.Draw(b)
    cols, rows = 14, 11
    k_in = ease((tt - 28.3) / 0.6)
    k_col = ease((tt - 29.6) / 0.6)
    gx0, gy0, step = 160, 760, 54
    tx0 = 140
    for i in range(154):
        c, r = i % cols, i // cols
        ax, ay = gx0 + c * step + 27, gy0 + r * step
        if i < 10:
            bx, by = tx0 + i * 89 + 44, 1050
        else:
            bx, by = W / 2, 1050
        x, y = lerp(ax, bx, k_col), lerp(ay, by, k_col)
        appear = ease((tt - 28.3 - i * 0.004) / 0.25)
        if i >= 10:
            appear *= 1 - k_col
        if appear <= 0:
            continue
        rr = (13 if i >= 10 else lerp(13, 36, k_col)) * appear
        if i < 10 and k_col > 0.5:
            continue
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(30, 42, 51, int(200 * appear)))
    if k_col > 0.5:
        for i in range(10):
            x = tx0 + i * 89 + 44
            jump = ease((tt - 30.72 - i * 0.06) / 0.3) if i < 6 else 0
            y = 1050 - 150 * jump
            spr = sprite("conta", 70)
            if i < 6:
                b.alpha_composite(spr, (int(x - spr.width / 2), int(y - spr.height / 2)))
            else:
                g = spr.convert("LA").convert("RGBA"); g.putalpha(spr.getchannel("A").point(lambda v: int(v * .55)))
                b.alpha_composite(g, (int(x - g.width / 2), int(y - g.height / 2)))
    return b

def s17(t, T):
    sh = (math.sin(t * 45) * 6 * max(0, 1 - abs(t - 0.75) / 0.35), 0)
    return cam(plate("p10_escorrega"), lerp(1.15, 1.45, ease(t / T)), 600, 700, sh)

def catheter(b, pts, width=7):
    d = ImageDraw.Draw(b)
    sp = [(x * SS, y * SS) for x, y in pts]
    d.line(sp, fill=(255, 255, 255, 235), width=width * SS, joint="curve")
    d.line(sp, fill=(170, 210, 245, 255), width=(width - 3) * SS, joint="curve")

CATH = [(760, 520), (NOSTRIL[0], NOSTRIL[1] - 6), (630, 552), (BEAD_DEEP[0], BEAD_DEEP[1] - 26), (BEAD_DEEP[0] - 40, BEAD_DEEP[1] - 8)]

def cath_pts(u):
    seg = [math.dist(CATH[i], CATH[i + 1]) for i in range(len(CATH) - 1)]
    L = sum(seg) * u; out = [CATH[0]]
    for i, s in enumerate(seg):
        if L >= s:
            out.append(CATH[i + 1]); L -= s
        else:
            k = L / s
            out.append((lerp(CATH[i][0], CATH[i + 1][0], k), lerp(CATH[i][1], CATH[i + 1][1], k))); break
    return out

def s18(t, T):      # sonda passa por trás
    b = corte_base()
    pts = cath_pts(ease(t / 2.2))
    catheter(b, pts)
    return cam(b, lerp(2.2, 2.4, t / T), 640, 580)

def s19(t, T):      # balão enche e puxa tudo
    tt = CENAS["19"][0] + t
    inf = ease((tt - 43.3) / 0.6)
    pull = ease((tt - 44.66) / 1.0) * 190
    b = plate("p03_corte").copy()
    pts = [(x + pull, y) for x, y in CATH]
    catheter(b, pts)
    bx, by = BEAD_DEEP[0] - 40 + pull, BEAD_DEEP[1] - 4
    r = 4 + 20 * inf
    lay = Image.new("RGBA", b.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse(((bx - r) * SS, (by - r * .8) * SS, (bx + r) * SS, (by + r * .8) * SS),
                                fill=(140, 195, 245, 190), outline=(255, 255, 255, 230), width=2 * SS)
    paste(b, sprite("conta", 40 * SS), BEAD_DEEP[0] + pull, BEAD_DEEP[1])
    b.alpha_composite(lay)
    return cam(b, lerp(2.4, 2.0, ease(t / T)), lerp(640, 700, ease((tt - 44.66) / 1.2)), 580)

def s20(t, T):
    f = cam(plate("p11_bateria"), lerp(1.0, 1.25, ease(t / T)), 376, 900)
    return f

def battery_scene(t, T, z0, z1, burn):
    b = plate("p03_corte").copy()
    paste(b, sprite("bateria", 52 * SS).rotate(70, expand=True), *BEAD_IN)
    if burn > 0:
        lay = Image.new("RGBA", b.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for i in range(4):
            r = (26 + i * 13) * (0.3 + 0.7 * burn)
            a = int(170 * burn * (1 - i * 0.2))
            x, y = BEAD_IN
            d.ellipse(((x - r) * SS, (y - r * .75) * SS, (x + r) * SS, (y + r * .75) * SS),
                      outline=(60, 40, 35, a), width=int(7 * SS))
        b.alpha_composite(lay.filter(ImageFilter.GaussianBlur(5)))
        paste(b, sprite("bateria", 52 * SS).rotate(70, expand=True), *BEAD_IN)
    f = cam(b, lerp(z0, z1, ease(t / T)), 630, 590)
    return tint_cold(f, 0.8)

def s21(t, T):
    return battery_scene(t, T, 1.4, 2.4, 0)

def s22(t, T):
    return battery_scene(t, T, 2.4, 2.8, ease(t / (T - 0.4)))

def s23(t, T):      # ímãs, um em cada narina
    b = plate("p02_limpo").copy()
    k = ease(t / 0.6)
    L, R = (396, 560), (527, 572)
    lay = Image.new("RGBA", b.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(3):
        off = (i - 1) * 16
        ph = (t * 1.5 + i * 0.33) % 1
        d.arc(((L[0] + 20) * SS, (L[1] - 30 + off) * SS, (R[0] - 20) * SS, (R[1] + 30 + off) * SS),
              200, 340, fill=(255, 255, 255, int(200 * k * (1 - ph))), width=3 * SS)
    b.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.5)))
    pinch = 4 * ease((t - 0.8) / 0.8)
    paste(b, sprite("ima", 64 * SS).rotate(80, expand=True), L[0] + pinch, L[1], 0.6 * k)
    paste(b, sprite("ima", 64 * SS).rotate(100, expand=True), R[0] - pinch, R[1], 0.6 * k)
    glow(b, (L[0] + R[0]) / 2, (L[1] + R[1]) / 2, 28, (70, 40, 40), 0.45 * ease((t - 0.8) / 1.0))
    f = cam(b, lerp(1.5, 1.7, ease(t / T)), 462, 600)
    return tint_cold(f, 0.6)

FN = {
    "02": s02, "03": s03, "04": kb("p04_mae", 1.0, 1.08, 376, 700), "05": kb("p05_perfil", 1.0, 1.1, 300, 520),
    "06": s06, "08": s08, "09": s09, "10": s10, "11": s11, "12": s12, "13": s13,
    "14": kb("p08_medico", 1.0, 1.1, 330, 560), "15": kb("p01_nariz", 1.0, 1.25, 405, 600, 400, 570),
    "16": kb("p09_pinca", 1.0, 1.12, 500, 680), "17": s17, "18": s18, "19": s19, "20": s20, "21": s21,
    "22": s22, "23": s23, "24": kb("p02_limpo", 1.12, 1.0, 405, 600),
}
CLIPES = {"01", "04", "05", "07", "14", "16"}

def render(k):
    a, b = CENAS[k]
    n = int(round(b * FPS)) - int(round(a * FPS))
    out = os.path.join(SEG, f"{k}.mp4")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "medium",
                           "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    if k in CLIPES and os.path.exists(os.path.join(HERE, "clips", f"{k}.mp4")):
        frames = from_clip(k, n)
    else:
        frames = (FN[k](i / FPS, n / FPS) for i in range(n))
    for im in frames:
        ff.stdin.write(im.convert("RGB").tobytes())
    ff.stdin.close(); ff.wait()
    return out

if __name__ == "__main__":
    os.makedirs(SEG, exist_ok=True)
    for k in (sys.argv[1:] or sorted(CENAS)):
        render(k); print("cena", k, flush=True)
