Você não precisa entender a matemática para usar criptografia bem. Precisa saber qual ferramenta resolve qual problema, e o que nunca fazer.

## Simétrica e assimétrica

**Simétrica:** a mesma chave fecha e abre. Rápida, boa para grandes volumes. O problema é combinar a chave sem que ninguém veja.

**Assimétrica:** um par de chaves. A pública fecha, a privada abre. Lenta, mas resolve o problema do combinado.

O TLS usa as duas: a assimétrica para combinar uma chave temporária, e a simétrica para o resto da conversa.

## Cifrar um arquivo

```bash
openssl enc -aes-256-cbc -pbkdf2 -iter 600000 -salt -in dados.csv -out dados.enc
openssl enc -d -aes-256-cbc -pbkdf2 -iter 600000 -in dados.enc -out dados.csv
```

O `-pbkdf2` torna lenta a transformação da senha em chave. Sem ele, o `openssl` usa um método antigo e rápido demais.

Para uso diário, prefira ferramentas mais simples e difíceis de usar errado, como o `age`:

```bash
age -r age1qexemplo... -o dados.age dados.csv
```

Um detalhe do modo CBC acima: ele esconde, mas não detecta alteração de forma confiável. Ferramentas modernas usam modos **autenticados**, como o AES-GCM, que fazem as duas coisas.

## Assinar

```bash
openssl genpkey -algorithm ed25519 -out privada.pem
openssl pkey -in privada.pem -pubout -out publica.pem

openssl pkeyutl -sign -rawin -inkey privada.pem -in pacote.tar.gz -out pacote.sig
openssl pkeyutl -verify -rawin -pubin -inkey publica.pem -in pacote.tar.gz -sigfile pacote.sig
```

Assina-se com a **privada** e confere-se com a **pública**, o contrário de cifrar. Uma soma SHA-256 publicada ao lado do arquivo protege contra corrupção no download, e não contra invasão do site: quem troca o arquivo troca a soma também. A assinatura protege dos dois.

## O que nunca fazer

- **Criar o seu próprio algoritmo.** Nem especialistas acertam sozinhos.
- **Usar algoritmos vencidos:** MD5 e SHA-1 para assinar, DES, RC4.
- **Modo ECB.** Blocos iguais geram saídas iguais, e padrões do original continuam visíveis.
- **Gerar chaves com um sorteio comum.** Use `openssl rand`, `/dev/urandom` ou o módulo `secrets` do Python. O `random` é previsível.
- **Guardar a chave junto do dado cifrado.** É a chave embaixo do tapete.

## Em repouso e em trânsito

"Os dados são cifrados" exige duas perguntas. **No caminho**, com TLS, inclusive entre os serviços internos? **Guardados**, no disco e no backup?

E a terceira, a mais importante: **quem tem a chave?** Um disco cifrado protege contra o roubo do disco. Não protege contra quem invade o servidor ligado, porque ali ele já está aberto.

## Troque as chaves

Toda chave deve ter prazo e um jeito ensaiado de ser trocada. Se a troca exige parar tudo e ninguém sabe fazer, no dia de um vazamento você descobrirá isso da pior forma.
