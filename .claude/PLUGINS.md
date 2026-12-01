# Plugins e ferramentas externas

As skills deste repositório ficam em `.claude/skills/` e carregam sozinhas. Este arquivo cobre o que **não** é skill local: plugins do Claude Code e um CLI externo.

## Já configurado em `.claude/settings.json`

| Plugin | Origem | O que faz |
|---|---|---|
| `mattpocock-skills` | marketplace oficial `claude-plugins-official` | ~25 skills de engenharia: `/grill-me`, `/grill-with-docs`, `/tdd`, `/diagnosing-bugs`, `/to-spec`, `/to-tickets`, `/implement`, `/code-review`, `/retro`, `/handoff` |
| `claude-mem` | marketplace `thedotmack/claude-mem` (declarado no settings) | Memória persistente entre sessões: a segunda sessão num projeto já abre sabendo o que aconteceu na primeira |

### Para valer na sua máquina

1. Abra o repositório no Claude Code e **aceite o diálogo de confiança da pasta**. Sem isso, o Claude Code ignora `extraKnownMarketplaces` sem avisar.
2. Reinicie o Claude Code. Confira com `/plugin`.

Se preferir instalar na mão, dá no mesmo:

```bash
claude plugin install mattpocock-skills@claude-plugins-official

/plugin marketplace add thedotmack/claude-mem
/plugin install claude-mem
```

### Limites que valem saber

- **Sessão na nuvem não ganha os plugins.** Um marketplace declarado por repositório não é registrado em sessão de nuvem (claude.ai/code). Essa configuração vale para o Claude Code rodando na sua máquina.
- **Primeiro uso do mattpocock-skills:** rode `/setup-matt-pocock-skills` uma vez por repositório, antes das outras skills de engenharia dele.
- **claude-mem não é só plugin.** `npm install -g claude-mem` instala apenas a biblioteca e **não** registra os hooks. Use `/plugin install` (acima) ou `npx claude-mem install`. A memória fica em `~/.claude-mem`; sincronização com nuvem é opcional, e a telemetria anônima vem ligada (`npx claude-mem telemetry disable` desliga). O "observer" deles tem teste grátis que pede cartão — dá para pular passando `--provider` ou `CLAUDE_MEM_ONLINE_OPTIN=false`.

## Spec Kit — CLI, não plugin

`github/spec-kit` instala comandos no projeto a partir de um CLI próprio. Não cabe em `settings.json`.

```bash
uv tool install specify-cli
specify init meu-projeto --integration claude   # `specify init --help` lista as chaves de integração
cd meu-projeto
```

Fluxo de desenvolvimento orientado a especificação, rodado **no chat do agente**, um por vez, revisando cada resultado:

```text
/speckit-constitution   princípios de qualidade, teste e manutenibilidade
/speckit-specify        o que construir e por quê
/speckit-plan           stack e decisões técnicas
/speckit-tasks
/speckit-implement
/speckit-converge       repita implement + converge até dar "Converged"
```

Extensões opcionais, instaladas no terminal, dentro do projeto:

```bash
specify extension add bug      # /speckit-bug-assess, -bug-fix, -bug-test → relatórios em .specify/bugs/<slug>/
specify extension add assess   # /speckit-assess-intake … -decide     → artefatos em .specify/assessments/<slug>/
```

Em `bug`, só o veredito `verified` confirma correção. Em `assess`, a decisão sai como `go`, `needs-clarification` ou `kill`.

**Atenção:** Spec Kit e as skills do mattpocock resolvem o mesmo problema por caminhos opostos — o Spec Kit assume o processo inteiro; as do mattpocock são peças pequenas que você compõe. Adotar os dois ao mesmo tempo no mesmo projeto gera comandos concorrentes. Escolha um por projeto.

## Avaliados e não adotados

| Repositório | Motivo |
|---|---|
| `soumatheusgomes/vibe-coding-toolkit` | Documentação, prompts e templates para preparar máquina e projetos. Não é skill nem plugin: é um repositório que você clona e cujos prompts manda o agente ler. Útil ao iniciar projeto novo, não como dependência permanente deste repo. |
| `JiaFeiMiao-K-Cat/DiscImageStudio` | App de desktop em C# que grava imagem visível na superfície de DVD/CD. Não tem CLI nem API para um agente operar. |
