# Mac App Store e notarização (macOS)

Fontes: <https://developer.apple.com/news/upcoming-requirements/> · <https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution>

Dois caminhos distintos. Decida com o usuário qual (ou ambos):

| | Mac App Store | Fora da loja (DMG/PKG direto) |
|---|---|---|
| Revisão humana | Sim (App Review) | Não — apenas verificação automática |
| Sandbox obrigatório | Sim (App Sandbox) | Não |
| Processo | Archive → Upload → revisão | Assinar → **notarizar** → `stapler` |
| Certificado | Apple Distribution / Mac App Distribution + Mac Installer Distribution | **Developer ID Application** / Developer ID Installer |

## Gates comuns

- Nenhum arquivo do pacote pode ter o atributo estendido `com.apple.quarantine` (exigência desde 18/02/2025). Limpe: `xattr -cr App.app`.
- **Hardened Runtime** habilitado; entitlements só os necessários (`com.apple.security.cs.allow-jit` etc. apenas se realmente usados).
- Notarização apenas por **`notarytool`** — `altool` e Xcode ≤ 13 não são aceitos desde 01/11/2023.
- Assinatura "deep" na ordem correta: frameworks e helpers primeiro, bundle principal por último, com `--options runtime --timestamp`.
- Versão/build crescentes.

## Mac App Store (adicional)

- **App Sandbox obrigatório**. Consequência prática: o app sandboxed **não pode** invocar binários externos como `xcodebuild`, `notarytool`, `git` — se seu app depende disso, ele não cabe na Mac App Store; distribua fora dela.
- Sem helpers que baixem código executável; sem uso de API privada.
- Privacy manifest e App Privacy iguais aos do iOS.
- Exclusão de conta dentro do app, se cria conta (5.1.1(v)).
- Screenshots 2880x1800 (ou tamanhos aceitos), ícone 1024px.

## Receitas

```bash
# Mac App Store
xcodebuild -scheme App -configuration Release -archivePath build/App.xcarchive archive
xcodebuild -exportArchive -archivePath build/App.xcarchive \
  -exportOptionsPlist ExportOptions-MAS.plist -exportPath build
xcrun altool --upload-app -f build/App.pkg --type macos \
  --apiKey "$ASC_KEY_ID" --apiIssuer "$ASC_ISSUER_ID"

# Fora da loja: assinar + notarizar + grampear
codesign --deep --force --options runtime --timestamp \
  --sign "Developer ID Application: NOME (TEAMID)" App.app
ditto -c -k --keepParent App.app App.zip
xcrun notarytool submit App.zip --key AuthKey.p8 --key-id "$ASC_KEY_ID" \
  --issuer "$ASC_ISSUER_ID" --wait
xcrun stapler staple App.app
spctl -a -vvv -t install App.app        # deve dizer "accepted ... Notarized Developer ID"
```

Electron: `electron-builder` com `"mac": { "hardenedRuntime": true, "notarize": true }` e `ELECTRON_BUILDER_NOTARIZE` configurado por chave de API (não por senha específica de app, que expira). Tauri: `npm run tauri build -- --target universal-apple-darwin` com `APPLE_API_KEY`/`APPLE_API_ISSUER` no ambiente.
