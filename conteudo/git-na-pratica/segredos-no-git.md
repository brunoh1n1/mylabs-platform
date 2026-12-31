Credenciais em repositórios estão entre as causas mais comuns de invasão. O motivo é simples: é muito fácil errar, e o Git guarda o erro para sempre.

## Por que apagar não adianta

Cada commit é uma foto completa. Um commit novo sem o arquivo não altera as fotos antigas:

```bash
git log --all --oneline -- .env
git show 1c9d4aa:.env
```

Repositórios públicos são vigiados por programas que procuram chaves em cada envio. O prazo entre o vazamento e o uso indevido se mede em minutos. E tornar o repositório privado depois também não resolve: alguém já pode ter copiado.

## Se vazou: a ordem importa

1. **Troque a credencial.** Gere outra e desative a antiga. Esta é a única ação que elimina o risco. Faça antes de qualquer outra.
2. **Verifique o uso.** Consulte os registros do serviço desde a data do commit, e não desde a data em que você percebeu.
3. **Avise.** A equipe de segurança prefere mil alarmes falsos a um incidente escondido.
4. **Limpe o histórico**, se fizer sentido.
5. **Impeça a próxima.**

É comum ver gente gastar a tarde reescrevendo o histórico com a chave ainda válida. Inverter a ordem é o erro mais caro desta página.

## Procurar segredos

```bash
git log -p --all -S 'AKIA' --oneline
git grep -nE 'senha|secret|token' $(git rev-list --all) | head
```

O primeiro acha commits em que o texto entrou ou saiu. O segundo procura em **todas** as versões. Para uma varredura completa, ferramentas como `gitleaks` e `trufflehog` conhecem os formatos de centenas de serviços.

## O .gitignore na medida

```text
.env
.env.*
!.env.exemplo
*.pem
*.key
```

O `!` abre uma exceção: o arquivo de exemplo, sem valores verdadeiros, **deve** ser versionado, porque documenta o que o programa precisa.

O `.gitignore` não age sobre arquivos já registrados. Para tirar do controle sem apagar da sua pasta:

```bash
git rm --cached .env
```

Para saber qual regra está agindo sobre um arquivo:

```bash
git check-ignore -v .env
```

## Onde o segredo deve ficar

- **No desenvolvimento:** em um `.env` ignorado, com credenciais que só servem para desenvolvimento.
- **Na pipeline:** nos segredos do GitHub ou do GitLab, que são mascarados na saída.
- **Em produção:** em um cofre, como Vault ou o gerenciador de segredos do provedor.
- **Melhor ainda:** sem segredo nenhum. A pipeline pode provar a própria identidade ao provedor com OIDC e receber uma credencial que vale minutos.

Um segredo que expira em uma hora transforma um desastre em um susto.
