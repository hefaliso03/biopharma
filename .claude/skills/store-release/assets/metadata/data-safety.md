# Data Safety (Play) + App Privacy (Apple) — como responder

As três coisas precisam bater: **código ↔ privacy manifest ↔ questionário**. Divergência é rejeição e, reincidindo no Play, suspensão da conta.

## Como derivar a resposta (não adivinhe)

1. Liste os SDKs de terceiros: `package.json`, `Podfile.lock`, `build.gradle`, `pubspec.lock`.
2. Para cada um, veja o que ele coleta por padrão (analytics, crash, ads, atribuição coletam identificadores).
3. Liste os endpoints próprios e que campos o app envia (buscar `fetch(`, `axios`, `supabase.from`).
4. Mapeie cada item para a categoria do formulário.
5. Para a Apple, declare em `PrivacyInfo.xcprivacy` os tipos coletados, se são vinculados ao usuário, se são usados para rastreamento, e os motivos das *required reason APIs*.

## Tabela de trabalho

| Dado | Coletado? | Enviado? | Vinculado ao usuário | Usado para rastreio | Finalidade | Quem coleta | Obrigatório? |
|---|---|---|---|---|---|---|---|
| E-mail | | | | | login | próprio backend | sim |
| Nome | | | | | perfil | | |
| ID de dispositivo / IDFA | | | | | | SDK | |
| Localização aproximada | | | | | | | |
| Dados de uso / eventos | | | | | analytics | | |
| Logs de crash | | | | | diagnóstico | | |
| Dados de saúde / financeiros | | | | | | | |
| Dados de pagamento | | | | | | loja (não você) | |

## Perguntas que o Play exige junto

- [ ] Dados trafegam criptografados (HTTPS/TLS)? — se não, corrija antes de responder.
- [ ] Usuário pode **solicitar a exclusão** dos dados? Como? (precisa de caminho no app **e** URL web)
- [ ] Coleta é obrigatória ou opcional para usar o app?
- [ ] Há compartilhamento com terceiros? Quais e para quê?
- [ ] Existe política de retenção/exclusão?

## Armadilhas

- SDK de ads/atribuição coleta ID de publicidade mesmo sem você chamar nada → precisa declarar e, no Android, a permissão `AD_ID`.
- Crash reporting conta como "Diagnóstico".
- "Não coletamos nada" com Firebase Analytics ativo = declaração falsa.
- Apple ATT: se há rastreamento entre apps, precisa do prompt `NSUserTrackingUsageDescription` e da declaração correspondente.
