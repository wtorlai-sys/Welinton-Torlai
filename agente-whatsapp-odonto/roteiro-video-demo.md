# Roteiro do vídeo-demo (60 s, vertical 9:16)

**Uso:** é a "Mensagem 2" da prospecção (ver `pesquisa/destrinchando-top5.md`, seção 1.7).
Grave uma versão-base e personalize o nome da clínica e os procedimentos para cada prospect.
**Sem rosto, sem voz sua:** narração com IA, tela do WhatsApp + animação.

**Como gravar a parte do WhatsApp:** só depois que os cenários 2, 6 e 15 de
`cenarios-de-teste.md` passarem. Use uma conversa real do simulador (ou do número de teste da
Meta) e reproduza as mensagens na tela. Nunca mostre uma conversa que o agente não teve de verdade.

| Tempo | Tela | Narração (voz IA, tom calmo) | Texto na tela |
|---|---|---|---|
| 0–4 s | Celular às **21:10**, notificação: "Oi, quanto custa clareamento?" | "Terça, nove e dez da noite. Uma paciente quer clareamento." | **21:10** |
| 4–10 s | Mesma conversa numa clínica comum: mensagem sem resposta, relógio acelerando até 10:00 do dia seguinte | "Na maioria das clínicas, ela espera até amanhã. E marca em outro lugar." | "Resposta: 13 horas depois" |
| 10–25 s | Conversa com o atendente: responde na hora, preço "a partir de", oferece avaliação gratuita, 3 horários | "Com o atendente da [Clínica], ela recebe resposta em segundos, com preço e horários de verdade." | "Resposta: 8 segundos" (use o tempo medido) |
| 25–33 s | Paciente escolhe horário e manda nome; aparece a confirmação com *data e hora* em negrito | "Ela escolhe, e a consulta já entra na agenda da clínica." | "Marcado direto na agenda" |
| 33–42 s | Paciente manda um **áudio**; atendente responde certo | "Ela pode mandar áudio. Ele entende." | "Entende áudio" |
| 42–50 s | Dia anterior à consulta: lembrete → paciente responde "SIM" → status "confirmada" | "Na véspera, ele confirma a consulta. Quem não pode, remarca ali mesmo." | "Menos faltas" |
| 50–56 s | Conversa de urgência ("caí e o dente saiu") → aviso "🚨 URGENTE" chegando no celular da recepção | "E quando é sério, passa na hora para a sua equipe." | "Urgência vai para humano" |
| 56–60 s | Cartão final | "Quer ver funcionando com os dados da sua clínica?" | **Teste grátis por 14 dias** |

**Produção no seu pipeline:** dá para montar no Remotion como cena 2D (celular + balões),
reaproveitando o kit de legendas do projeto. Ao criar a cena, siga o `STYLE_GUIDE.md` do repositório.

**Números da tela:** use só o que foi medido no piloto ou no simulador (tempo de resposta real).
Nada de "reduz faltas em 50%" sem dado da própria clínica.
