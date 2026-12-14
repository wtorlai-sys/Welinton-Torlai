# Skill HOMO SAPIENS

Estúdio de shorts verticais (9:16) de curiosidade científica e corpo humano em **3D estilizado-realista (macro clínico de partes do corpo)**, em português do Brasil, com foco em **Facebook Reels**. Construída a partir da engenharia reversa de 3 vídeos do perfil TikTok `@homosapienstv` e da investigação pública do perfil.

## Como usar
No Claude Code, dentro deste projeto, peça normalmente — a skill é carregada pela descrição — ou chame direto:
```
/homo-sapiens me dá 5 ideias de "Bicho vs corpo"
/homo-sapiens roteiro da ideia 2
/homo-sapiens storyboard e prompts desse roteiro
/homo-sapiens revisa este storyboard pelo checklist
/homo-sapiens analisa estes vídeos de referência: <arquivos>
```
Para usar em outros projetos, copie a pasta `homo-sapiens/` para `~/.claude/skills/` (pessoal) ou para `.claude/skills/` do outro projeto.

## Estrutura
```
homo-sapiens/
├── SKILL.md                    ← ponto central: regras, DNA resumido, roteador de modos
├── README.md
├── research/                   ← engenharia reversa (não precisa refazer)
│   ├── perfil_referencia.md    ← perfil, linha do tempo, 12 perguntas, oportunidades, limitações
│   ├── analise_video_01.md     ← piercing → farpa
│   ├── analise_video_02.md     ← cera → inseto no ouvido
│   ├── analise_video_03.md     ← cirurgia a laser no olho
│   ├── comparacao_dos_videos.md← matriz de padrões e fórmula estrutural
│   └── dna_criativo.md         ← identidade visual, narrativa e editorial
├── visual/
│   ├── guia_consistencia_visual.md ← modelagem, materiais, paleta, luz, câmera, legendas
│   └── fichas_personagens.md   ← paciente, mãos do profissional, kit de instrumentos, ambientes, ficha de episódio
├── templates/
│   ├── gerador_de_ideias.md    ← motor de combinação + 11 campos + notas
│   ├── roteiro.md              ← regras de escrita, orçamento de palavras, ElevenLabs
│   ├── storyboard.md           ← 15 campos por cena
│   ├── prompts_animacao.md     ← caminho 3D real e caminho IA
│   └── checklist_qualidade.md
├── workflows/
│   ├── engenharia_reversa.md   ← analisar novas referências
│   ├── pesquisa_de_assuntos.md
│   ├── verificacao_cientifica.md
│   ├── producao_de_video.md    ← pipeline ponta a ponta, SFX e trilha
│   └── adaptacao_facebook.md   ← specs, post, plano de testes
├── tools/
│   ├── analisar_video.sh       ← cortes, folhas de contato, loudness, transcrição
│   ├── transcrever.py          ← faster-whisper com tempo por palavra
│   └── metricas.py             ← ritmo e alinhamento corte × fala
└── exemplos/
    └── demo_01_anzol_ferrao.md ← teste completo da skill
```

## O que foi verificado e o que não foi
- **Verificado (fonte primária):** os 3 vídeos — duração, cortes, ritmo da fala, transcrição, quadros, loudness, voz.
- **Verificado (indireto):** datas de publicação pelos IDs; títulos e alguns números de curtidas via snippets de busca.
- **Não verificado:** visualizações por vídeo, seguidores atuais, retenção (o TikTok e os agregadores estavam bloqueados na rede da sessão). Ver `research/perfil_referencia.md` §1.
- **Estilo:** a v1 era low poly com personagens; em 14/12/2026 o usuário escolheu ficar perto do visual das referências (v2, macro clínico). O demo do anzol foi feito na v1: a estrutura do roteiro continua válida, o visual não.

## Dependências opcionais
`ffmpeg` (análise de vídeo) · `pip install faster-whisper` (transcrição) · conta ElevenLabs (narração) · Blender/Three.js ou gerador de vídeo por IA (animação).
