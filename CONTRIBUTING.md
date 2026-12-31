# Como contribuir

## Um curso novo

Crie uma pasta em `conteudo/`, com letras minúsculas e hífens:

```text
conteudo/meu-curso/
  curso.yaml        título, resumo, área, nível, ordem e os módulos, cada um com suas aulas
  video-intro.yaml  aula do tipo vídeo: o roteiro
  introducao.md     aula do tipo leitura
  meu-lab.yaml      aula do tipo lab
  revisao.yaml      aula do tipo quiz
```

Copie a estrutura de `conteudo/linux-na-pratica`, que usa os quatro tipos. A carga horária é calculada a partir do conteúdo, e não informada: tempo real dos vídeos, ritmo de estudo na leitura, 1,5 minuto por pergunta e 6 por tarefa de laboratório.

### Anatomia de um lab

```yaml
texto: O cenário, em Markdown.
preparar: |
  # Roda como root, em /home/aluno, antes de o aluno entrar.
  echo oi > recado.txt && chown aluno:aluno recado.txt
tarefas:
  - titulo: Proteja o arquivo
    enunciado: Só o dono pode ler e escrever `~/recado.txt`.
    dica: Ler vale 4 e escrever vale 2.
    solucao: chmod 600 ~/recado.txt
    verificar: '[ "$(stat -c %a $CASA/recado.txt)" = 600 ]'
```

- `verificar` roda como root. Sair com `0` significa tarefa cumprida.
- Use `$CASA` para a pasta do aluno e `como_aluno comando` para rodar o que ele escreveu.
- Confira o **resultado**, não o comando usado. Costuma haver mais de um caminho certo.
- O ambiente não tem internet. Se faltar um programa, proponha em `laboratorio/Dockerfile`.
- Use só credenciais inventadas e IPs de documentação (`192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24`).

### Vídeos

Um roteiro é uma lista de cenas. Cada cena tem `titulo`, `fala` e um conteúdo visual: `pontos`, `tabela`, `fluxo`, `codigo` ou `terminal`, em que as linhas começadas por `$` aparecem sendo digitadas.

```bash
pip install -r midia/requirements.txt && playwright install chromium   # precisa também do ffmpeg
python midia/gerar.py meu-curso
```

Só é refeito o que mudou. Se a voz errar um termo, ajuste `midia/pronuncia.yaml`. Os arquivos ficam em `videos/`, fora do Git, e quem mantém o projeto os envia com `scripts/publicar_videos.sh`. A voz é a `pt_BR-faber`, do [Piper](https://github.com/OHF-Voice/piper1-gpl), de domínio público.

### Teste antes de enviar

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r api/requirements-dev.txt
docker build -t mylabs-laboratorio laboratorio
python scripts/testar_labs.py meu-curso
pytest
```

O teste confirma que cada tarefa **começa pendente** e **passa com a solução**.

## Código

```bash
ruff check . && ruff format .
docker compose up -d --build --wait
cd e2e && npm ci && npx playwright install chromium && npm test
```

O conteúdo deve ser seu ou ter licença compatível. Não copie material de cursos pagos.
