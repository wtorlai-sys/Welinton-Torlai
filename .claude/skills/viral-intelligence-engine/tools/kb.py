#!/usr/bin/env python3
"""
Viral Intelligence Engine — utilitário da base de conhecimento (database/*.md).

  python3 -I kb.py check "bananeira cacho"     tema já existe? (publicados, referências, sugeridas, produzidas)
  python3 -I kb.py check-file NOME.mp4         arquivo já analisado?
  python3 -I kb.py next-id                     próximos IDs livres (Vxx, Innn)
  python3 -I kb.py status                      contagens + checagem de consistência
  python3 -I kb.py import-export posts.csv     importa CSV (Meta Business Suite ou similar) para published-topics.md

A base é Markdown com tabelas; este script só lê/acrescenta linhas, não reescreve conteúdo existente.
"""
import csv, datetime, os, re, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, "database")
FILES = {
    "publicado no perfil": "published-topics.md",
    "vídeo de referência": "reference-videos.md",
    "ideia sugerida": "suggested-ideas.md",
    "conteúdo produzido": "produced-content.md",
}
STOP = set("a o as os um uma uns umas de da do das dos e em no na nos nas para pra por com sem que se como qual quais "
           "porque por que é ser ter seu sua seus suas ele ela eles elas voce você isso esse essa este esta mais muito "
           "dar fazer faz vez the of and to in how what why".split())


def norm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9 ]+", " ", s)


def tokens(s):
    out = set()
    for t in norm(s).split():
        if t in STOP or len(t) < 3:
            continue
        out.add(t[:-1] if t.endswith("s") and len(t) > 4 else t)  # plural simples
    return out


def table_rows(path):
    """Linhas de dados de todas as tabelas markdown do arquivo (ignora cabeçalho e separador)."""
    if not os.path.exists(path):
        return []
    rows, header = [], None
    for ln in open(path, encoding="utf-8"):
        ln = ln.rstrip("\n")
        if not ln.startswith("|"):
            header = None
            continue
        cells = [c.strip() for c in ln.strip("|").split("|")]
        if header is None:
            header = cells
            continue
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
            continue
        rows.append(dict(zip(header, cells)) | {"_raw": ln})
    return rows


def cmd_check(query):
    q = tokens(query)
    if not q:
        sys.exit("Consulta vazia depois de remover palavras comuns.")
    hits = []
    for label, fn in FILES.items():
        for r in table_rows(os.path.join(DB, fn)):
            t = tokens(r["_raw"])
            inter = q & t
            if inter:
                hits.append((len(inter) / len(q), label, fn, r, sorted(inter)))
    hits.sort(key=lambda h: -h[0])
    print(f"Consulta: {query!r} → termos {sorted(q)}")
    if not hits:
        print("Nenhuma ocorrência na base. (Lembre: a base só sabe o que foi registrado; confira o perfil se possível.)")
        return
    for score, label, fn, r, inter in hits[:15]:
        ident = r.get("ID") or next(iter(r.values()))
        tema = next((r[k] for k in ("Tema", "Título provisório", "Título/legenda", "Assunto")
                     if r.get(k) and not r[k].startswith("(")), "")
        flag = "ALTA" if score >= 0.6 else ("MÉDIA" if score >= 0.34 else "baixa")
        print(f"  [{flag} {score:.0%}] {label} ({fn}) {ident} — {tema}  · termos: {', '.join(inter)}")
    if hits[0][0] >= 0.6:
        print("→ Sobreposição ALTA: só siga com um novo ângulo justificado (descoberta, pergunta, história ou estrutura).")


def max_id(fn, prefix, width):
    nums = [int(m) for m in re.findall(rf"\b{prefix}(\d{{{width}}})\b", open(os.path.join(DB, fn), encoding="utf-8").read())] \
        if os.path.exists(os.path.join(DB, fn)) else []
    return max(nums) if nums else 0


def cmd_next_id():
    v = max_id("reference-videos.md", "V", 2) + 1
    i = max(max_id("suggested-ideas.md", "I", 3), max_id("produced-content.md", "I", 3)) + 1
    p = max_id("published-topics.md", "P", 3) + 1
    print(f"Próximo vídeo de referência: V{v:02d}\nPróxima ideia: I{i:03d}\nPróximo item publicado: P{p:03d}")


def cmd_check_file(name):
    base = norm(os.path.basename(name))[:40]
    found = [r for r in table_rows(os.path.join(DB, "reference-videos.md")) if base and base[:20] in norm(r["_raw"])]
    if found:
        for r in found:
            print("Já analisado:", r.get("ID"), "—", r.get("Tema", ""))
    else:
        print("Arquivo não encontrado no registro (compare também tema e duração antes de reanalisar).")


def cmd_status():
    problems = []
    for label, fn in FILES.items():
        rows = table_rows(os.path.join(DB, fn))
        ids = [r.get("ID", "") for r in rows if r.get("ID")]
        dup = {x for x in ids if ids.count(x) > 1}
        print(f"{fn:24s} {len(rows):3d} linhas" + (f"  ⚠ IDs duplicados: {sorted(dup)}" if dup else ""))
        if dup:
            problems.append(fn)
    for r in table_rows(os.path.join(DB, "reference-videos.md")):
        for link in re.findall(r"\(([^)]+\.md)\)", r["_raw"]):
            if not os.path.exists(os.path.join(DB, link)):
                problems.append(link)
                print(f"  ⚠ relatório ausente: {link}")
    proj = os.path.join(DB, "projects")
    print(f"projects/                {len([f for f in os.listdir(proj) if f.endswith('.md')]) if os.path.isdir(proj) else 0:3d} pacotes")
    src = os.path.join(ROOT, "config", "reference-sources.md")
    log = [r for r in table_rows(src) if re.match(r"\d{4}-\d{2}-\d{2}", r.get("Data", ""))]
    if log:
        last = log[-1]
        print(f"Última tentativa no perfil: {last['Data']} via {last.get('Método')} → {last.get('Resultado')}")
        ok = [r for r in log if "✅" in r.get("Resultado", "")]
        print("Última consulta BEM-SUCEDIDA ao perfil:", ok[-1]["Data"] if ok else "nunca")
    print("OK" if not problems else f"{len(problems)} problema(s)")


HEAD = {
    "title": ["título", "titulo", "title", "nome"],
    "desc": ["descrição", "descricao", "description", "legenda", "caption", "texto"],
    "date": ["horário de publicação", "horario de publicacao", "publish time", "data de publicação", "data", "date", "created"],
    "url": ["link permanente", "permalink", "url", "link"],
    "views": ["visualizações", "visualizacoes", "views", "reproduções", "reproducoes", "plays", "alcance", "reach"],
    "reactions": ["reações", "reacoes", "reactions", "curtidas", "likes"],
    "comments": ["comentários", "comentarios", "comments"],
    "shares": ["compartilhamentos", "shares"],
}


def pick(row, key):
    for col, val in row.items():
        c = norm(col or "").strip()
        if any(c == norm(h).strip() or c.startswith(norm(h).strip()) for h in HEAD[key]):
            if val and val.strip():
                return val.strip()
    return ""


def cmd_import(path):
    fn = os.path.join(DB, "published-topics.md")
    text = open(fn, encoding="utf-8").read()
    with open(path, encoding="utf-8-sig", newline="") as f:
        sample = f.read(4096)
        f.seek(0)
        dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
        rows = list(csv.DictReader(f, dialect=dialect))
    nxt = max_id("published-topics.md", "P", 3) + 1
    today = datetime.date.today().isoformat()
    new, skipped = [], 0
    for r in rows:
        url, title = pick(r, "url"), pick(r, "title") or pick(r, "desc")[:120]
        if not (url or title):
            continue
        if (url and url in text) or (title and f"| {title} |" in text):
            skipped += 1
            continue
        metrics = "; ".join(f"{k}={pick(r, k)}" for k in ("views", "reactions", "comments", "shares") if pick(r, k)) or "não informado"
        clean = lambda s: s.replace("|", "/").replace("\n", " ")
        new.append(f"| P{nxt:03d} | (classificar) | (preencher) | (classificar) | {clean(title)} | {clean(pick(r, 'date'))} | "
                   f"{url} | {clean(metrics)} | export CSV {os.path.basename(path)} | {today} |")
        nxt += 1
    if not new:
        print(f"Nada novo para importar ({skipped} já existiam).")
        return
    lines = text.rstrip("\n").split("\n")
    last = max(i for i, ln in enumerate(lines) if ln.startswith("|"))
    lines[last + 1:last + 1] = new
    open(fn, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(f"Importados {len(new)} itens ({skipped} já existiam). Agora classifique Tema/Palavras-chave/Formato de cada um.")


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    c, args = sys.argv[1], sys.argv[2:]
    if c == "check" and args:
        cmd_check(" ".join(args))
    elif c == "check-file" and args:
        cmd_check_file(args[0])
    elif c == "next-id":
        cmd_next_id()
    elif c == "status":
        cmd_status()
    elif c == "import-export" and args:
        cmd_import(args[0])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
