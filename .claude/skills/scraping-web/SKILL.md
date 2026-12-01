---
name: scraping-web
description: "Extrai dados de qualquer site usando Scrapling (Python). Use SEMPRE que o usuário pedir para raspar, extrair, coletar, puxar ou monitorar dados de um site, página, loja, catálogo ou portal; baixar conteúdo de uma URL em massa; montar um crawler/spider; transformar páginas em Markdown para RAG; ou quando um site bloquear o acesso com Cloudflare, CAPTCHA ou detecção de bot. Também para 'scraping', 'web scraping', 'crawler', 'raspagem de dados'."
---

# Scraping com Scrapling

Biblioteca Python de scraping com modo stealth (contorna Cloudflare Turnstile/Interstitial), parser estilo Scrapy/BeautifulSoup, spiders concorrentes e saída em Markdown pronta para LLM.

Repositório: https://github.com/D4Vinci/Scrapling · Docs: https://scrapling.readthedocs.io

Fale com o usuário em **português**.

## Regra zero — legalidade e ética

Antes de escrever qualquer código, verifique e diga ao usuário:

1. **Dado pessoal?** Se a página tem nome, CPF, e-mail, telefone ou dado de saúde de pessoas, a LGPD se aplica. Pergunte qual é a base legal antes de coletar. Não colete dado sensível "por garantia".
2. **Termos de uso e `robots.txt`.** Em spider, prefira `robots_txt_obey = True`. Se o usuário pedir para ignorar, faça, mas registre o aviso uma vez e siga.
3. **Carga no servidor.** Use `AutoThrottle` e concorrência baixa (≤ 10). Não transforme scraping em DoS.
4. **Login e paywall.** Nunca burle autenticação de terceiros. Usar credenciais do próprio usuário no site dele é aceitável; quebrar acesso pago alheio não é.

Nunca pule esta seção porque "é só um teste".

## Instalação

Escolha o extra conforme o uso — instalar tudo é lento:

```bash
pip install scrapling                 # só o parser (sem fetchers; import de scrapling.fetchers falha)
pip install "scrapling[fetchers]"     # HTTP + navegadores stealth  ← padrão
pip install "scrapling[shell]"        # habilita o CLI `scrapling extract` e o shell interativo
pip install "scrapling[ai]"           # servidor MCP
pip install "scrapling[all]"          # tudo

scrapling install                     # baixa os navegadores (só se for usar fetcher de navegador)
```

`scrapling install` **não** é necessário para requisições HTTP puras — só para `StealthyFetcher`/`StealthySession`.

## Árvore de decisão — qual fetcher usar

Suba de degrau só quando o anterior falhar. Navegador custa ~50x mais que HTTP.

| Situação | Use |
|---|---|
| HTML já vem pronto no `curl` | `Fetcher.get()` |
| Precisa manter cookies/sessão entre requisições | `FetcherSession(impersonate='chrome')` |
| Conteúdo só aparece depois do JavaScript | `StealthyFetcher.fetch()` |
| Cloudflare, CAPTCHA, bloqueio de bot | `StealthySession(solve_cloudflare=True)` |
| Muitas páginas / seguir links | `Spider` |

### HTTP simples

```python
from scrapling.fetchers import Fetcher

page = Fetcher.get('https://quotes.toscrape.com/')
textos = page.css('.quote .text::text').getall()
```

### Sessão com fingerprint de navegador

```python
from scrapling.fetchers import FetcherSession

with FetcherSession(impersonate='chrome') as s:
    page = s.get('https://exemplo.com/', stealthy_headers=True)
    dados = page.css('.produto .preco::text').getall()
```

### Site com JavaScript / bloqueio

```python
from scrapling.fetchers import StealthyFetcher, StealthySession

# uma página só (abre e fecha o navegador)
page = StealthyFetcher.fetch('https://exemplo.com/', solve_cloudflare=True)

# várias páginas (mantém o navegador aberto — muito mais rápido)
with StealthySession(headless=True, solve_cloudflare=True) as s:
    page = s.fetch('https://exemplo.com/lista', google_search=False)
    links = page.css('#conteudo a::attr(href)').getall()
```

### Crawler completo

```python
from scrapling.spiders import Spider, Response

class ProdutosSpider(Spider):
    name = "produtos"
    start_urls = ["https://exemplo.com/catalogo"]
    concurrent_requests = 10
    robots_txt_obey = True

    async def parse(self, response: Response):
        for item in response.css('.produto'):
            yield {
                "nome": item.css('.nome::text').get(),
                "preco": item.css('.preco::text').get(),
            }

resultado = ProdutosSpider().start()
resultado.items.to_json("produtos.json")   # ou .to_csv() / .to_jsonl() / .to_xml()
```

Templates prontos que evitam boilerplate: `CrawlSpider` (segue links por regra), `SitemapSpider`, `XMLFeedSpider`, `CSVFeedSpider`, `ShopifySpider`, `ContentSpider` (site inteiro → Markdown).

Em crawl longo, passe `crawldir` para poder parar com Ctrl+C e retomar do mesmo ponto.

## Sem escrever código (CLI)

Requer `pip install "scrapling[shell]"`. A extensão do arquivo define o formato: `.md`, `.txt` ou `.html`.

```bash
scrapling extract get 'https://exemplo.com/' saida.md
scrapling extract get 'https://exemplo.com/' saida.txt --css-selector '.artigo' --impersonate 'chrome'
scrapling extract fetch 'https://exemplo.com/js/' saida.md --css-selector '.item' --wait-selector '.item'
scrapling extract fetch 'https://exemplo.com/' saida.html --solve-cloudflare
scrapling shell                       # shell interativo (converte curl → Scrapling)
```

Use o CLI quando o usuário quer **o conteúdo**, não um script reutilizável.

## Markdown para RAG

`page.markdown()` devolve a página limpa e sanitizada, pronta para indexar — sem LLM no meio. Para um site inteiro, use o template `ContentSpider`.

## Quando o seletor quebrar

O site mudou o HTML e o CSS parou de achar o elemento? Scrapling tem rastreamento adaptativo: ele reencontra o elemento por similaridade. Veja "Smart Element Tracking" e `find_similar()` na documentação antes de reescrever o seletor na mão.

## Depuração — ordem dos passos

1. O retorno veio vazio? Imprima `page.status` e os primeiros 500 caracteres do HTML. Em geral é bloqueio (403/503) ou conteúdo via JS.
2. Bloqueio → suba para `StealthyFetcher`, depois `solve_cloudflare=True`.
3. Conteúdo via JS → `StealthySession(network_idle=True)` ou `--wait-selector`.
4. Dados vêm de uma API interna → ligue `record_requests=True` na sessão e use `session.network.search()`. Chamar a API direto é sempre mais rápido e estável que raspar HTML. **Tente isso antes de brigar com seletores.**

## API completa

Esta skill cobre o caminho comum. Para a API inteira e atualizada, o projeto publica uma Agent Skill oficial com toda a biblioteca:

https://github.com/D4Vinci/Scrapling/raw/refs/heads/main/agent-skill/Scrapling-Skill.zip

Baixe e extraia no diretório de skills do agente quando precisar de recursos além dos daqui (proxy rotation, DNS-over-HTTPS, CDP remoto, integração com Scrapy, servidor MCP).
