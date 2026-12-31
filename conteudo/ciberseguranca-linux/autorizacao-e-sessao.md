A pessoa provou quem é. Agora vem a parte que mais falha: decidir o que ela pode fazer, a cada pedido.

## O número no endereço

```text
GET /pedidos/1041   → o meu
GET /pedidos/1042   → o de outra pessoa
```

Se o servidor confere só se há alguém conectado, basta trocar o número. A falha se chama IDOR e está por trás de muitos vazamentos grandes. A correção é incluir o dono na própria consulta:

```python
db.execute("SELECT * FROM pedidos WHERE id = ? AND dono = ?", (id, usuario.id))
```

Se não encontrou, responda **404**, e não 403. O 403 confirma que o pedido existe.

Trocar números por identificadores aleatórios dificulta adivinhar e não substitui a verificação: links são compartilhados, aparecem em registros e em históricos.

## Negue por padrão

Coloque a verificação em um lugar por onde **todo** pedido passa. A rota nova, criada na pressa, nasce bloqueada, e alguém precisa liberá-la de propósito. No modelo contrário, basta um esquecimento.

Esconder o botão na tela não é proteção. O endereço continua lá.

## Campos a mais

```python
usuario.atualizar(**request.json)
```

E se o JSON trouxer `"admin": true`? Aceite só os campos esperados, com uma lista explícita.

## Sessões

Depois de entrar, a pessoa recebe um identificador em um cookie. Quem o rouba **é** ela. Proteja:

```text
Set-Cookie: sessao=...; HttpOnly; Secure; SameSite=Lax; Path=/; Max-Age=28800
```

| Atributo | Impede |
|---|---|
| `HttpOnly` | leitura por um script na página |
| `Secure` | envio sem criptografia |
| `SameSite` | envio em pedidos disparados por outro site |

O identificador deve ser aleatório, longo, trocado ao entrar e **apagado no servidor** ao sair. Apagar só o cookie deixa a sessão roubada funcionando.

## Sobre JWT

É um texto assinado que carrega os dados da sessão. O conteúdo é **legível** por qualquer um, só não pode ser alterado. Cuidados: fixe o algoritmo aceito, confira a validade e o destinatário, use prazos curtos. E saiba que não dá para cancelar um antes do prazo, a menos que você mantenha uma lista. Para um site comum, a sessão no servidor é mais simples e mais segura.

## Limite as tentativas

Entrada, recuperação de senha e códigos precisam de limite por conta **e** por origem. Responda sempre igual: "Se o e-mail existir, enviaremos um link". Mensagens diferentes contam a um atacante quem tem conta.

## Erros

Para fora, uma mensagem genérica e um código. Os detalhes ficam no registro, com o mesmo código. Um rastreamento de erro na tela entrega caminhos, versões e, às vezes, senhas.
