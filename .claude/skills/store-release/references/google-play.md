# Google Play — checklist e automação

Fontes oficiais: <https://developer.android.com/google/play/requirements/target-sdk> · <https://support.google.com/googleplay/android-developer> · <https://developers.google.com/android-publisher>

## Gates técnicos (BLOQUEIO)

- `targetSdk` ≥ **36** (Android 16) para apps novos e atualizações, desde 31/08/2026. Wear OS/Automotive ≥ 35; Android TV/XR ≥ 34. Extensão até 01/11/2026 por formulário no Play Console.
- `compileSdk` ≥ `targetSdk`. `minSdk` coerente com o que o código realmente suporta.
- Formato **AAB** (`bundleRelease`), não APK, para distribuição na Play.
- `versionCode` estritamente crescente. Play rejeita upload com código igual ou menor.
- Assinado com upload key registrada no Play App Signing. Perder a keystore sem Play App Signing = impossível atualizar o app.
- APK Signature Scheme v2+ (obrigatório desde API 30).
- Sem permissão declarada e não usada. Permissões sensíveis (localização em background, `QUERY_ALL_PACKAGES`, acessibilidade, SMS/chamadas, `MANAGE_EXTERNAL_STORAGE`, `AD_ID`) exigem declaração de uso no Play Console e, em vários casos, vídeo demonstrando a funcionalidade.
- 64-bit obrigatório; verifique ABIs em `app/build.gradle` e nas libs nativas.

## Gates de política (BLOQUEIO)

- **Data Safety** preenchido e **coerente com o código**. Google compara com o tráfego observado; divergência é rejeição e, reincidindo, suspensão da conta.
- Política de privacidade acessível por URL pública (sem typo no domínio), citando coleta, uso e exclusão de dados.
- **Exclusão de conta**: se o app permite criar conta, precisa de (a) exclusão dentro do app e (b) link web de solicitação de exclusão informado no Play Console.
- Classificação de conteúdo (IARC) respondida.
- Público-alvo e, se inclui crianças, conformidade com Families Policy (sem anúncios inadequados, sem SDK não aprovado).
- Assinaturas/compras: usar Google Play Billing para conteúdo digital. Mostrar preço, periodicidade, renovação automática e como cancelar, antes da compra.
- Conta de teste para o revisor quando há login. Credenciais no campo de acesso do app no Play Console.
- Declaração de app financeiro/saúde quando aplicável — categorias com exigência extra de documentação.
- **Trader status / dados do desenvolvedor verificados** (nome, endereço, telefone) para distribuição na UE.

## Teste fechado obrigatório (contas pessoais)

Conta pessoal criada após 13/11/2023: antes de solicitar acesso à produção, rodar **teste fechado com ≥ 12 testadores aceitos (opted in) por 14 dias contínuos**. Teste interno não conta. Mantenha margem (15–20 testadores) para quedas. Depois disso, "Solicitar acesso à produção" e aguardar análise da conta.

## Automação do envio

Opção A — **Google Play Developer API (Android Publisher v3)**, direto. Fluxo: criar edit → `edits.bundles.upload` → `edits.tracks.update` (track `internal` / `alpha` / `beta` / `production`, com `releaseNotes` e `userFraction` para rollout em etapas) → `edits.commit`. Service account com papel no Play Console e API habilitada.

Opção B — **fastlane `supply`** (`fastlane supply --aab app.aab --track internal --json_key key.json`), que também sobe textos (`metadata/android/`) e screenshots. Continua a opção mais agnóstica de stack.

Opção C — **MCP server** para Play (ver `mcp-and-tooling.md`), útil quando o usuário quer conversar com o console em vez de escrever script.

Opção D — **EAS Submit** (`eas submit -p android`) em projetos Expo.

Rollout seguro: subir em `internal` → validar instalação real → promover para `production` com rollout de 10–20% → 100%.

## Comandos de build

```bash
# Android nativo / Capacitor
./gradlew clean bundleRelease          # AAB
./gradlew lint testReleaseUnitTest

# Capacitor: antes do gradle
npm run build && npx cap sync android

# Flutter
flutter build appbundle --release

# Expo (nuvem)
eas build -p android --profile production
```

Valide o artefato antes de enviar:

```bash
bundletool build-apks --bundle=app.aab --output=app.apks --mode=universal   # instalar e testar de fato
```
