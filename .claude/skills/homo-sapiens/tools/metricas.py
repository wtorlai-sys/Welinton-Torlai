"""Métricas de ritmo a partir da pasta gerada por analisar_video.sh.
Uso: python3 -I metricas.py <pasta_saida>"""
import sys, json, os
d = sys.argv[1]
cuts = [float(x) for x in open(os.path.join(d, "cortes.txt")).read().split()]
dur = None
for line in open(os.path.join(d, "info.txt")):
    if "duration=" in line:
        dur = float(line.split("duration=")[1].split("|")[0])
bounds = [0.0] + cuts + ([dur] if dur else [])
shots = [b - a for a, b in zip(bounds, bounds[1:]) if b > a]
print(f"duração: {dur:.1f}s" if dur else "duração: ?")
print(f"planos: {len(shots)} | médio {sum(shots)/len(shots):.2f}s | máx {max(shots):.1f}s | mín {min(shots):.1f}s")
tj = os.path.join(d, "transcricao.json")
if os.path.exists(tj):
    t = json.load(open(tj))
    words = [w for s in t["segs"] for w in s["w"]]
    if words:
        end = words[-1][1]
        starts = [s["s"] for s in t["segs"]]
        near = sum(1 for c in cuts if min(abs(c - x) for x in starts) < 0.6)
        print(f"idioma: {t['lang']} | palavras: {len(words)} | segmentos de fala: {len(starts)} | {len(words)/end*60:.0f} palavras/min")
        print(f"fala termina em {end:.1f}s" + (f" | sobra após fala: {dur-end:.1f}s" if dur else ""))
        print(f"cortes a <0,6s de início de segmento: {near}/{len(cuts)}")
