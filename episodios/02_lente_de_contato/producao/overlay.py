"""Gera a camada de legendas + cartões (PNG RGBA, 30 fps, 1080x1920) do episódio 02.

Uso: python3 overlay.py  -> producao/overlay/f_00000.png ...
Texto da legenda = texto do roteiro; tempos = audio/timestamps.json (Whisper).
Determinístico: sem aleatoriedade.
"""
import json, os, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.dirname(HERE)
OUT = os.path.join(HERE, "overlay")
W, H, FPS, DUR = 1080, 1920, 30, 64.13
WHITE, INK, CORAL = (255, 255, 255, 255), (30, 42, 51, 255), (255, 90, 60, 255)
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
F_CAP = ImageFont.truetype(FONT, 92)
F_CARD_NUM = ImageFont.truetype(FONT, 120)
F_CARD_TXT = ImageFont.truetype(FONT, 56)
F_SIG = ImageFont.truetype(FONT, 40)

# --- cenas (fim, altura da legenda em fração da tela) ---
SCENES = [(2.80,.64),(6.35,.64),(9.85,.70),(12.15,.70),(15.10,.70),(16.90,.30),(19.15,.64),
          (20.85,.64),(24.70,.66),(27.50,.30),(31.30,.66),(34.35,.66),(38.35,.66),(41.85,.66),
          (45.20,.66),(47.60,.66),(50.60,.66),(52.75,.66),(56.25,.72),(59.70,.30),(64.13,.64)]

def cap_y(t):
    for end, y in SCENES:
        if t < end:
            return y
    return SCENES[-1][1]

# --- palavras: Whisper com correções do roteiro ---
segs = json.load(open(os.path.join(EP, "audio", "timestamps.json")))["segs"]
words = []
for s in segs:
    ws = [list(w) for w in s["w"]]
    i = 0
    while i < len(ws):
        a, b, t = ws[i]
        nxt = ws[i + 1][2] if i + 1 < len(ws) else ""
        if t == "há" and nxt == "via":                 # "havia"
            words.append([a, ws[i + 1][1], "havia"]); i += 2; continue
        if t == "a" and nxt.rstrip(".,?!") == "força":                # "à força"
            t = "à"
        if t == "a" and nxt == "lente" and ws[i - 1][2] == "usava":  # roteiro: "usava lente"
            i += 1; continue
        words.append([a, b, t]); i += 1

FOCUS = {"atrás", "película", "bolso", "presa", "lave", "soro", "baixo", "gelatinosa?", "pinçar.",
         "vira", "esperavam.", "67", "azulada.", "17", "10.", "35", "incômodo", "fundos", "força.",
         "oftalmologista.", "Inglaterra,", "bolso."}

# grupos de até 3 palavras, quebrando em pontuação
LIGA = {"o", "a", "os", "as", "de", "do", "da", "dos", "das", "e", "se", "que", "um", "uma",
        "no", "na", "em", "por", "para", "foi", "ou", "é", "ela", "mais", "não", "à", "nem"}
groups, cur = [], []
for w in words:
    cur.append(w)
    if re.search(r"[.,?!]$", w[2]):
        groups.append(cur); cur = []
    elif len(cur) == 3:
        if cur[-1][2].lower() in LIGA:          # não terminar grupo em palavra de ligação
            groups.append(cur[:-1]); cur = cur[-1:]
        else:
            groups.append(cur); cur = []
if cur:
    groups.append(cur)
for gi, g in enumerate(groups):
    start = g[0][0]
    nxt = groups[gi + 1][0][0] if gi + 1 < len(groups) else DUR
    end = min(nxt, g[-1][1] + 0.6)
    g.insert(0, (start, end))

def outlined(draw, xy, text, font, fill, stroke=8):
    draw.text(xy, text, font=font, fill=fill, stroke_width=stroke, stroke_fill=INK)

def draw_caption(img, t):
    for g in groups:
        (s, e), ws = g[0], g[1:]
        if not (s <= t < e):
            continue
        k = min(1.0, (t - s) / (4 / FPS))            # pop de 4 quadros
        scale = 0.85 + 0.15 * k
        font = ImageFont.truetype(FONT, int(100 * scale))
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        sp = d.textlength(" ", font=font)
        widths = [d.textlength(w[2], font=font) for w in ws]
        total = sum(widths) + sp * (len(ws) - 1)
        if total > W * 0.86:                          # quebra em 2 linhas se não couber
            lines = [ws[:2], ws[2:]] if len(ws) == 3 else [ws[:1], ws[1:]]
        else:
            lines = [ws]
        y0 = int(H * cap_y(s)) - (len(lines) * 120) // 2
        for li, line in enumerate(lines):
            lw = sum(d.textlength(w[2], font=font) for w in line) + sp * (len(line) - 1)
            x = (W - lw) / 2
            for w in line:
                col = CORAL if w[2] in FOCUS else WHITE
                # sombra
                d.text((x + 4, y0 + li * 120 + 6), w[2], font=font, fill=(0, 0, 0, 110),
                       stroke_width=8, stroke_fill=(0, 0, 0, 110))
                outlined(d, (x, y0 + li * 120), w[2], font, col)
                x += d.textlength(w[2], font=font) + sp
        img.alpha_composite(layer)
        return

def card(img, t, t_in, t_out, num, label, cy):
    if not (t_in <= t < t_out):
        return
    k = min(1.0, (t - t_in) / (6 / FPS))
    scale = 0.6 + 0.4 * (1 - (1 - k) ** 3) + (0.06 * (1 - abs(2 * k - 1)) if k < 1 else 0)
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    nw = d0.textlength(num, font=F_CARD_NUM)
    lw = d0.textlength(label, font=F_CARD_TXT) if label else 0
    bw, bh = int(max(nw, lw) + 110), (250 if label else 180)
    box = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(box)
    d.rounded_rectangle((0, 0, bw - 1, bh - 1), radius=36, fill=(30, 42, 51, 225))
    d.text(((bw - nw) / 2, 18), num, font=F_CARD_NUM, fill=CORAL)
    if label:
        d.text(((bw - lw) / 2, 160), label, font=F_CARD_TXT, fill=WHITE)
    box = box.resize((max(1, int(bw * scale)), max(1, int(bh * scale))), Image.LANCZOS)
    img.alpha_composite(box, (int((W - box.width) / 2), int(H * cy - box.height / 2)))

def counter_value(t):
    if 42.18 <= t < 45.2:
        return min(17, 1 + int((t - 42.18) / 0.86 * 16))
    if 45.2 <= t < 47.6:
        return min(27, 17 + int(max(0.0, t - 46.98) / 0.36 * 10))
    return None

def main():
    os.makedirs(OUT, exist_ok=True)
    sig = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sig).text((64, 300), "HS", font=F_SIG, fill=(255, 255, 255, 102),
                             stroke_width=3, stroke_fill=(30, 42, 51, 102))
    n = int(round(DUR * FPS))
    for f in range(n):
        t = f / FPS
        img = sig.copy()
        card(img, t, 35.86, 38.35, "67", "anos", 0.22)
        v = counter_value(t)
        if v is not None:
            card(img, t, 42.18, 47.60, str(v), "lentes", 0.22)
        card(img, t, 49.34, 50.60, "35", "anos", 0.22)
        draw_caption(img, t)
        img.save(os.path.join(OUT, f"f_{f:05d}.png"), compress_level=1)
    print("frames", n, "grupos", len(groups))

if __name__ == "__main__":
    main()
