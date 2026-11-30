# Playbook de rejeição — da mensagem à correção

Processo: ler a mensagem no **Centro de Resolução / Play Console** → identificar a diretriz → corrigir a **causa raiz** no código ou no metadado → atualizar notas de revisão se necessário → reenviar. Responder ao revisor sem corrigir gera segunda rejeição e atrasa mais.

## Apple — causas mais frequentes

| Diretriz | Sintoma | Correção |
|---|---|---|
| 2.1 | "demo login failing" | Conta de teste nova, testada por você em produção, com status ativo no banco; credenciais atualizadas nas Notas; remover as antigas |
| 2.1 | revisor não consegue testar a compra | Segunda conta **sem** assinatura + instruções no bloco `DEMO ACCOUNTS` |
| 2.1 | "unable to review, incomplete" | Build enviado era antigo/parcial; recompilar o app completo |
| 3.1.1 / 3.1.2 | falta EULA, falta info de assinatura | Link do EULA padrão + privacidade na descrição; tela de assinatura com preço, duração, renovação e links |
| 3.1.2 | grupo de assinatura incompleto | Localização, países, preço e screenshot de revisão por assinatura; enviar app + grupo + assinaturas no MESMO envio |
| 4.2 | "minimum functionality" | Adicionar funcionalidade nativa real; wrapper de site não passa |
| 5.1.1(v) | falta exclusão de conta | Botão na tela de conta com confirmação + rota no backend deployada |
| 5.1.1 | pede dados demais / login desnecessário | Tornar login opcional para o que não precisa de conta |
| 5.1.2 | App Privacy divergente | Alinhar questionário, privacy manifest e código |
| 2.3.x | screenshots/descrição enganosos | Capturas reais do app atual |
| Guideline de performance | crash na revisão | Reproduzir no device/simulador do revisor (mesma versão de iOS), corrigir, novo build |

Armadilha recorrente: funcionalidade exigida (ex.: exclusão de conta) **desaparecer** após refatoração ou `git pull`. Depois de todo merge, rode `grep -rn "deleteAccount\|/account" src/` e confirme que a rota do backend está no ar.

## Google Play — causas mais frequentes

| Política | Sintoma | Correção |
|---|---|---|
| Data Safety | "declaração inconsistente" | Reescrever a declaração a partir do que o código realmente envia; checar SDKs de analytics/ads |
| Permissões | uso de permissão sensível não aprovado | Remover a permissão ou preencher a declaração de uso + vídeo demonstrativo |
| Exclusão de dados | falta link web | Criar página pública de solicitação e informar no Console |
| Target API | upload bloqueado | Subir `targetSdk` e tratar as mudanças de comportamento |
| Device & Network Abuse / Spam | metadados repetitivos, keyword stuffing | Reescrever título e descrição |
| Subscriptions | preço/renovação não claros | Ajustar a tela de compra |
| Families | SDK não aprovado para público infantil | Trocar SDK / ajustar público-alvo |
| Conta | acesso à produção negado | Completar os 12 testadores por 14 dias e reenviar o pedido |

## Microsoft Store

Falha de WACK, capacidade restrita sem justificativa, identidade do pacote diferente da reservada, versão com 4º campo ≠ 0, política de privacidade ausente.

## Como reenviar

1. Corrigir a causa. 2. Rodar o pré-voo de novo (`preflight.py`). 3. Novo build com número maior (mudança só de backend não precisa de novo build). 4. Atualizar notas de revisão. 5. Pedir "sim" ao usuário e reenviar. 6. Confirmar o status na tela.

Registre cada rejeição e correção num histórico no repositório (`docs/store-rejections.md`) — é o que evita repetir o mesmo erro.
