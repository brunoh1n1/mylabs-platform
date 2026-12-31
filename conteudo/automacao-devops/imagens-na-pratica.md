Um Dockerfile que funciona se escreve em cinco minutos. Um que é rápido de construir, pequeno e seguro exige entender três ideias.

## 1. Cada instrução é uma camada

O Docker guarda o resultado de cada instrução. Ao construir de novo, reaproveita as camadas até encontrar a primeira que mudou. **Dali em diante, refaz tudo.**

```dockerfile
COPY . .
RUN pip install -r requirements.txt
```

Nessa ordem, mudar uma vírgula no código reinstala todas as dependências. Invertendo, a instalação só se repete quando o arquivo de dependências muda:

```dockerfile
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
```

As camadas também **somam**. Apagar um arquivo em uma instrução posterior não reduz a imagem, porque ele continua na camada anterior. Instale e limpe na mesma linha:

```dockerfile
RUN apt-get update \
 && apt-get install -y --no-install-recommends curl \
 && rm -rf /var/lib/apt/lists/*
```

O mesmo vale para segredos: um `COPY chave.pem` seguido de `RUN rm chave.pem` deixa a chave legível na imagem.

## 2. Construir e entregar são coisas diferentes

Para compilar, você precisa de um compilador. Para rodar, não. O *multi-stage build* usa uma imagem para cada fase:

```dockerfile
FROM node:24 AS construcao
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:1.29-alpine
COPY --from=construcao /app/dist /usr/share/nginx/html
```

Só a segunda parte vira a imagem final. Os mais de 1 GB do ambiente Node ficam para trás.

## 3. O processo principal

```dockerfile
CMD ["python", "app.py"]    # o Python é o processo principal
CMD python app.py           # um shell pode ficar na frente
```

Ao parar um contêiner, o Docker envia `TERM` ao processo principal e espera 10 segundos. Se quem recebe é um shell que não repassa o sinal, a sua aplicação não sabe que deve terminar e é cortada à força, com pedidos pela metade. Use sempre a forma de lista.

## Segurança em cinco linhas

1. `USER` com um usuário comum. Root dentro do contêiner facilita muito a fuga para a máquina.
2. Base com versão fixa, nunca `latest`: a construção de amanhã deve dar o mesmo resultado que a de hoje.
3. `.dockerignore` com `.git`, `.env` e o que não faz parte do programa.
4. Uma varredura da imagem na pipeline, com `trivy` ou `grype`.
5. Reconstrua com frequência. Uma imagem parada há um ano acumula as falhas descobertas nesse período.

## Conferir

```bash
docker history minha-imagem     # tamanho de cada camada
docker run --rm minha-imagem id # com que usuário roda
docker run --rm --read-only --cap-drop ALL minha-imagem
```

O último comando roda com o disco somente leitura e sem privilégios. Se a aplicação funciona assim, você já tem um ótimo ponto de partida para produção.
