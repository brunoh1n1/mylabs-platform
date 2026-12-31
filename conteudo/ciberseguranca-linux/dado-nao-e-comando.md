A lista das falhas mais graves em aplicações, mantida pela OWASP, muda de ordem a cada edição. As causas são quase sempre as mesmas, e a maior delas é misturar dado com comando.

## Injeção de SQL

```python
# vulnerável
db.execute(f"SELECT * FROM usuarios WHERE nome = '{nome}'")
```

Se `nome` for `' OR '1'='1`, a condição passa a ser sempre verdadeira, e a consulta devolve todo mundo. A correção é o **parâmetro**:

```python
db.execute("SELECT * FROM usuarios WHERE nome = ?", (nome,))
```

O banco recebe o comando e o valor por caminhos diferentes. Não existe texto que "escape".

Filtrar aspas não resolve: há dezenas de formas de contornar, e a pessoa chamada D'Ávila não consegue se cadastrar. Atenção também ao que **não** aceita parâmetro, como o nome da coluna na ordenação. Ali, use uma lista de valores permitidos:

```python
ORDENS = {"nome": "nome", "data": "criado_em"}
coluna = ORDENS.get(pedido, "nome")
```

## Injeção de comando

```python
os.system(f"ping -c 1 {host}")  # vulnerável
subprocess.run(["ping", "-c", "1", "--", host])  # correto
```

Com uma lista, não há shell para interpretar o `;`. O `--` impede que um valor começado em hífen vire opção.

## Script na página

Alguém escreve `<script>...</script>` no comentário, e o navegador de **outra** pessoa executa. É o XSS. A defesa é escapar na **saída**, de acordo com o lugar:

```python
from html import escape

f"<p>{escape(comentario)}</p>"
```

Frameworks atuais fazem isso sozinhos. A falha aparece quando alguém desliga a proteção, com `dangerouslySetInnerHTML` ou `| safe`. Como segunda camada, o cabeçalho `Content-Security-Policy` limita de onde os scripts podem vir.

## Caminho de arquivo

```python
open("/srv/notas/" + nome)  # e se nome for ../../etc/passwd ?
```

Resolva o caminho e confira se ele continua dentro da pasta:

```python
base = Path("/srv/notas").resolve()
alvo = (base / nome).resolve()
if not alvo.is_relative_to(base):
    raise PermissionError
```

## Endereço fornecido por quem usa

"Informe o link da imagem." O servidor busca... `http://169.254.169.254/`, o endereço interno que entrega as credenciais da máquina na nuvem. É o SSRF. Permita só os domínios esperados e bloqueie endereços internos **depois** de resolver o nome.

## O padrão por trás

Em todos os casos, pergunte: **este valor veio de onde, e quem vai interpretá-lo?** Se vem de fora e o destino é um interpretador, separe os dois. E "de fora" inclui o banco: aquele comentário foi gravado por alguém.
