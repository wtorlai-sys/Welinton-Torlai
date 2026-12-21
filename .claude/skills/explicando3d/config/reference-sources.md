# Fontes de referência

## Fonte principal — perfil do Facebook
- **Link fornecido:** https://www.facebook.com/share/1ADyUMfxHi/?mibextid=wwXIfr
- **Nome:** "Explicando 3D" — ✅ confirmado em 2026-12-21 (o link de share redireciona para o perfil).
- **Dados públicos do cabeçalho (sem login, 2026-12-21):** 182.780 seguidores · 392.714 "falando sobre isso" ·
  bio: "🧊 Como as coisas funcionam por dentro / 🎬 Explicado em 3D, em 1 minuto / 👇 Como eu faço esses vídeos".
- **Evidência anterior do nome:** `[OBS]` Os CTAs falados de V02 ("siga o Explicando 3D") e V04 ("segue o perfil para
  mais explicações em 3D") citam esse nome, e V01/V03 têm marca d'água "Explicando3d". 
- **URL canônica:** https://www.facebook.com/people/Explicando-3D/61595973933274/ (id 61595973933274)

## Escada de acesso (tente em ordem; pare na primeira que funcionar)
1. **Fetch direto** (`curl`/web-fetch) do link de share e da URL canônica, com cliente honesto (sem user agent falso).
   Testado em 2026-12-21 com a rede liberada: HTTP 400 — na prática **não funciona sem login**. Tente uma vez e passe ao 2.
2. **Navegador autenticado autorizado pelo usuário**: Claude in Chrome, navegador do app desktop ou computador do usuário
   conectado (Remote Control). Abrir a aba "Reels"/"Vídeos" do perfil, rolar e anotar título/legenda, data e métricas visíveis.
3. **Material do usuário**: exportação do Meta Business Suite (CSV) → `python3 -I tools/kb.py import-export arquivo.csv`;
   prints de tela; lista de links de reels; os próprios vídeos baixados (→ ANALISAR VÍDEOS).
4. **Nada funcionou**: diga isso claramente, siga só com a base local e marque toda conclusão como
   "não verificada no perfil nesta data".

Se o bloqueio for de rede da sessão (erro de proxy/DNS), chame `update_environment` com `add_allowed_hosts`
(`www.facebook.com`, e `m.facebook.com` se útil) — o usuário aprova num cartão. Não peça por mensagem.

## O que registrar a cada consulta bem-sucedida
- Em `database/published-topics.md`: cada vídeo visível (título/legenda, data, URL, métricas se aparecerem, tema, formato).
- Neste arquivo: uma linha no log abaixo.

## Log de acesso
| Data | Método | Resultado | Observação |
|---|---|---|---|
| 2026-12-21 | curl direto (proxy da sessão) | ❌ falhou | Proxy recusou `www.facebook.com` (HTTP 403 — host não liberado na rede da sessão) |
| 2026-12-21 | web-fetch (agente) | ❌ falhou | `getaddrinfo ENOTFOUND www.facebook.com` e `m.facebook.com` — host fora da rede permitida |
| 2026-12-21 | curl direto após liberar `www.facebook.com`/`m.facebook.com` na rede | ❌ falhou | HTTP 400, página "Error": o Facebook recusa acesso anônimo automatizado. Não se tenta disfarçar o cliente (user agent falso). Próximo passo: navegador autenticado do usuário ou exportação CSV |
| 2026-12-21 | curl direto (cliente padrão, seguindo redirecionamento) | ⚠️ parcial | Perfil abriu (HTTP 200): nome, URL, seguidores e bio lidos. Lista de vídeos NÃO vem no HTML sem login; `m.facebook.com` redireciona para login |

## Fontes secundárias (vídeos de referência fornecidos)
Ver `database/reference-videos.md`. São a única evidência atual sobre o perfil. `[OBS]` Os 4 são do "Explicando 3D":
V02 e V04 nomeiam o perfil no CTA falado; V01 e V03 trazem a marca d'água "Explicando3d". O perfil usa dois estilos de
produção (ver `database/analyzed-patterns.md` §Estilos).
