# Usar avatar no lugar da gravação

A tela dividida funciona igual com avatar (gêmeo digital): o vídeo do avatar entra no `td novo` como qualquer gravação.

- **Conta da própria pessoa.** Use o serviço de avatar que ela já assina (por exemplo HeyGen), com o login dela. Pelo Claude Code, o HeyGen tem um conector MCP remoto (login por OAuth): `claude mcp add --transport http heygen <endereço do MCP do HeyGen>` e o login numa sessão interativa (`/mcp`). O MCP gasta os créditos do plano dela; a API costuma ser cobrada à parte.
- **Antes de gerar, confirme com a pessoa** a duração e quantos créditos vai gastar. Nunca gere sem esse ok.
- Peça o avatar e a voz que ela já cadastrou e mande o roteiro exato (pontuação e números como devem ser falados).
- **Formato que funciona:** busto falando para a câmera, 1080p se o plano permitir (o enquadramento de baixo amplia), fundo de estúdio comum. Não precisa de fundo verde: no modo premium o recorte é pelo SAM.
- Avatar não precisa de corte (fala contínua): pule o `td cortar` e vá direto ao `td novo`.
- No modo premium, deixe espaço acima da cabeça no avatar (busto, não close): é o que permite a cabeça atravessar a emenda.
