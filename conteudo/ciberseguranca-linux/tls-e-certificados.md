O TLS está em toda parte e, quando falha, a mensagem raramente ajuda. Com três comandos e quatro conceitos, você resolve quase todos os casos.

## O que há em um certificado

```bash
openssl x509 -in site.crt -noout -subject -issuer -dates -ext subjectAltName
```

- **Nomes** (`subjectAltName`): os endereços para os quais vale. Os navegadores ignoram o antigo campo CN.
- **Emissor**: quem assinou.
- **Validade**: início e fim.
- **Chave pública** do site.

## O que é conferido

1. O endereço acessado está na lista de nomes?
2. Está dentro da validade?
3. A assinatura leva a uma autoridade em que confio?
4. Foi revogado?

Uma falha em qualquer uma gera o aviso. Aceitar o aviso "só desta vez" anula a proteção: é exatamente o que apareceria se alguém estivesse no meio do caminho.

## Ver o que um servidor apresenta

```bash
openssl s_client -connect exemplo.com:443 -servername exemplo.com </dev/null
```

O `-servername` informa o nome desejado, porque um mesmo IP pode atender vários sites. No fim, procure `Verify return code: 0 (ok)`.

| Erro | Causa provável |
|---|---|
| certificate has expired | a renovação automática falhou |
| hostname mismatch | o endereço não está na lista de nomes |
| self-signed certificate | falta uma autoridade reconhecida |
| unable to get local issuer | o servidor não envia o **intermediário** |

A última confunde muita gente: funciona no navegador, que guarda intermediários de outros sites, e falha no `curl`. Configure o servidor com a cadeia completa.

## A autoridade interna

Para serviços internos, muitas empresas criam a própria autoridade. A chave dela é a mais sensível de todas: quem a tem emite certificados para **qualquer** endereço, e as máquinas da empresa confiam. Guarde-a desligada da rede e use uma intermediária para o dia a dia.

## Validade cada vez menor

Os certificados públicos vêm encurtando. Foram de anos para 398 dias, depois 200 em 2026, e o calendário aprovado chega a 47 dias em 2029. Renovar à mão deixa de ser possível. Automatize com o protocolo ACME (`certbot`, Caddy) e crie um alerta que confere **de fora** quantos dias faltam.

## Autenticação mútua

No uso comum, só o servidor se identifica. Com mTLS, o cliente também apresenta um certificado. É uma excelente proteção entre serviços: uma senha roubada não basta para se conectar.

## Nunca desligue a verificação

`curl -k`, `verify=False`, `NODE_TLS_REJECT_UNAUTHORIZED=0`. Todos fazem a mesma coisa: aceitam qualquer um. Entram "só para testar" e ficam anos em produção. Se a autoridade é interna, informe-a:

```bash
curl --cacert autoridade.crt https://interno.exemplo
```
