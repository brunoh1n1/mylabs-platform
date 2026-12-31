Todo projeto acumula comandos: instalar, testar, empacotar, limpar. Um arquivo de tarefas os reúne em um lugar, com nome. O Make tem quase 50 anos, está em qualquer Linux e continua ótimo para isso.

## A regra

```makefile
alvo: dependencia1 dependencia2
	comando
	outro comando
```

O recuo é uma **tabulação**. Com espaços, o Make responde `missing separator`, o erro mais famoso da ferramenta. Configure o seu editor para respeitar isso em arquivos `Makefile`.

## Tarefas que não são arquivos

O Make nasceu para gerar arquivos: o nome do alvo é o arquivo a criar. Se existir na pasta um arquivo ou uma pasta chamada `teste`, ele conclui que o alvo já está pronto e não faz nada. Declare as tarefas como *phony*:

```makefile
.PHONY: teste limpar

teste:
	python3 -m unittest discover -s testes

limpar:
	rm -rf saida
```

## Arquivos de verdade

Quando o alvo é um arquivo, aproveite a comparação de datas:

```makefile
FONTES := $(wildcard src/*.py)

saida/app.tar.gz: $(FONTES)
	mkdir -p saida
	tar -czf $@ $^
```

O `$@` é o alvo, e o `$^` são todas as dependências. Rodando de novo sem mudar nada em `src`, o Make responde que está atualizado.

## Variáveis

```makefile
VERSAO ?= dev

pacote:
	echo "gerando $(VERSAO)"
```

O `?=` define um valor padrão que pode ser trocado na chamada: `make pacote VERSAO=1.2.0`.

Dentro da receita, o cifrão do **shell** precisa ser dobrado: `$$HOME`. Com um só, o Make tenta usar uma variável dele, que está vazia.

## Cada linha é um shell

```makefile
errado:
	cd src
	ls          # lista a pasta original, não a src

certo:
	cd src && ls
```

Cada linha roda em um shell separado. Encadeie com `&&` ou coloque os passos em um script.

Ative também a parada em erros dentro de canos:

```makefile
SHELL := bash
.SHELLFLAGS := -euo pipefail -c
```

## Ajuda automática

Uma convenção muito útil é documentar o alvo com `##` e gerar a lista a partir do próprio arquivo:

```makefile
.DEFAULT_GOAL := ajuda

ajuda: ## mostra esta lista
	@grep -E '^[a-z-]+:.*##' $(MAKEFILE_LIST) | sed -E 's/:.*## /\t/'

teste: ## roda os testes
	python3 -m unittest discover -s testes
```

O `@` no começo evita que o comando apareça na tela. Agora, `make` sozinho explica o projeto.

## Limites

O Make não é bom em lógica complicada. Se uma receita passou de umas cinco linhas, mova para um script e chame a partir dele. Existem alternativas mais novas, como `just` e `task`, com uma sintaxe mais amigável. A ideia é a mesma, e o importante é haver **uma** porta de entrada.
