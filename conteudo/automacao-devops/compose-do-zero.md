O Docker Compose descreve um conjunto de contêineres em um arquivo. É perfeito para desenvolvimento e suficiente para muitos sistemas de uma máquina só.

## Um arquivo completo

```yaml
services:
  web:
    image: nginx:1.29-alpine
    ports: ["8080:80"]
    networks: [publica]
    depends_on: [api]

  api:
    build: ./api
    environment:
      BANCO_HOST: banco
      BANCO_SENHA: ${BANCO_SENHA:?defina BANCO_SENHA no .env}
    networks: [publica, interna]
    restart: unless-stopped
    depends_on:
      banco:
        condition: service_healthy

  banco:
    image: postgres:18
    environment:
      POSTGRES_PASSWORD: ${BANCO_SENHA:?defina BANCO_SENHA no .env}
    volumes: ["dados:/var/lib/postgresql"]
    networks: [interna]
    healthcheck:
      test: ["CMD", "pg_isready", "-U", "postgres"]
      interval: 5s
      timeout: 3s
      retries: 10

networks:
  publica:
  interna:
    internal: true

volumes:
  dados:
```

## As decisões que importam

**Portas.** `"8080:80"` significa porta 8080 da máquina para a 80 do contêiner. Só o `web` publica. Atenção: por padrão, a porta é aberta em **todos** os endereços, e o Docker cria regras que passam na frente de vários firewalls. Para uso local, escreva `"127.0.0.1:8080:80"`.

**Redes.** O `web` não alcança o banco, porque não estão na mesma rede. Se o site for invadido, o atacante ainda precisa passar pela API. O `internal: true` impede que os serviços dessa rede acessem a internet.

**Nomes.** O nome do serviço vira endereço. A API usa `banco:5432`.

**Variáveis.** O Compose lê o arquivo `.env` da mesma pasta. A forma `${VAR:?mensagem}` faz a subida **falhar** se a variável não existir, o que é melhor que subir um banco com senha vazia.

**Saúde.** Sem a condição `service_healthy`, o `depends_on` espera apenas o contêiner ser criado, não o banco aceitar conexões. Ainda assim, a API deve saber tentar de novo: em produção, o banco também reinicia no meio do dia.

## O dia a dia

```bash
docker compose up -d --build --wait
docker compose ps
docker compose logs -f api
docker compose exec banco psql -U postgres
docker compose down
```

O `down` remove contêineres e redes e **mantém** os volumes. Já o `down -v` apaga os dados. Tenha cuidado com essa letra.

Antes de subir, veja o arquivo final, com as variáveis já trocadas:

```bash
docker compose config
```

A saída mostra segredos em texto puro. Não cole em um chamado.
