# Credenciais: o que Claude pode fazer e o que só o usuário faz

## Regra de ouro

Claude **nunca digita, lê, ecoa nem comita** segredos. O usuário cola nos campos/secrets. Claude confere e preenche apenas identificadores públicos.

| Dado | Quem fornece | É segredo? |
|---|---|---|
| Apple `.p8` (App Store Connect API / IAP) | usuário (download único) | **sim** |
| Apple Key ID, Issuer ID, Team ID, bundle ID | Claude pode conferir/preencher | não |
| Google service account JSON | usuário | **sim** |
| Android keystore + senhas | usuário | **sim** |
| applicationId, versionCode, Product IDs | Claude | não |
| Entra `clientSecret` | usuário | **sim** |
| tenantId, clientId, sellerId | Claude pode conferir | não (mas trate como privado) |
| Snapcraft `export-login` | usuário | **sim** |
| Developer ID / certificados `.p12` + senha | usuário | **sim** |

## O que não tem automação possível

Diga isso ao usuário sem rodeios, em vez de tentar contornar:

1. Abrir conta de desenvolvedor e pagar (Apple US$ 99/ano; Google US$ 25 único; Partner Center; verificação de identidade).
2. 2FA do titular da conta.
3. Primeira geração de chave de API com permissão de administrador.
4. Verificação de identidade/endereço e **trader status** (UE).
5. Reserva do primeiro nome de app em alguns portais e, no caso do Microsoft Store, possivelmente a primeira submissão.

## Onde guardar

- CI: secrets do GitHub Actions / variáveis de ambiente do provedor. Nunca no repositório, nem em `.env` comitado — confira `.gitignore` antes.
- Chave `.p8` em CI: como secret base64 (`base64 -w0 AuthKey.p8`), decodificada em arquivo temporário no runner e apagada no fim do job.
- Keystore Android: secret base64 + senhas em secrets separados.
- Variável nova em Railway/Vercel/Render fica **pendente até o deploy**. Verifique que o deploy foi feito antes de enviar o app para revisão, senão o revisor bate numa rota que não existe.

## Checagem antes de cada envio

```bash
# existe sem revelar valor
for v in ASC_KEY_ID ASC_ISSUER_ID GOOGLE_PLAY_JSON ANDROID_KEYSTORE_B64; do
  [ -n "${!v}" ] && echo "$v: definido (${#v} chars no nome, valor oculto)" || echo "$v: FALTANDO"
done
```
