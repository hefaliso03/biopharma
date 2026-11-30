# Screenshots e artes por loja

## Tamanhos

| Loja | Obrigatório |
|---|---|
| App Store (iPhone) | 6,9" (1320x2868 ou 2868x1320) — Apple deriva os demais; 6,5" ainda aceito em alguns casos |
| App Store (iPad) | 13" (2064x2752) se o app suporta iPad |
| App Store (Mac) | 2880x1800 (ou 2560x1600 / 1440x900) |
| Play (telefone) | 2 a 8 imagens, lado maior 1080–7680px, proporção 16:9 ou 9:16 |
| Play (tablet) | 7" e 10" se declara suporte a tablet |
| Play (gráfico de destaque) | 1024x500 — obrigatório |
| Play (ícone) | 512x512 PNG 32-bit |
| App Store (ícone) | 1024x1024 sem transparência, sem cantos arredondados |
| Microsoft Store | ≥ 1366x768; ícone da Store 300x300 |
| Flathub | screenshots com URL pública no metainfo, 16:9 preferido |

## Regras que causam rejeição
- Captura que não é do app atual (mockup, tela de outra versão, texto promocional cobrindo a UI).
- Status bar com bateria/hora falsas ou operadora inventada.
- Conteúdo de exemplo que parece real (dados de pessoas, valores financeiros apresentados como reais).
- Idioma da captura diferente do idioma da listagem.

## Gerar automaticamente

```bash
# Build web/PWA ou Capacitor: Playwright já está instalado neste ambiente
node -e '
const {chromium} = require("playwright");
(async () => {
  const sizes = {"iphone69":[440,956],"ipad13":[1032,1376],"android":[412,915]};
  const b = await chromium.launch();
  for (const [name,[w,h]] of Object.entries(sizes)) {
    const p = await b.newPage({viewport:{width:w,height:h}, deviceScaleFactor:3});
    await p.goto("http://localhost:5173");
    for (const [i,route] of ["/", "/dashboard", "/account"].entries()) {
      await p.goto("http://localhost:5173"+route);
      await p.waitForLoadState("networkidle");
      await p.screenshot({path:`store/screenshots/${name}-${i+1}.png`});
    }
    await p.close();
  }
  await b.close();
})();'
```

Nativo: `fastlane snapshot` (iOS, via UI tests) e `fastlane screengrab` (Android). Nos dois casos, os arquivos vão para `fastlane/metadata/<plataforma>/` e sobem com `deliver`/`supply`.
