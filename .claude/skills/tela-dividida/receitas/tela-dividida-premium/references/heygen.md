# Avatar pelo HeyGen

- Use o **MCP remoto do HeyGen** (login por OAuth com a conta da pessoa). Ele gasta os créditos do plano; a API do
  HeyGen cobra à parte, então não use a API.
- No Claude Code: `claude mcp add --transport http heygen <URL do MCP do HeyGen>` e faça o login numa sessão
  interativa. Se o MCP não estiver conectado, diga isso e peça à pessoa o vídeo do avatar.
- Peça o avatar e a voz já cadastrados (gêmeo digital). Mande o roteiro exato e espere o vídeo.
- Saída que funciona: 1280x720, 25 fps, enquadramento de busto com microfone. 1080p é melhor se o plano permitir: o
  enquadramento de baixo amplia ~1,7x.
- Fundo do avatar: estúdio azul e roxo funciona bem com os estilos escuros; não precisa de fundo verde (o recorte é
  pelo SAM).
- Confira a duração e os créditos antes de gerar e peça o ok da pessoa (gasto de crédito); vídeo diário consome o
  plano todo mês.
