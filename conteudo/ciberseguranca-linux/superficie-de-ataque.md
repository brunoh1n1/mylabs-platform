Superfície de ataque é tudo aquilo em que alguém de fora consegue tocar: portas abertas, contas, arquivos legíveis, programas com privilégio. O que não existe não pode ser explorado, por isso a primeira defesa é **tirar**.

## Três perguntas para qualquer servidor

**1. O que está ouvindo?**

```bash
ss -lntup
```

`127.0.0.1:5432` só aceita conexões da própria máquina. `0.0.0.0:5432` aceita de qualquer rede. Banco de dados raramente precisa do segundo.

**2. Quem pode entrar?**

Prefira chave a senha no SSH, remova contas de quem saiu e não use o root no dia a dia.

**3. O que roda com privilégio?**

Programas com *setuid* rodam com os poderes do dono, em geral root, não importa quem os chame. A lista deve ser curta e conhecida:

```bash
find / -xdev -perm -4000 -type f 2>/dev/null
```

Um `setuid` numa cópia do `bash` ou num script desconhecido é sinal clássico de invasão: é a porta dos fundos de quem quer voltar.

## Segredos fogem com facilidade

Os lugares onde mais aparecem: histórico do Git, arquivos `.env` legíveis por todos, histórico do shell, logs e cópias de segurança esquecidas.

Achou um? Nesta ordem:

1. **Troque** a credencial.
2. Veja se ela foi usada por alguém.
3. Só então limpe o lugar onde estava.

## Registre para conseguir responder

Sem logs, a pergunta "o que levaram?" não tem resposta. Envie os registros para fora da máquina: quem invade costuma apagá-los.

> Pratique só em ambientes seus ou com autorização por escrito. O laboratório a seguir é seu e será descartado no fim.
