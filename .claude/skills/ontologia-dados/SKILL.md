---
name: ontologia-dados
description: "Monta uma ontologia dos dados da empresa com NVIDIA Auto Ontology para que o agente acerte os números em perguntas de negócio (text-to-SQL confiável). Use quando o usuário reclamar que a IA erra métricas ou inventa números do banco; quiser perguntar em linguagem natural sobre o banco e receber SQL verificável; precisar padronizar o significado de 'receita', 'cliente ativo', 'margem' entre sistemas; ou falar em 'ontologia', 'camada semântica', 'text-to-SQL', 'auto-ontology', 'catálogo de dados'."
---

# Ontologia de dados com NVIDIA Auto Ontology

Biblioteca open source (Apache-2.0) que rascunha uma ontologia a partir de schemas, metadados e histórico de consultas, reconcilia definições entre sistemas e serve isso a qualquer agente via MCP, CLI e API. Lidera os benchmarks BIRD-Interact e BEAVER de text-to-SQL.

Repositório: https://github.com/NVIDIA/auto-ontology

Fale com o usuário em **português**.

## O problema que isso resolve

Um agente consegue consultar o banco, mas "receita" pode estar em três tabelas com três regras diferentes. Resposta rápida com número errado não vale nada. A ontologia é o mapa governado entre o conceito que as pessoas perguntam e o dado que responde.

A ontologia responde seis perguntas:

| Pergunta | Elemento |
|---|---|
| O que significa? | **Conceito** — termo com descrição e sinônimos |
| Onde está? | **Mapeamento** — tabelas e colunas que guardam o termo |
| O que se conecta? | **Relacionamento** — joins, inclusive por tabela-ponte |
| Como se calcula? | **Métrica** — SQL revisado sob o termo |
| De onde vem? | **Linhagem** — tabelas e colunas de origem; toda resposta devolve o SQL |
| Posso confiar? | **Certificação** — especialista revisa e marca como certificado |

## O "Auto" cobre só o rascunho

Diga isso ao usuário logo no início, para alinhar expectativa: a ferramenta gera a primeira versão. **Edição e certificação por quem conhece o negócio continuam essenciais** — justamente a lógica que schema nenhum captura (como o financeiro reconhece receita, quem conta como cliente ativo). O ganho é o especialista gastar tempo só no julgamento.

## Subir (Docker Compose)

Requisitos: Docker com Compose v2, [uv](https://docs.astral.sh/uv/) e uma chave da NVIDIA (`nvapi-...`) de https://build.nvidia.com

```bash
git clone https://github.com/NVIDIA/auto-ontology.git && cd auto-ontology
cp .env.example .env
```

No `.env`:

```dotenv
DEFAULT_MODELS_API_KEY=nvapi-...
AUTH_SECRET=<string longa aleatória: openssl rand -base64 32>
APP_URL=http://localhost:3000
POSTGRES_PASSWORD=<senha nova>
CONNECTION_STRINGS=postgresql://postgres:<a mesma senha>@postgres:5432/<seu_banco>
AUTO_ONTOLOGY_ADMIN_PASSWORD=<senha nova>
PGADMIN_PASSWORD=<senha nova>
```

```bash
docker compose up -d --build
```

Abra `http://localhost:3000`, entre com `AUTO_ONTOLOGY_ADMIN_EMAIL` / `AUTO_ONTOLOGY_ADMIN_PASSWORD`, vá em **Settings → Semantic Compilation** e ligue. A ingestão roda no boot; a compilação começa na hora e avisa **Semantic compilation is ready**.

> **Segurança:** o Compose publica web (3000), backend (3001), ingestão (3002), pgAdmin (5050) e Postgres no host. Rode só em máquina confiável e troque toda senha padrão antes de subir. Se as credenciais não couberem em arquivo, use o fluxo de credencial da sessão em vez de pedir para colar chave no chat.

Para testar sem banco próprio, o repositório `NVIDIA/auto-ontology-eval` traz o seed do Wide World Importers (`scripts/seed/seed_wwi.py`).

Se a interface abrir sem o menu lateral depois de reiniciar, é cookie de sessão velho: limpe os dados do site `localhost:3000` e entre de novo.

## Perguntar

Pelo chat da aplicação, ou pela API REST (gere o token no menu do usuário → **API Tokens**):

```bash
curl -N http://localhost:3000/api/chat/completions \
  -H "x-api-key: $AUTO_ONTOLOGY_API_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"question": "Quantos pedidos foram enviados na semana passada?"}'
```

A resposta é um stream SSE: o evento `result` carrega a resposta e `data: [DONE]` encerra. Cada `result` traz `answer.response` e `answer.sql_code` — **sempre mostre o SQL ao usuário**; é ele que torna o número auditável.

## Conectar como MCP

```json
{ "mcpServers": { "auto-ontology": { "command": "npx", "args": ["mcp-remote", "http://localhost:3003/mcp"] } } }
```

Reinicie o cliente e faça login quando pedir.

Pelo MCP o agente ganha `check_answerable`: antes de responder, ele verifica se os dados cobrem a pergunta. Sem cobertura, ele diz que não sabe em vez de inventar — esse é o ponto principal da ferramenta.

## Skills oficiais do projeto

O repositório traz três skills próprias, mais profundas que esta. Comece pelo `AGENTS.md` dele.

| Skill | Cobre |
|---|---|
| `nvidia-ontology-setup` | Instalar, conectar fontes, compilar, provar que está pronto |
| `nvidia-ontology-management` | Inspecionar, modelar, certificar, importar/exportar, publicar |
| `nvidia-ontology-query` | Perguntar e validar SQL, linhas e resposta |

## Como medir se valeu

Compare o mesmo agente com e sem a ontologia: acurácia maior, com menos chamadas de ferramenta e menos tokens. Isso exige avaliação com perguntas reais dos usuários e respostas conferidas por quem conhece o negócio. Sem esse conjunto, não há como afirmar que melhorou — diga isso ao usuário antes de ele investir no projeto.
