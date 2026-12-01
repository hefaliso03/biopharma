---
name: worktrees-paralelos
description: "Gerencia git worktrees com Worktrunk (wt) para rodar vários agentes de IA em paralelo no mesmo repositório sem conflito. Use quando o usuário quiser trabalhar em mais de uma branch/feature ao mesmo tempo, rodar vários Claude Code/Codex simultâneos, isolar uma experiência sem sujar a branch atual, revisar um PR sem perder o trabalho em andamento, ou falar em 'worktree', 'worktrunk', 'wt', 'branches paralelas', 'vários agentes ao mesmo tempo'."
---

# Worktrees paralelos com Worktrunk

`wt` é um CLI que torna git worktrees tão simples quanto branches. Feito para rodar 5–10 agentes de IA em paralelo, cada um no seu diretório.

Repositório: https://github.com/max-sixty/worktrunk · Docs: https://worktrunk.dev

Fale com o usuário em **português**.

## Por que isso existe

Dois agentes na mesma pasta se atropelam: um faz checkout, o outro perde o contexto. Worktree do git resolve dando um diretório por branch — mas o comando nativo é verboso (`git worktree add -b feat ../repo.feat && cd ../repo.feat`, o nome da branch digitado três vezes). `wt` reduz isso a um comando e trata worktree pelo nome da branch.

## Instalação

```bash
brew install worktrunk && wt config shell install        # macOS e Linux
cargo install worktrunk && wt config shell install       # via Rust
sudo pacman -S worktrunk && wt config shell install      # Arch
uv tool install worktrunk@latest && wt config shell install   # PyPI (experimental)
```

`wt config shell install` é **obrigatório** — sem ele os comandos não conseguem trocar o diretório do seu shell.

**Windows:** `wt` colide com o Windows Terminal. O Winget instala também como `git-wt`:

```bash
winget install max-sixty.worktrunk
git-wt config shell install
```

Alternativa: desligar o alias em Configurações → Aplicativos → Aliases de execução → "Terminal".

## Os três comandos que resolvem 90%

```bash
wt switch --create feature-auth   # cria branch + worktree e entra nele
wt list                           # mostra todos os worktrees e o estado de cada um
wt remove                         # remove o worktree e a branch atual
```

Leitura do `wt list`: `@` = worktree atual, `^` = branch padrão, `+` = arquivos em stage, `↑1` = 1 commit à frente da main, `⇡` = commits não enviados.

## Fluxo com vários agentes

```bash
wt switch --create login-fix      # terminal 1 → claude
wt switch --create api-cache      # terminal 2 → claude
wt switch --create docs-update    # terminal 3 → claude
wt list                           # painel do que cada um já fez
```

Cada agente tem o próprio diretório e a própria branch. Nenhum vê as alterações não commitadas do outro — que é exatamente o ponto.

## Fechando o trabalho

**Com PR:**
```bash
wt step commit        # commita o que está em stage (gera a mensagem a partir do diff)
gh pr create
wt remove             # depois que o PR entrar
```

**Merge local** — faz squash, rebase na main, fast-forward e limpeza num comando só:
```bash
wt merge main
```

## Recursos que valem conhecer

| Recurso | Para quê |
|---|---|
| `wt list --full` | Status de CI e resumo gerado por IA de cada branch |
| `wt switch pr:123` | Pular direto para a branch de um PR |
| `wt switch` sem argumento | Seletor interativo com diff, log, CI e comentários |
| Hooks | Rodar comandos ao criar worktree, antes/depois do merge |
| `wt step copy-ignored` | 10 worktrees compartilham `node_modules/`, `target/` sem copiar (APFS, btrfs, XFS) |
| Filtro `hash_port` | Porta única por worktree, para subir dev server em todos |

## Cuidados

- **Não use no lugar de branch comum.** Uma tarefa de cada vez não precisa de worktree; o custo é diretório duplicado em disco.
- **`.env` e arquivos ignorados não vão junto.** Cada worktree novo começa sem eles. Configure um hook de criação para copiar, ou use `wt step copy-ignored`.
- **`wt remove` apaga a branch.** Confirme que o trabalho foi commitado e enviado antes de rodar.
