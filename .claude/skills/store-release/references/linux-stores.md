# Flathub e Snap Store (Linux)

## Flathub

Fontes: <https://docs.flathub.org/docs/for-app-authors/submission> · <https://docs.flathub.org/docs/for-app-authors/metainfo-guidelines>

Gates:
- **App ID** em DNS reverso de um domínio que você controla (`com.seudominio.App`), usado no nome do manifest, no `.desktop` e no metainfo.
- `com.seudominio.App.metainfo.xml` válido: `name`, `summary`, `description`, `license` (SPDX), `developer`, `content_rating` (OARS), `screenshots` com URL pública, `releases` com versão e data. Valide: `flatpak run org.freedesktop.appstream.cli validate *.metainfo.xml`.
- Ícone 128x128+ e `.desktop` instalados nos caminhos do Flatpak.
- Permissões (`finish-args`) mínimas: `--filesystem=host` e `--share=network` amplos recebem o aviso de "potentially unsafe" na página do app.
- Build reprodutível: sem baixar dependências não fixadas; use `sha256` em cada fonte.
- Submissão: PR no repositório `flathub/flathub` (branch `new-pr`) com o manifest. Revisão é humana, por mantenedores, e costuma pedir ajustes — reserve dias.
- Verificação de autoria: colocar um arquivo de token no site do app pelo Flathub Developer Portal; builds ficam em builds.flathub.org.

```bash
flatpak-builder --force-clean --repo=repo build com.seudominio.App.yml
flatpak build-bundle repo app.flatpak com.seudominio.App
flatpak install --user app.flatpak && flatpak run com.seudominio.App   # testar de fato
```

## Snap Store

Fontes: <https://snapcraft.io/docs>

Gates:
- Nome registrado: `snapcraft register <nome>`.
- `snapcraft.yaml` com `base`, `confinement: strict` (classic exige pedido justificado e revisão manual), `grade: stable`, `adopt-info` ou `version`.
- Interfaces (`plugs`) mínimas; interfaces restritas precisam de aprovação no fórum.
- Ícone, `summary`, `description` e metadados preenchidos.

```bash
snapcraft                                    # constrói o .snap
snap install --dangerous ./app_1.0_amd64.snap  # testar
snapcraft export-login creds.txt             # 1x, guardar como secret de CI
SNAPCRAFT_STORE_CREDENTIALS=$(cat creds.txt) snapcraft upload --release=edge app.snap
# promover só depois de validar: --release=candidate → stable (pedir SIM ao usuário)
```

Canais: `edge` → `beta` → `candidate` → `stable`. Nunca publique direto em `stable` sem teste de instalação real.

## AppImage / .deb / .rpm

Não são lojas com revisão, mas se o usuário pedir "todas as plataformas", gere junto (`electron-builder -l AppImage deb rpm`, `flutter build linux`, `cargo tauri build`) e publique como release no GitHub com checksums.
