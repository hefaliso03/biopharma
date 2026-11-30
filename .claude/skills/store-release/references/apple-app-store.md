# Apple App Store (iOS/iPadOS) — checklist e automação

Fontes oficiais: <https://developer.apple.com/news/upcoming-requirements/> · <https://developer.apple.com/app-store/review/guidelines/> · <https://developer.apple.com/documentation/appstoreconnectapi>

## Gates técnicos (BLOQUEIO)

- Build com **Xcode 26+** e SDK da geração 26 (iOS 26, iPadOS 26, tvOS 26, visionOS 26, watchOS 26) — obrigatório desde 28/04/2026.
- Alvo mínimo **iOS 13** desde 09/09/2026.
- **Privacy manifest** (`PrivacyInfo.xcprivacy`) com motivos aprovados para todas as *required reason APIs*, incluindo as usadas por SDKs de terceiros; SDKs da lista de "commonly used" precisam do manifest e da assinatura deles.
- Número de build estritamente crescente por upload.
- Conformidade de exportação (criptografia) respondida por build em TestFlight → Gerenciar; sem isso o build não anexa à versão.
- Validação de recibo no dispositivo com SHA-256, ou migrada para `AppTransaction`/`Transaction`.
- Entitlements coerentes (Game Center, Push, App Groups) e provisioning profile válido; "Signing requires a development team" = definir Team em Signing & Capabilities.
- Nada de API privada, nada de código baixado em runtime que altere funcionalidade.

## Gates de política (BLOQUEIO)

- **2.1 — conta de demonstração**: crie e **teste você mesmo** DUAS contas reais em produção: (a) com assinatura ativa, acesso total; (b) sem assinatura, que cai na tela de pagamento para o revisor testar a compra. A conta Premium vai no campo de login do App Review; a segunda e as instruções, no campo Notas, em inglês, num bloco `DEMO ACCOUNTS`. Remova credenciais antigas das Notas para não se contradizer. Confirme no banco que o status da conta está ativo.
- **3.1.2 — assinaturas auto-renováveis**: descrição do app precisa de link do EULA padrão (<https://www.apple.com/legal/internet-services/itunes/dev/stdeula/>) e da política de privacidade; a tela de assinatura dentro do app precisa mostrar preço, duração, renovação automática e links de Termos/Privacidade. O grupo de assinatura precisa de localização, disponibilidade/países, preço e screenshot de revisão **para cada assinatura**.
- A **primeira** assinatura/grupo deve ir no MESMO envio da versão do app (app + grupo + assinaturas juntos). Enviar o app sozinho gera envio duplicado/"Rejeitado pelo desenvolvedor".
- Product IDs do backend idênticos aos do App Store Connect.
- **5.1.1(v) — exclusão de conta** dentro do app, com confirmação, se o app cria contas. Depois de qualquer merge/refatoração, rode `grep -r deleteAccount` e confirme a rota no backend **já deployada**.
- **App Privacy** (questionário) coerente com o código e com o privacy manifest.
- Classificação etária: responder às novas perguntas (exigido desde 31/01/2026).
- **Trader status** verificado para a UE — sem ele, app removido da App Store europeia e atualizações bloqueadas.
- 4.2 — app precisa ter funcionalidade própria; wrapper de site puro é rejeitado.
- 5.1.1 — não exigir login para funcionalidade que não precisa de conta; não exigir dados pessoais desnecessários.
- Screenshots reais do app nos tamanhos exigidos, sem mockup enganoso; URL de suporte e de privacidade funcionando.

## Validação de compra no backend

O revisor compra em **sandbox**. O backend deve tentar produção primeiro e, ao receber 404, repetir em `api.storekit-sandbox.itunes.apple.com`. Não fixe o ambiente em sandbox em produção. Variáveis típicas: `APPSTORE_KEY_ID`, `APPSTORE_ISSUER_ID`, `APPSTORE_PRIVATE_KEY` (conteúdo do `.p8`, colado pelo usuário), `APPSTORE_BUNDLE_ID`, `APPSTORE_PRODUCT_*_ID`. A chave sai de App Store Connect → Usuários e acesso → Integrações → Compras no app; o `.p8` baixa **uma única vez**.

## Build e envio

```bash
# Capacitor
npm run build && npx cap sync ios && npx cap open ios
# Xcode: destino "Any iOS Device (arm64)" → Product > Archive → Distribute App > App Store Connect > Upload

# Linha de comando (CI, macOS)
xcodebuild -workspace App.xcworkspace -scheme App -configuration Release \
  -archivePath build/App.xcarchive archive
xcodebuild -exportArchive -archivePath build/App.xcarchive \
  -exportOptionsPlist ExportOptions.plist -exportPath build
xcrun altool --upload-app -f build/App.ipa --type ios \
  --apiKey "$ASC_KEY_ID" --apiIssuer "$ASC_ISSUER_ID"   # ou: xcrun notarytool / fastlane pilot

# fastlane
fastlane pilot upload --ipa build/App.ipa        # TestFlight
fastlane deliver --submit_for_review             # metadados + envio

# Expo
eas build -p ios --profile production && eas submit -p ios
```

Prefira **chave de API do App Store Connect** a Apple ID + senha específica de app: senhas específicas expiram e quebram builds noturnos silenciosamente.

## Trocar build num envio ativo

Com envio ativo o seletor de build fica travado. Para trocar: remover o item do envio (⊖ na coluna AÇÃO), adicionar o build novo e recolocar app + grupo + assinaturas no mesmo envio. Clicar na linha do build só abre o detalhe do TestFlight.

Erro "Bad Gateway" no upload é transitório da Apple: tentar de novo mais tarde.

## Depois de enviar

Confirmar status "Aguardando revisão" na lista de envios e na barra lateral. Mudança só de backend não exige novo build; mudança no app exige build com número maior.
