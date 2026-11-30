---
name: store-release
description: "Publica qualquer app em TODAS as lojas (Google Play, Apple App Store, Microsoft Store, Mac App Store, Flathub, Snap Store) com auditoria de conformidade, build, testes e envio automatizados. Use SEMPRE que o usuário falar em publicar, lançar, subir, enviar, submeter ou atualizar um app/aplicativo em loja; preparar release, APK/AAB/IPA/MSIX/DMG, TestFlight, closed testing, metadados de loja, Data Safety, App Privacy, screenshots de loja, assinatura de código, notarização; ou quando ele pedir para corrigir/responder uma REJEIÇÃO da Apple ou do Google, mesmo sem citar 'loja'. Serve para mobile (iOS/Android) e desktop (Windows/macOS/Linux)."
---

# Store Release — publicar em qualquer loja sem rejeição

Objetivo: sair de um repositório de app para **build assinado + testado + enviado**, com todas as exigências das lojas atendidas ANTES do envio, para que a revisão passe na primeira tentativa.

Fale com o usuário em **português**. Use termos simples e explique jargão quando necessário.

## Princípio central: nenhum envio sem gate verde

Rejeição custa de 1 a 7 dias. Auditar custa minutos. Portanto: **nunca envie para revisão enquanto o relatório de pré-voo tiver item BLOQUEIO.** Diga ao usuário o que falta e corrija antes.

## Fluxo em 7 fases

Rode as fases em ordem. Não pule a 1 nem a 2, mesmo que o usuário peça "só sobe aí".

### Fase 0 — Descobrir o projeto

```bash
python3 .claude/skills/store-release/scripts/preflight.py --detect
```

O script identifica o stack (Android nativo, Capacitor, Expo/React Native, Flutter, Electron, Tauri, .NET/MAUI, PWA) e quais lojas são alcançáveis. Confirme com o usuário as lojas-alvo antes de seguir. Padrão quando ele diz "todas": Play + App Store no mobile; Microsoft Store + Mac App Store + Flathub no desktop.

### Fase 1 — Pré-voo de conformidade (obrigatório)

```bash
python3 .claude/skills/store-release/scripts/preflight.py --target play,appstore,msstore,macappstore,flathub --report
```

Saída: tabela com `OK` / `AVISO` / `BLOQUEIO` por item, mais o caminho do arquivo a corrigir. Trate **todo BLOQUEIO como impeditivo**.

O script cobre o que é verificável por arquivo. O que ele não consegue ver (conteúdo de console, contas de teste, screenshots reais) está nas checklists por loja — leia a referência da loja-alvo:

| Loja | Referência |
|---|---|
| Google Play | `references/google-play.md` |
| Apple App Store (iOS/iPadOS) | `references/apple-app-store.md` |
| Microsoft Store (Windows) | `references/microsoft-store.md` |
| Mac App Store + notarização | `references/mac-app-store.md` |
| Flathub / Snap Store (Linux) | `references/linux-stores.md` |

### Fase 2 — Credenciais e permissões

Leia `references/credentials.md`. Regras invioláveis:

- **Claude nunca digita nem lê segredos.** Chave `.p8` da Apple, JSON de service account do Google, client secret do Entra, senha de keystore: o usuário cola/configura. Claude confere apenas identificadores públicos (Key ID, Issuer ID, bundle ID, applicationId, Product IDs, seller ID).
- Criação de conta de desenvolvedor, 2FA e a primeira geração de chaves de API **exigem o usuário**. Não há automação possível: diga isso de forma direta em vez de tentar contornar.
- Antes de qualquer envio, verifique que as variáveis/secrets existem no ambiente de CI **e já foram deployadas** (no Railway/Vercel/GitHub, variável nova fica pendente até o deploy).

### Fase 3 — Testes antes do build

Rode, na ordem, o que o projeto tiver:

1. Tipos e lint: `tsc --noEmit`, `npm run lint`, `flutter analyze`, `./gradlew lint`, `dotnet build -warnaserror`.
2. Testes unitários do projeto.
3. Testes de UI/E2E no fluxo crítico de loja: cadastro → login → tela paga → compra → **excluir conta**. Se o projeto não tiver E2E, use Playwright (já instalado neste ambiente) na build web/PWA, ou peça ao usuário rodar no simulador.
4. Checagem de permissões: para cada permissão declarada no manifesto/Info.plist, deve existir uso real no código e justificativa no texto da loja. Permissão declarada e não usada é causa clássica de rejeição nas duas lojas.

Relate falhas com a saída real. Nunca desative, pule ou marque como `skip` um teste para "ficar verde".

### Fase 4 — Build assinado

Use a receita da loja (referências acima). Regras comuns:

- Número de build/versionCode **estritamente crescente** a cada upload. Confirme que um `git stash`/`pull` não reverteu o número.
- Build do app **completo**, não de uma branch antiga: confira o commit que está sendo empacotado.
- Guarde os artefatos e seus hashes no relatório de release.

### Fase 5 — Metadados, declarações e screenshots

Gere os textos e respostas a partir dos modelos em `assets/metadata/`:

- `listing.md` — título, subtítulo, descrição curta/longa, palavras-chave (com link do EULA quando houver assinatura).
- `review-notes.md` — notas para o revisor, em inglês, com o bloco `DEMO ACCOUNTS`.
- `data-safety.md` — respostas do Data Safety (Play) e do App Privacy (Apple), que **precisam bater entre si e com o código**. Derive a resposta de quais SDKs e endpoints o app realmente usa, não do que soa melhor.
- `screenshots.md` — tamanhos obrigatórios por loja e como gerar (script de captura com Playwright ou simulador).

Nunca invente respostas de privacidade ou classificação etária: pergunte ao usuário quando o código não responder.

### Fase 6 — Envio

Prefira API oficial a navegador. Escolha a ferramenta conforme `references/mcp-and-tooling.md`.

**Confirmação explícita obrigatória** antes de: enviar para revisão, publicar em produção, promover faixa (track), commitar submissão. Envio é ação externa e difícil de reverter — peça "sim" no chat, por loja, descrevendo o que será enviado (versão, build, faixa, países).

Depois de enviar, **confirme o status na fonte** (`Aguardando revisão`, `In Review`, `In certification`, `Pending`) antes de dizer ao usuário que está feito.

### Fase 7 — Pós-envio e rejeição

Monitore. Se houver rejeição, use `references/rejection-playbook.md`: mapeie a diretriz citada → causa raiz → correção no código/metadado → reenvio. Corrija a causa; não apenas responda ao revisor.

## Prazos duros já vigentes (confirmados nas fontes oficiais, 2026-11)

| Loja | Exigência |
|---|---|
| Google Play | Desde **31/08/2026**: apps novos e atualizações precisam de `targetSdk` ≥ **36** (Android 16). Wear OS/Automotive ≥ 35; Android TV/XR ≥ 34. Extensão possível até 01/11/2026 via formulário no Play Console. |
| Apple | Desde **28/04/2026**: build com **Xcode 26+** e SDK da geração 26 (iOS 26 etc.). Desde **09/09/2026**: alvo mínimo iOS 13. |
| Apple | Desde **01/05/2024**: privacy manifest com motivos aprovados para *required reason APIs*, incluindo SDKs de terceiros. |
| Apple | UE: **trader status** verificado é obrigatório; sem ele o app é removido da App Store da UE e atualizações não podem ser enviadas. |
| Apple | Desde **31/01/2026**: responder às novas perguntas de classificação etária em App Store Connect, senão o envio trava. |
| Apple | macOS: nenhum arquivo pode ter o atributo estendido `com.apple.quarantine`. Notarização só por `notarytool` (`altool` não é aceito). |
| Google Play | Conta pessoal criada depois de 13/11/2023: antes do acesso à produção, teste fechado com **≥ 12 testadores por 14 dias contínuos** (teste interno não conta). |

Confirme na página oficial ao usar: as datas mudam. Links em cada referência.

## Regras de conduta nesta skill

- Responda em português; notas de revisão e metadados para as lojas, em inglês (ou o idioma da listagem).
- Um gate vermelho nunca é "contornado" com texto bonito na listagem. Se o app não cumpre a regra, a correção é no app.
- Commit/push e deploy só com autorização explícita do usuário, um por um, quando o repositório faz deploy automático.
- Ao terminar, entregue um relatório de release: o que foi enviado, para onde, com qual build, o que ficou pendente e por quê.
