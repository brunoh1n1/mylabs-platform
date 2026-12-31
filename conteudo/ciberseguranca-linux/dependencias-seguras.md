Instalar um pacote é executar o código de um desconhecido na sua máquina e, depois, em produção. Vale algum cuidado.

## Os ataques

**Nome parecido** (*typosquatting*). `requets` no lugar de `requests`. Basta um erro de digitação.

**Conta roubada.** O pacote é legítimo e conhecido. Alguém invade a conta de quem o mantém e publica uma versão envenenada, baixada milhares de vezes em poucas horas.

**Confusão de dependências.** A empresa usa um pacote interno chamado `mar-azul-comum`. Alguém publica no repositório público outro, com o mesmo nome e uma versão maior. O instalador escolhe o maior.

**Confiança conquistada.** Em 2024, descobriu-se uma porta dos fundos no `xz`, um compactador presente em quase todo Linux. A pessoa contribuiu com o projeto por cerca de dois anos antes de inseri-la. Foi achada por acaso, por um engenheiro intrigado com meio segundo de lentidão no SSH.

## Antes de adicionar

- Preciso mesmo? Vinte linhas suas podem ser melhores que uma dependência.
- Quem mantém? Quando foi a última versão?
- O nome está **exatamente** certo?
- Executa algo durante a instalação?

## Trave

O arquivo de travamento registra versões exatas e somas:

```text
requests==2.32.5 \
    --hash=sha256:2462f94637a34fd532264295e186976db0f5d453d1cdd31473c85a6a161affb6
```

Na pipeline, use sempre o comando que exige o arquivo: `npm ci`, `pip install --require-hashes`, `uv sync --locked`.

**Espere.** Muitas versões maliciosas são descobertas e removidas em poucos dias. Várias ferramentas têm uma opção de idade mínima. Uma semana de espera elimina boa parte do risco, exceto para correções urgentes de segurança.

Desligue os scripts de instalação quando possível: `npm ci --ignore-scripts`.

## Saiba o que você tem

Um **SBOM** é a lista de ingredientes do seu software: cada componente e sua versão. Quando surgir a próxima falha famosa, a pergunta "estamos afetados?" será respondida em minutos:

```bash
syft imagem:1.4 -o cyclonedx-json > sbom.json
grype sbom:sbom.json
```

Em 2021, com o Log4Shell, muitas empresas levaram semanas só para descobrir **onde** usavam a biblioteca.

## Proteja o que você publica

- Segunda etapa forte na conta que publica.
- Publicação só pela pipeline, com identidade temporária e sem chave guardada.
- Artefatos assinados, com a **procedência**: de qual commit e por qual pipeline foram gerados. O projeto SLSA descreve níveis para isso, e o Sigstore facilita a assinatura.

## Atualize sempre, em passos pequenos

Quem atualiza toda semana corrige uma falha crítica em uma hora. Quem está três anos atrasado precisa de um projeto de dois meses, sob pressão. O Dependabot e o Renovate abrem os pedidos. Os seus testes decidem.
