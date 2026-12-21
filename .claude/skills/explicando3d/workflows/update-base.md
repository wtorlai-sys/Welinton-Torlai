# Workflow — ATUALIZAR BASE

Use quando o usuário trouxer: novos vídeos, novos dados do perfil, decisão sobre ideias, ou um vídeo produzido/publicado.

| Chegou | Onde registrar | Como |
|---|---|---|
| Vídeo novo para estudar | — | rodar ANALISAR VÍDEOS (gera relatório e atualiza tudo) |
| Lista/prints/CSV do perfil | `published-topics.md` | CSV: `python3 -I tools/kb.py import-export arquivo.csv`; prints/lista: transcrever à mão com fonte e data |
| Ideia aprovada / rejeitada | `suggested-ideas.md` | mudar status (`aprovada`, `rejeitada: motivo`, `em desenvolvimento`) |
| Vídeo produzido/publicado | `produced-content.md` + status da ideia `produzida` | data, ID da ideia, link, duração; métricas só se o usuário fornecer |
| Métricas de desempenho | `produced-content.md` / `published-topics.md` | valor + fonte + data da coleta; nunca estimar |
| Aprendizado novo | `analyzed-patterns.md` | OBS ou HIP, com IDs de origem |

Depois: `python3 -I tools/kb.py status` (confere consistência: IDs duplicados, links quebrados) e commit
`Explicando3D: atualizar base (resumo)`.
