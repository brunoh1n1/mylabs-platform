Um banco de senhas vazado é uma questão de tempo. O trabalho de quem projeta é garantir que, quando acontecer, o conteúdo valha pouco.

## Codificar, cifrar e resumir

Três coisas diferentes, confundidas o tempo todo:

| | Tem volta? | Precisa de chave? | Exemplo |
|---|---|---|---|
| codificar | sim, qualquer um | não | Base64 |
| cifrar | sim, com a chave | sim | AES |
| resumir (hash) | não | não | SHA-256 |

Base64 não protege nada: é só outra forma de escrever. Uma senha em Base64 em um arquivo de configuração está em texto puro.

Senhas de usuários devem ser **resumidas**, e não cifradas. Se fossem cifradas, quem roubasse o banco e a chave teria todas.

## Como os hashes são atacados

Ninguém "desfaz" um hash. O atacante **adivinha**: pega uma lista de senhas comuns, calcula o hash de cada uma e compara. Existem listas com bilhões de senhas reais, de vazamentos antigos.

```text
lista → "123456" → calcula → é igual a algum do banco?
```

Contra isso, duas defesas:

1. **Lentidão.** Uma função que leva 100 ms não incomoda quem entra uma vez. Para quem quer testar um bilhão, são três anos.
2. **Sal.** Um valor aleatório por conta. Obriga a repetir o trabalho para cada uma.

## O formato no Linux

O arquivo `/etc/shadow`, legível só pelo root, guarda:

```text
ana:$y$j9T$QfZ...$8Xk...:20480:0:99999:7:::
```

Entre os `$`: o algoritmo, os parâmetros, o sal e o hash.

| Prefixo | Algoritmo | Situação |
|---|---|---|
| `$1$` | MD5 | abandone |
| `$5$` e `$6$` | SHA-256 e SHA-512, com muitas voltas | aceitável |
| `$2b$` | bcrypt | bom |
| `$y$` | yescrypt | bom, padrão nas distribuições atuais |

Um `!` ou `*` no lugar do hash significa que não há senha válida para entrar.

## Em código

Em Python, sem instalar nada:

```python
import hashlib, os, hmac

sal = os.urandom(16)
resumo = hashlib.scrypt(senha.encode(), salt=sal, n=2**14, r=8, p=1)

# para conferir, com o mesmo sal
novo = hashlib.scrypt(tentativa.encode(), salt=sal, n=2**14, r=8, p=1)
hmac.compare_digest(resumo, novo)
```

O `compare_digest` leva sempre o mesmo tempo. Uma comparação comum para no primeiro byte diferente, e essa diferença pode ser medida de fora.

Em um sistema real, prefira uma biblioteca pronta, com Argon2. Ela guarda os parâmetros junto do hash e permite aumentá-los no futuro.

**Nunca invente o seu próprio método.** "SHA-256 duas vezes, com a senha invertida" parece esperto e é quebrado na mesma velocidade.
