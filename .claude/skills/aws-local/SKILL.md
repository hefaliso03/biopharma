---
name: aws-local
description: "Sobe uma AWS local com Floci (emulador open source, substituto do LocalStack) para desenvolver e testar sem conta na AWS e sem gastar. Use quando o usuário quiser testar S3, SQS, SNS, DynamoDB, Lambda, Step Functions, API Gateway, Cognito, RDS ou qualquer serviço AWS localmente; rodar testes de integração/CI sem credenciais reais; migrar do LocalStack; ou falar em 'AWS local', 'emulador AWS', 'localstack', 'floci', 'testar lambda offline'."
---

# AWS local com Floci

Floci é um emulador de AWS open source (MIT), sem conta, sem token e sem recurso pago bloqueado. Expõe tudo em `http://localhost:4566` — os mesmos SDK, CLI, Terraform, CDK e OpenTofu que você já usa.

Repositório: https://github.com/floci-io/floci · Docs: https://floci.io/floci/

Fale com o usuário em **português**.

## Subir

**Com o CLI oficial** (caminho mais curto):

```bash
floci start
eval $(floci env)      # exporta AWS_ENDPOINT_URL, região e credenciais falsas
```

**Com Docker Compose**, crie `compose.yaml`:

```yaml
services:
  floci:
    image: floci/floci:latest
    ports:
      - "4566:4566"
```

```bash
docker compose up -d

export AWS_ENDPOINT_URL=http://localhost:4566
export AWS_DEFAULT_REGION=us-east-1
export AWS_ACCESS_KEY_ID=test
export AWS_SECRET_ACCESS_KEY=test
```

Sem Docker: cada release traz um binário `floci-aws` para Linux, macOS e Windows.

Qualquer região publicada funciona, em qualquer partição. As credenciais podem ser qualquer valor não vazio, a menos que você ligue verificação estrita por serviço.

## Usar

Depois do `export`, é AWS normal:

```bash
aws s3 mb s3://meu-bucket
aws dynamodb create-table --table-name demo \
  --attribute-definitions AttributeName=pk,AttributeType=S \
  --key-schema AttributeName=pk,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST
aws dynamodb list-tables
```

Nos SDKs, aponte o endpoint para `http://localhost:4566`. O resto do código fica igual.

## Console web

`http://localhost:4566/_floci/ui`

Não sobe junto com o Floci: na primeira requisição ele baixa a imagem do console e a inicia como sidecar. Precisa do socket do Docker montado.

## O que dá para emular

Cobertura ampla. Os mais usados:

- **Núcleo:** S3, SQS, SNS, DynamoDB (com GSI, LSI, TTL, transações, Streams), Lambda, IAM, STS, KMS, Secrets Manager, SSM
- **Eventos:** EventBridge (+ Pipes e Scheduler), Step Functions, CloudWatch Logs e Metrics, X-Ray
- **API e identidade:** API Gateway REST e v2, AppSync, Cognito, Route53, ACM
- **Bancos:** RDS (Postgres/MySQL/MariaDB em container real), Aurora DSQL, DocumentDB, Neptune, ElastiCache, MemoryDB
- **Dados e IA:** Athena, Glue, Redshift, Firehose, OpenSearch, Bedrock, SageMaker, Textract, Transcribe
- **Infra:** CloudFormation, ECS, EC2, EKS, ECR, CodeBuild/Deploy/Pipeline

Compatibilidade por operação: https://floci.io/floci/services/

## Como cada serviço roda (importa para o teste)

- **In-process** (S3, SQS, DynamoDB, IAM…): rápido, sem container extra.
- **Docker real** (Lambda, RDS, ElastiCache, MSK, Neptune…): precisa de Docker disponível e demora mais no primeiro uso.

Se um teste de Lambda ou RDS está lento ou falhando, é quase sempre o Docker — confira antes de culpar o Floci.

## Vindo do LocalStack

Troca direta: mude a imagem e mantenha o resto.

```yaml
# antes
image: hectorvent/floci:latest
# depois
image: floci/floci:latest
```

`hectorvent/floci` não recebe mais atualizações.

## Cuidados

- **Emulador não é AWS.** Comportamento de IAM, limites de serviço e consistência eventual diferem. Antes de ir para produção, valide o caminho crítico contra a AWS de verdade.
- **O estado é efêmero** se você não configurar persistência: `docker compose down` apaga buckets e tabelas.
- **Nunca aponte credenciais reais para o `localhost:4566`**, e nunca exponha a porta 4566 fora da máquina.
