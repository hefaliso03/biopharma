# Ferramentas de automação — o que usar em 2026

Ordem de preferência: **API oficial > CLI oficial > fastlane > MCP server comunitário > navegador**. Navegador é último recurso, para telas que não têm API (algumas declarações do Partner Center, trader status, formulários de extensão).

## Por loja

| Loja | API oficial | CLI / ferramenta |
|---|---|---|
| Google Play | Android Publisher v3 + Play Developer Reporting | `fastlane supply`, `eas submit -p android` |
| App Store | App Store Connect API (chave `.p8`) | `xcrun altool`/`notarytool`, `fastlane pilot`/`deliver`, `eas submit -p ios` |
| Microsoft Store | Store submission API (Partner Center) | `msstore` CLI, action `microsoft/store-submission` |
| Mac App Store | App Store Connect API | `xcodebuild` + `altool`; fora da loja: `notarytool` + `stapler` |
| Flathub | — (PR no `flathub/flathub`) | `flatpak-builder`, `appstreamcli validate` |
| Snap Store | Store API | `snapcraft upload --release` |

## Quando usar cada uma

- **fastlane** continua a opção mais agnóstica de stack (Swift, Flutter, React Native, nativo) e é o que sobe build + metadados + screenshots num comando (`deliver`, `supply`, `pilot`, `match`). Verifique a atividade recente do repositório antes de adotar em projeto novo.
- **EAS Build / EAS Submit** quando o projeto é Expo/React Native: `eas submit` roda em macOS, Linux e Windows, então não exige Mac para enviar iOS (o build acontece na nuvem da Expo).
- **Electron Forge** (publishers integrados: signing + notarização + publish) para projeto Electron novo; **electron-builder** quando precisa de muitos targets de uma vez (MSIX, Snap, Flatpak, DMG).
- **MCP servers de loja** quando o usuário quer *conversar* com o console (editar listagem, responder avaliações, ler motivo de rejeição) em vez de escrever script. Opções open-source que existem hoje — todas de mantenedores individuais, jovens; **confira commits recentes, licença e escopo de permissão antes de instalar, e rode com conta de teste primeiro**:
  - `app-publish-mcp` (unificado App Store Connect + Google Play)
  - `app-console-mcp` (plugins de Google Play, App Store Connect e AdMob, com dry-run por padrão)
  - `google-play-developer-mcp` (cobertura ampla do Android Publisher v3)
  - `msstore-cli` exposto como skill/agente para Microsoft Store

  Instalar MCP server de terceiros dá a ele acesso às credenciais de publicação da conta. Trate como decisão de segurança: peça autorização explícita ao usuário, prefira servidor com dry-run, e nunca aponte para a conta de produção antes de testar.

## Esqueleto de CI

Veja `../assets/ci/release.yml`: workflow com jobs separados por loja, gate de pré-voo bloqueante, build assinado, upload em faixa de teste e **passo de publicação manual (`environment: production`)** que exige aprovação humana. Mantenha o padrão: CI envia para faixa de teste sozinho; produção só com aprovação.
