---
name: desktop-automation
description: "Controla aplicativos de desktop (macOS, Windows, Linux) pela árvore de acessibilidade com agent-desktop, sem depender de screenshot nem de clique por coordenada. Use quando o usuário pedir para automatizar um app instalado — Finder, Explorer, Slack, Excel, Photoshop, um ERP ou sistema legado sem API —, preencher formulário de desktop, extrair dados de uma janela, ou falar em 'computer use', 'automatizar programa', 'robô de desktop', 'RPA', 'agent-desktop'."
---

# Automação de desktop com agent-desktop

CLI da Vercel Labs que lê a árvore de acessibilidade do sistema operacional e devolve JSON, com um `ref` para cada elemento acionável. O agente clica ou digita num `ref`, lê a tela de novo e confirma. Sem modelo de visão, sem pixel matching.

Repositório: https://github.com/vercel-labs/agent-desktop · Docs: https://agent-browser.dev/desktop/

Fale com o usuário em **português**.

## Antes de começar — privacidade

Snapshot, área de transferência, screenshot e saída de comando **contêm o conteúdo real da tela do usuário**: e-mails, senhas em campos visíveis, dados de clientes. Nunca cole esse conteúdo em log público, issue, PR ou serviço externo. Mostre ao usuário só o que ele precisa ver.

## Instalação

```bash
npm install -g agent-desktop          # ou brew install agent-desktop (macOS/Linux)
agent-desktop status                  # plataforma, permissões, superfícies suportadas
agent-desktop permissions --guide     # macOS: guia a concessão de Acessibilidade
```

No macOS **não pule a permissão de Acessibilidade** — sem ela todo comando falha.

## Carregue os guias oficiais antes do primeiro uso

O binário carrega guias que batem com a própria versão. Rode uma vez por sessão, antes de automatizar qualquer coisa:

```bash
agent-desktop skills get desktop      # o loop, refs, verificação e regras de retry
agent-desktop skills get platform     # o que muda no SO em que você está
```

Siga o que eles disserem — eles são a fonte atualizada; esta skill é o mapa.

## O loop

Sempre três passos. Nunca pule o terceiro.

```bash
agent-desktop snapshot --app Finder -i      # 1. observar (elementos interativos, cada um com ref)
agent-desktop click @s8f3k2p9:e8            # 2. agir num ref daquele snapshot
agent-desktop snapshot --app Finder -i      # 3. observar de novo e confirmar
```

Cada comando imprime um envelope JSON com `ok`, `command` e `data`.

## Regras que evitam a maioria dos erros

- **`ref` pertence ao snapshot que o gerou.** `@e8` sozinho é rejeitado com `INVALID_ARGS`. Use sempre a forma completa `@<snapshot_id>:<elemento>`.
- **Mudou a tela → `STALE_REF` ou `AMBIGUOUS_TARGET`.** Tire um snapshot novo e use os refs dele. Não tente adivinhar.
- **Várias janelas → `AMBIGUOUS_TARGET`.** O erro traz os ids candidatos em `error.details`; passe `--window-id`.
- **App denso (Slack, Excel):** mapeie primeiro com `snapshot --skeleton --app Slack -i --compact`, depois entre numa região com `snapshot --root @s8f3k2p9:e3 -i --compact`. Snapshot inteiro de app grande estoura o contexto.
- **Headless por padrão.** As ações usam a API de acessibilidade sem mover o ponteiro nem roubar o foco. `--headed` libera input físico — use só quando o app exigir.
- **Texto sensível via `--stdin`.** `type`, `set-value` e `clipboard-set` aceitam entrada por pipe, mantendo o texto fora dos argumentos do processo (que aparecem em `ps`). Rode passos com segredo como comandos separados.
- **PowerShell:** sempre entre aspas no ref (`'@s8f3k2p9:e8'`) — `@token` é o operador de splatting.
- **Retry só quando `error.disposition.retry` for `safe`.** Repetir cegamente uma ação já aplicada duplica o efeito.

## Comandos por grupo

| Grupo | Comandos |
|---|---|
| Observar | `snapshot`, `find`, `get`, `is`, `screenshot`, `list-surfaces` |
| Agir num ref | `click`, `double-click`, `right-click`, `type`, `set-value`, `clear`, `focus`, `select`, `toggle`, `check`, `expand`, `scroll`, `scroll-to` |
| Teclado e mouse | `press`, `hover`, `drag`, `mouse-move`, `mouse-click`, `mouse-wheel` |
| Apps e janelas | `launch`, `close-app`, `list-apps`, `list-windows`, `focus-window`, `resize-window`, `minimize`, `maximize` |
| Notificações | `list-notifications`, `dismiss-notification`, `notification-action` |
| Área de transferência | `clipboard-get`, `clipboard-set`, `clipboard-clear` |
| Sessões | `session`, `trace`, `wait`, `cursor-overlay` |

`agent-desktop <comando> --help` lista as flags de um comando.

## Como MCP

Serve todos os comandos como ferramentas MCP via stdio (`desktop_snapshot`, `desktop_click`, …):

```json
{ "mcpServers": { "agent-desktop": { "command": "agent-desktop", "args": ["mcp"] } } }
```

## Limite importante

Isso roda na **máquina do usuário**, não num container na nuvem. Numa sessão remota, peça primeiro a conexão com o computador dele (`list_computer_folders` → `request_computer_folder`); sem isso não há desktop para controlar.
