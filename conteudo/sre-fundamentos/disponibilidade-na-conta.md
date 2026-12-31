"Temos dois servidores, então estamos seguros." Talvez. Há uma conta que mostra quanto cada decisão de arquitetura vale, e ela cabe em um guardanapo.

## Em série, multiplica

Se o pedido precisa de **todas** as partes, as disponibilidades se multiplicam:

```text
balanceador 99,99%  ×  aplicação 99,9%  ×  banco 99,9%  =  99,79%
```

O conjunto é **pior** que a pior das partes. Cada dependência obrigatória a mais derruba o total. É o argumento mais forte para tornar uma dependência opcional.

## Em paralelo, a falha multiplica

Com duas cópias em que **qualquer uma** basta, o sistema só para se as duas falharem:

```text
uma cópia de 99%     falha 1% do tempo
duas cópias          falha 1% × 1% = 0,01%   →   99,99%
```

Parece mágica, e a letra miúda está aqui: a conta só vale se as falhas forem **independentes**. Duas cópias na mesma máquina, na mesma tomada ou com a mesma configuração errada caem juntas.

## O que costuma ser comum

- a mesma versão com defeito, publicada nas duas ao mesmo tempo;
- o mesmo banco, o mesmo DNS, o mesmo certificado;
- a mesma pessoa que sabe consertar.

Na prática, a maior parte das grandes quedas vem de **mudanças**, e não de máquinas que quebram. Redundância não protege contra um erro distribuído com eficiência para todas as cópias. Publicação gradual protege.

## Falhar menos ou voltar mais rápido

```text
disponibilidade = tempo entre falhas ÷ (tempo entre falhas + tempo de recuperação)
```

| | Falha a cada | Recupera em | Disponibilidade |
|---|---|---|---|
| A | 30 dias | 4 h | 99,45% |
| B | 60 dias | 4 h | 99,72% |
| C | 30 dias | 15 min | 99,97% |

Dobrar o tempo entre falhas (B) ajuda. Recuperar em 15 minutos (C) ajuda muito mais, e quase sempre custa menos: alerta bom, volta em um comando, roteiro testado.

## Quanto vale um nove

Cada nove a mais tende a multiplicar o custo. Antes de buscar o próximo, responda:

1. Quem usa perceberia a diferença?
2. Quanto custa uma hora parado, somando vendas, multas e confiança?
3. Quanto custa o próximo nove, por ano?

Se a terceira resposta é maior que a segunda, a meta atual já está certa. Dizer isso em voz alta, com os números na mão, é uma das contribuições mais valiosas de quem trabalha com confiabilidade.

## Um lembrete

A conta usa médias e independência, e o mundo real tem as duas em falta. Use-a para **comparar opções**, não para prometer. "A opção C nos dá cerca de dez vezes menos tempo parado que a A" é uma frase defensável. "Teremos 99,97%" não é.
