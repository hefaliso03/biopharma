# Listagem da loja (template)

| Campo | Play | Apple | Microsoft | Regra |
|---|---|---|---|---|
| Título | 30 | 30 | 256 | sem keyword stuffing, sem "grátis/melhor/#1" |
| Subtítulo | — | 30 | — | complemento, não repetição do título |
| Descrição curta | 80 | — | — | frase única de valor |
| Descrição longa | 4000 | 4000 | 10000 | benefício → funcionalidades → requisitos → links |
| Palavras-chave | (vêm do texto) | 100 chars | tags | separar por vírgula, sem espaço, sem marca de terceiros |

## Blocos obrigatórios na descrição longa

Se o app tem **assinatura** (exigência Apple 3.1.2):

```
SUBSCRIPTION
<Plan> — <price>/<period>, auto-renewable. Payment is charged to your Apple ID account
at confirmation of purchase. The subscription renews automatically unless cancelled at
least 24 hours before the end of the current period. Manage or cancel in Settings > Apple ID > Subscriptions.
Terms of Use (EULA): https://www.apple.com/legal/internet-services/itunes/dev/stdeula/
Privacy Policy: <sua url>
```

Se o app é de **saúde, finanças ou jurídico**: incluir disclaimer explícito de que não substitui orientação profissional.

## Checklist
- [ ] URL de suporte funcionando (abrir e conferir, inclusive typo de domínio)
- [ ] URL de privacidade funcionando
- [ ] Mesmo texto traduzido para cada idioma da listagem (não deixar idioma com placeholder)
- [ ] Sem menção a plataformas concorrentes ("também no Android") — Apple rejeita
- [ ] Sem preço no título/ícone
