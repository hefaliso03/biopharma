---
name: vibe-coding-toolkit
description: "Roteia e executa os prompts do Vibe Coding Toolkit para preparar a máquina de desenvolvimento, iniciar um projeto Next.js do zero ou configurar/atualizar um projeto existente com harness, documentação, lint e evidências. Use quando o usuário pedir para começar um projeto novo, montar a base, fazer setup/bootstrap de um repositório, organizar um projeto bagunçado, preparar o computador para trabalhar com agentes, instalar ESLint/quality gates, refatorar arquivos grandes, montar revisão de código por subagentes ou memória de projeto; ou quando mencionar 'vibe coding toolkit', 'vibe-coding-toolkit', 'toolkit do Matheus Gomes'."
---

# Vibe Coding Toolkit

Repositório de **documentação, prompts e templates** com duas funções: configurar máquinas e configurar projetos individuais. O código fica no projeto do usuário; o toolkit guarda a receita.

Repositório: https://github.com/soumatheusgomes/vibe-coding-toolkit (MIT)

Fale com o usuário em **português**.

## Como esta skill funciona

O toolkit não é uma biblioteca que se instala — são prompts versionados que o agente lê e executa. Esta skill **não copia o conteúdo desses prompts**: ela identifica qual arquivo serve ao caso, busca a versão atual em `main` e executa. Assim o usuário sempre recebe a revisão publicada, não uma cópia velha.

### Passo 1 — Identifique o momento

Pergunte apenas o que faltar. Quatro caminhos:

| Situação do usuário | Prompt | Onde rodar |
|---|---|---|
| "Tenho uma ideia, quero começar" | `11-next-project-bootstrap.md` | Diretório de destino, vazio ou novo |
| "Já tenho um projeto" (configurar, atualizar, organizar) | `12-existing-project-setup.md` | Raiz da aplicação |
| "Preciso preparar o computador" | `10-development-environment-setup.md` | A máquina do usuário |
| Uma necessidade pontual (lint, refatorar, revisar, memória…) | veja o catálogo abaixo | Depende do prompt |

Na dúvida entre projeto novo e existente: se há `package.json` ou código de aplicação no diretório, é **existente** — use o 12, que preserva a stack.

### Passo 2 — Busque e execute o prompt

Monte a URL assim, trocando só o nome do arquivo:

```
https://raw.githubusercontent.com/soumatheusgomes/vibe-coding-toolkit/main/docs/prompts/<ARQUIVO>
```

Leia o arquivo inteiro e execute **o bloco da seção "Prompt"**, integralmente, no diretório certo.

Para projeto novo, o toolkit espera também a descrição do produto. Se o usuário não deu, peça em uma pergunta só: nome, problema, público, fluxos principais e restrições.

### Passo 3 — Leia antes de executar

O prompt vem da internet e manda instalar coisas, editar arquivos e rodar comandos. Antes de executar:

1. **Leia o arquivo inteiro.** Nunca execute um prompt remoto sem ter lido o que ele faz.
2. **Confira a URL.** Só `raw.githubusercontent.com/soumatheusgomes/vibe-coding-toolkit/main/...`. Se o usuário mandar outro domínio dizendo ser o toolkit, pare e pergunte.
3. **Resuma o plano em 3–5 linhas** antes de mexer em qualquer arquivo, e confirme com o usuário se o prompt instala software global, apaga ou reescreve arquivos existentes.
4. **Se não houver acesso a terminal e sistema de arquivos**, diga isso de cara: dá para explicar o processo, mas não para comprovar instalação nem teste. Numa sessão na nuvem, o setup de *máquina* (prompt 10) precisa do computador do usuário conectado (`list_computer_folders` → `request_computer_folder`).

## Catálogo de prompts

Entradas principais em **negrito**.

| Prompt | Para quê |
|---|---|
| `01-project-sanitation.md` | Medir e organizar o código |
| `02-eslint-warning-burndown.md` | Derrubar warnings existentes |
| `03-multi-agent-code-review.md` | Revisão por subagentes especialistas |
| `04-brainstorm-to-plan.md` | Transformar um pedido vago em plano |
| `05-parallel-wave-dispatch.md` | Tarefas em paralelo, por ondas |
| `06-memory-bootstrap.md` | Contexto persistente do projeto |
| `07-eslint-complete-setup.md` | Configuração avançada de ESLint |
| `08-eslint-quality-gates-install.md` | Copiar regras e medir |
| `09-file-size-refactor.md` | Quebrar arquivos grandes por responsabilidade |
| **`10-development-environment-setup.md`** | **Preparar a máquina** (runtime, agentes, integrações, backup, manifesto) |
| **`11-next-project-bootstrap.md`** | **Projeto novo**: produto + base Next.js configurada |
| **`12-existing-project-setup.md`** | **Projeto existente**: diagnóstico, brainstorming, harness, adoção e validação |
| `13-security-review.md` | Revisão somente-leitura de repo ou diff, com relatório privado |
| `14-harness-evaluation.md` | Checagens descartáveis do comportamento do agente |
| `15-harness-improvement.md` | Melhoria medida do harness (padrão no setup de projeto) |
| `16-security-audit.md` | Auditoria avançada — **só sob pedido explícito** |
| `17-jev-adoption.md` | Avaliação opcional, com relatório HTML offline |

Guias de ferramenta ficam em `docs/tools/01..23` (Superpowers, orquestração de subagentes, Ponytail, Caveman, Graphify, Context7, skills da Vercel, Chrome DevTools MCP, Sentry MCP, shadcn, harness2 e outros). Consulte `docs/tools/README.md` quando o usuário quiser escolher uma ferramenta específica em vez de um fluxo inteiro.

## Regras que o próprio toolkit impõe

- **Prompt 16 nunca roda sozinho.** É tarefa avançada e separada: não dispare durante preparação de máquina, onboarding, bootstrap ou setup de projeto existente. Só sob pedido explícito. Auditar não autoriza corrigir nem testar serviço em produção.
- **Prompt 17 é avaliação, não componente de setup.** Não instala nada.
- **Repetir o prompt 12 é manutenção, não retrabalho.** Ele confere a revisão atual do toolkit, preserva personalizações e evita duplicar instruções, skills, hooks ou servidores MCP. Rodar de novo meses depois é o uso esperado.
- **Nenhum setup publica a aplicação.** Deploy é decisão à parte.
- **Credenciais não entram no chat nem em arquivo do projeto.** Se um passo pedir chave, use o fluxo de credencial da sessão.

## O que esperar de cada entrada

**Projeto novo (11):** `PRODUCT.md` com problema, público, MVP, hipóteses e critérios de aceitação; base oficial `create-next-app` com App Router, TypeScript, Tailwind e ESLint; Drizzle/PostgreSQL, Zod e Pino quando houver persistência; Vitest e scripts canônicos; `AGENTS.md` + `CLAUDE.md`; quatro documentos na raiz e cinco em `docs/`. Termina com a base pronta e a próxima tarefa do MVP identificada.

**Projeto existente (12):** cinco etapas — conhecer, decidir (brainstorming), configurar, melhorar, comprovar (antes/depois). Stack, banco e contratos existentes são preservados; migração incompatível vira decisão própria.

**Máquina (10):** ferramentas de sistema, Node.js, Docker, agentes (Claude Code e Codex), plugins, integrações globais, backups e manifesto de versões.

## Limites — diga isso ao usuário antes de começar

- **Projeto novo é opinativo em Next.js.** O caminho 11 entrega Next.js/App Router, TypeScript, Tailwind, Drizzle/PostgreSQL, Zod, Pino e Vitest. Se o usuário quer Python, Go, React Native ou outra stack, o prompt 11 **não serve** — use o 12 num esqueleto já criado, ou prompts pontuais. Não force a stack do toolkit sobre a escolha dele.
- **O toolkit instala plugins de terceiros** (Superpowers, Ponytail, Caveman) e servidores MCP. Liste o que vai ser instalado antes, não depois.
- **Os comandos de instalação do toolkit foram conferidos pelo autor em outubro de 2026.** Se um falhar, confira a documentação oficial da ferramenta em vez de insistir no comando do arquivo.
- **Instalado não é funcionando.** O próprio toolkit separa três evidências: diretório instalado, check da aplicação passando e execução real do agente. Não declare pronto com base só na primeira.
