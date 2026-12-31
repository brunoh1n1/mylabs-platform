# MyLabs Platform

Plataforma de código aberto para aprender tecnologia **praticando**: cursos em português, um Linux descartável no navegador e correção automática de cada tarefa.

- **Terminal de verdade**, sem instalar nada. Cai a conexão e o trabalho continua lá.
- **Verificação por tarefa**, com dica e solução.
- **Vídeo curto em cada módulo**, narrado e com terminal animado, gerado a partir de um roteiro em YAML.
- **Trilhas** que ordenam os cursos até um objetivo.
- **Pontos, níveis, sequência de dias, medalhas e ranking**, com a opção de não aparecer.
- **Quizzes, progresso e certificado** com código que qualquer pessoa confere.
- **Conteúdo em YAML e Markdown**: um curso novo é um pull request, sem mexer em código.
- **Pouco dado pessoal**: só usuário, senha embaralhada e progresso. Não pede e-mail, nem quando a pessoa entra com [Google, GitHub, LinkedIn ou Discord](docs/redes-sociais.md).

Já vêm 7 cursos: Linux, Git, automação para DevOps, SRE, cibersegurança, IAM na nuvem e AIOps.

## Rodar no seu computador

Precisa de Docker com Compose.

```bash
git clone https://github.com/brunoh1n1/mylabs-platform.git && cd mylabs-platform
echo "EXECUTOR_TOKEN=$(openssl rand -hex 32)" > .env
docker compose up -d --build --wait
```

Abra http://localhost:8080 e crie sua conta. Para baixar os vídeos, rode `scripts/baixar_videos.sh`. Para virar administrador e ver o painel:

```bash
docker compose exec api python -m app.admin promover SEU_USUARIO
```

## Como funciona

![Arquitetura](docs/arquitetura.svg)

| Serviço | Papel |
|---|---|
| `web` | Caddy: HTTPS, interface em React e encaminhamento para a API |
| `api` | FastAPI: contas, cursos, quizzes, progresso, certificados e ponte do terminal |
| `executor` | cria, vigia e apaga os ambientes; é o único com acesso ao Docker |
| `laboratorio` | a imagem que cada aluno recebe |

Quando alguém clica em **Iniciar laboratório**, o executor cria um contêiner e roda o `preparar` do lab. Ao clicar em **Verificar tarefas**, cada `verificar` roda como root dentro desse contêiner, e o código de saída `0` significa tarefa cumprida. No fim do prazo, o contêiner é apagado.

### Pontos

Cada origem vale uma vez só, então refazer não soma: vídeo e leitura 10, quiz 30, tarefa de laboratório 20 (ou 5, se a pessoa abriu a solução), curso 200, trilha 500. As regras estão em [`api/app/jogo.py`](api/app/jogo.py).

### Isolamento

Oferecer um terminal a desconhecidos é arriscado, então cada ambiente nasce:

- sem rede nenhuma;
- com o sistema somente leitura e pastas temporárias de tamanho limitado;
- com usuário comum, nenhum programa *setuid* e `no-new-privileges`;
- com limite de memória, CPU e processos, e prazo de validade;
- opcionalmente, dentro do [gVisor](https://gvisor.dev), que separa o aluno do kernel da máquina.

**Em servidor público, use o gVisor** (`LAB_RUNTIME=runsc`) e uma máquina só para isto. O executor controla o Docker, o que equivale a ser root no servidor: ele não é publicado, fica em rede interna e exige um token.

## Colocar no ar

Num servidor com Docker e as portas 80 e 443 liberadas, aponte o domínio para ele e crie o `.env` a partir do [`.env.example`](.env.example):

```bash
COMPOSE_FILE=compose.yaml:compose.producao.yaml
ENDERECO=labs.exemplo.com.br
REGISTRO=ghcr.io/brunoh1n1/mylabs-platform
LAB_RUNTIME=runsc
EXECUTOR_TOKEN=...
```

```bash
docker compose pull && docker compose up -d --wait
```

O certificado HTTPS é emitido sozinho. `scripts/atualizar.sh` traz a versão nova e os vídeos, e `scripts/backup.sh` copia o banco. Agende os dois.

| Variável | Para quê |
|---|---|
| `CADASTRO` | `aberto`, `convite` (exige `CODIGO_CONVITE`) ou `fechado` |
| `GOOGLE_ID`, `GOOGLE_SEGREDO` e outros | [entrar com redes sociais](docs/redes-sociais.md) |
| `LAB_MAX_SESSOES` | quantos labs ao mesmo tempo |
| `LAB_MEMORIA_MB`, `LAB_CPUS` | limite de cada lab |

Reserve cerca de 400 MB para a plataforma e some `LAB_MEMORIA_MB` por lab simultâneo.

Como a plataforma não guarda e-mail, quem esquece a senha precisa de um administrador:

```bash
docker compose exec api python -m app.admin nova-senha USUARIO
```

## Criar um curso

Veja [CONTRIBUTING.md](CONTRIBUTING.md). A pipeline prova que todo lab começa pendente e fica resolvido com a solução escrita nele.

## Limites conhecidos

- Os labs não têm Docker nem Kubernetes dentro, porque isso exigiria privilégios que o isolamento atual nega.
- Funciona em uma única máquina. Não há fila: quando lota, o aluno é avisado para tentar mais tarde.
- As soluções ficam visíveis para o aluno e no repositório. O certificado mostra dedicação, não substitui uma prova.

## Licença

[MIT](LICENSE)
