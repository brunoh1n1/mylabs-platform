Todo arquivo tem um **dono**, um **grupo** e três conjuntos de permissão. Veja uma linha do `ls -l`:

```text
-rw-r----- 1 ana financeiro 812 jan 10 09:12 folha.csv
```

Depois do primeiro caractere, que indica o tipo, leia em blocos de três:

| Quem | Trecho | Pode |
|---|---|---|
| dono (`ana`) | `rw-` | ler e escrever |
| grupo (`financeiro`) | `r--` | só ler |
| outros | `---` | nada |

## Os números são só uma soma

Ler vale 4, escrever vale 2, executar vale 1. Some por bloco:

- `rw-` = 4 + 2 = **6**
- `r--` = **4**
- `---` = **0**

Portanto, `chmod 640 folha.csv` produz exatamente a linha acima.

## Em pastas, o significado muda

- **r** permite listar os nomes.
- **w** permite criar e apagar o que está dentro.
- **x** permite entrar e acessar o que há lá.

Consequência que surpreende muita gente: quem tem `w` na pasta consegue apagar um arquivo mesmo sem poder escrever nele. Quem manda na remoção é a pasta.

## Fuja do 777

`chmod 777` resolve o erro na hora e deixa qualquer usuário da máquina alterar o arquivo. Pergunte primeiro **quem** precisa de acesso e **para quê**. Valores que cobrem a maioria dos casos:

| Uso | Permissão |
|---|---|
| chave privada, senha | `600` |
| configuração lida por um grupo | `640` |
| página pública | `644` |
| script | `750` ou `755` |
