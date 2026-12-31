# Entrar com Google, GitHub, LinkedIn e Discord

Cada botão só aparece quando os dois valores do provedor estão no `.env`. Sem nenhum, a plataforma funciona normalmente com nome de usuário e senha.

Troque `mylabs.dev.br` pelo seu endereço em todos os exemplos.

| Provedor | Onde criar | Endereço de retorno |
|---|---|---|
| Google | [Google Cloud, Credenciais](https://console.cloud.google.com/apis/credentials): ID do cliente OAuth, tipo "Aplicativo da Web" | `https://mylabs.dev.br/api/redes/google/retorno` |
| GitHub | [Developer settings, OAuth Apps](https://github.com/settings/developers) | `https://mylabs.dev.br/api/redes/github/retorno` |
| LinkedIn | [LinkedIn Developers](https://www.linkedin.com/developers/apps): peça o produto "Sign In with LinkedIn using OpenID Connect" | `https://mylabs.dev.br/api/redes/linkedin/retorno` |
| Discord | [Developer Portal, OAuth2](https://discord.com/developers/applications) | `https://mylabs.dev.br/api/redes/discord/retorno` |

No Google, publique o app na tela de consentimento. Enquanto ele estiver em teste, só as contas que você listar conseguem entrar.

Depois, no servidor:

```bash
nano .env        # GOOGLE_ID=... e GOOGLE_SEGREDO=...
docker compose up -d
```

## O que fica guardado

Só o número da conta no provedor. A plataforma não pede nem salva nome, foto ou e-mail. Quem entra pela primeira vez recebe um nome provisório e escolhe o seu na tela seguinte.

Contas nunca são unidas por e-mail. Para ligar uma rede a uma conta que já existe, a pessoa entra nela e usa **Conta > Entrar com redes sociais**.
