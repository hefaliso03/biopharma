# Microsoft Store (Windows) — checklist e automação

Fontes: <https://learn.microsoft.com/windows/apps/publish/msstore-dev-cli/overview> · <https://github.com/microsoft/store-submission> · <https://learn.microsoft.com/windows/apps/publish/store-policies>

## Pré-requisitos

- Conta no **Partner Center** (individual ou empresa; empresa exige verificação de identidade, pode levar dias).
- Nome do app **reservado** no Partner Center antes do primeiro envio.
- App registrado em **Microsoft Entra ID** com papel **Manager** no Partner Center → fornece `tenantId`, `clientId`, `clientSecret`, `sellerId` para a CLI.
- Limitação conhecida: a MSStore CLI atualiza app cuja **primeira submissão já foi publicada manualmente** no Partner Center, e historicamente só apps gratuitos. Para app pago, o primeiro envio e alterações de preço podem precisar do portal. Confirme no Learn antes de prometer automação total.

## Gates técnicos

- Pacote **MSIX/MSIXBUNDLE** (preferido) ou instalador `.exe`/`.msi` no fluxo "EXE/MSI app".
- `Package.appxmanifest`: `Identity` (Name, Publisher, Version) exatamente igual ao reservado no Partner Center; `Publisher` precisa casar com o certificado.
- Versão com o 4º campo = 0 (`1.2.3.0`); Store rejeita revisão diferente de 0 e exige versão crescente.
- Assinatura: para Store, a Microsoft reassina; para distribuição fora da Store, certificado de code signing (EV ou Trusted Signing) — SmartScreen marca binário sem reputação.
- Capacidades (`capabilities`) mínimas e justificadas. `runFullTrust`, `broadFileSystemAccess` e capacidades restritas exigem justificativa e podem exigir aprovação.
- Testar com **Windows App Certification Kit (WACK)**: `appcert.exe test -appxpackagepath app.msix -reportoutputpath report.xml`. Falha no WACK = rejeição.

## Gates de política

- Classificação etária via questionário IARC.
- Política de privacidade obrigatória se coleta qualquer dado.
- Descrição, capturas (1366x768 ou superior), ícone da Store, idiomas da listagem.
- Monetização: compras digitais devem usar o Store commerce quando aplicável; declare se usa comércio próprio.
- Sem submissão em voo: uma submissão pendente bloqueia a próxima — verifique o status antes de criar.

## Envio automatizado

```bash
# Instalar (Windows)
winget install Microsoft.DevHome   # ou: dotnet tool install -g MSStore.CLI

msstore reconfigure --tenantId <t> --clientId <c> --clientSecret <s> --sellerId <id>
msstore apps list
msstore publish ./App.msix --appId <ProductId> --noCommit    # cria rascunho
msstore submission status <ProductId>
msstore submission publish <ProductId>                        # commit (pedir SIM ao usuário)
```

Em CI, use a action `microsoft/store-submission` com os mesmos segredos. Alternativa programática: Microsoft Store submission API (REST) no Partner Center.

## Build por stack

```bash
# Electron
npx electron-builder --win appx          # ou: electron-forge make --platform win32
# Tauri
npm run tauri build -- --bundles msi,nsis
# .NET / MAUI / WinUI 3
dotnet publish -f net9.0-windows10.0.19041.0 -c Release -p:GenerateAppxPackageOnBuild=true
# Flutter
flutter build windows --release           # empacotar com msix: dart run msix:create --store
```
