"""Tarefas de quem administra, pelo terminal do servidor.

docker compose exec api python -m app.admin promover NOME
docker compose exec api python -m app.admin nova-senha NOME
"""

import secrets
import sys

from . import banco, seguranca


def principal(args: list[str]) -> int:
    if len(args) != 2 or args[0] not in ("promover", "rebaixar", "nova-senha"):
        print(__doc__)
        return 2
    acao, nome = args
    banco.abrir()
    if acao == "nova-senha":
        senha = secrets.token_urlsafe(12)
        guardada = seguranca.embaralhar(senha)
        n = banco.gravar("UPDATE usuarios SET senha = ? WHERE nome = ?", guardada, nome)
        banco.gravar(
            "DELETE FROM logins WHERE usuario = (SELECT id FROM usuarios WHERE nome = ?)", nome
        )
        if n:
            print(f"Nova senha de {nome}: {senha}")
    else:
        valor = int(acao == "promover")
        n = banco.gravar("UPDATE usuarios SET admin = ? WHERE nome = ?", valor, nome)
    print("Feito." if n else "Usuário não encontrado.")
    return 0 if n else 1


if __name__ == "__main__":
    sys.exit(principal(sys.argv[1:]))
