O mesmo sistema roda na sua máquina, no ambiente de teste e em produção. O desafio é variar só o necessário, sem manter três cópias de tudo.

## Uma base e pequenas diferenças

O Compose combina arquivos. O segundo completa ou substitui o primeiro:

```bash
docker compose -f compose.yaml -f compose.producao.yaml up -d
```

```yaml
# compose.producao.yaml
services:
  api:
    image: registro.exemplo.com/loja/api:${VERSAO:?}
    build: !reset null
    mem_limit: 512m
```

A base tem o que é comum. Cada ambiente tem um arquivo curto só com as diferenças. Se esse arquivo cresce, os ambientes estão se afastando, e o teste vale cada vez menos.

## O que pode mudar

| Muda entre ambientes | Não deve mudar |
|---|---|
| endereços e credenciais | versão da aplicação testada |
| quantidade de cópias | versão do banco |
| limites de memória | sistema de base |
| nível de detalhe do log | formato do log |

Testar com SQLite e rodar com PostgreSQL parece prático, e um dia a consulta que passou nos testes falha em produção. Use o mesmo banco nos dois.

## Segredos

O `.env` serve para desenvolvimento. Em produção, variáveis de ambiente têm um problema: aparecem no `docker inspect`, em telas de erro e são herdadas por processos filhos. Arquivos montados são mais discretos:

```yaml
services:
  api:
    environment:
      BANCO_SENHA_FILE: /run/secrets/banco
    secrets: [banco]
secrets:
  banco:
    file: ./segredos/banco.txt
```

Muitas imagens oficiais aceitam variáveis terminadas em `_FILE` exatamente para isso. Em ambientes maiores, um cofre entrega o segredo na hora e registra quem pediu.

## Perfis

Nem tudo precisa subir sempre. Ferramentas de apoio ficam em um perfil:

```yaml
  painel:
    image: adminer:5
    profiles: [ferramentas]
```

```bash
docker compose --profile ferramentas up -d
```

## Quando o Compose não basta

Ele administra **uma** máquina. Se ela cai, tudo cai. Está na hora de pensar em Kubernetes ou em um serviço gerenciado quando você precisa de:

- várias máquinas, com troca automática se uma falhar;
- aumentar e diminuir a quantidade de cópias conforme o movimento;
- várias equipes publicando no mesmo lugar, com permissões separadas.

Se nada disso é verdade hoje, o Compose com backup e monitoração resolve, com muito menos a aprender e a manter. Muitos sistemas vivem felizes assim por anos.
