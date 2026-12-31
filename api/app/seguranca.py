import base64
import hashlib
import hmac
import os
import re
import secrets
import time
from collections import defaultdict, deque

from fastapi import HTTPException, Request

from . import config
from .banco import gravar, um

NOME = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9._-]{1,28})[A-Za-z0-9]$")
COOKIE = "mylabs"
N, R, P = 2**15, 8, 1


def _scrypt(senha: str, sal: bytes) -> bytes:
    return hashlib.scrypt(senha.encode(), salt=sal, n=N, r=R, p=P, maxmem=64 * 1024 * 1024)


def embaralhar(senha: str) -> str:
    sal = os.urandom(16)
    return f"{base64.b64encode(sal).decode()}${base64.b64encode(_scrypt(senha, sal)).decode()}"


def confere(senha: str, guardada: str) -> bool:
    if "$" not in guardada:  # conta criada por rede social, ainda sem senha
        return False
    sal, esperado = (base64.b64decode(p) for p in guardada.split("$"))
    return hmac.compare_digest(_scrypt(senha, sal), esperado)


# Usado quando o usuário não existe, para o tempo de resposta não revelar isso.
SENHA_FALSA = embaralhar(secrets.token_hex(8))


def _digerir(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def abrir_login(usuario: int) -> str:
    token = secrets.token_urlsafe(32)
    agora = int(time.time())
    gravar("DELETE FROM logins WHERE expira < ?", agora)
    expira = agora + config.DIAS_LOGIN * 86400
    gravar("INSERT INTO logins VALUES (?,?,?)", _digerir(token), usuario, expira)
    return token


def fechar_login(token: str) -> None:
    gravar("DELETE FROM logins WHERE token = ?", _digerir(token))


def usuario_do_token(token: str | None):
    if not token:
        return None
    return um(
        "SELECT u.* FROM logins l JOIN usuarios u ON u.id = l.usuario"
        " WHERE l.token = ? AND l.expira > ?",
        _digerir(token),
        int(time.time()),
    )


def usuario_atual(pedido: Request):
    u = usuario_do_token(pedido.cookies.get(COOKIE))
    if not u:
        raise HTTPException(401, "Entre na sua conta para continuar.")
    return u


def mesma_origem(cabecalhos) -> bool:
    """Barra pedidos vindos de outro site: a origem precisa ser o próprio endereço da plataforma."""
    origem = cabecalhos.get("origin")
    return bool(origem) and origem.split("://", 1)[-1] == cabecalhos.get("host")


class Limite:
    """Janela deslizante em memória."""

    def __init__(self, vezes: int, segundos: int):
        self.vezes, self.segundos = vezes, segundos
        self.marcas: dict[str, deque] = defaultdict(deque)

    def usar(self, chave: str) -> None:
        agora = time.monotonic()
        if len(self.marcas) > 10_000:
            self.marcas.clear()
        fila = self.marcas[chave]
        while fila and fila[0] < agora - self.segundos:
            fila.popleft()
        if len(fila) >= self.vezes:
            raise HTTPException(429, "Muitas tentativas. Aguarde alguns minutos.")
        fila.append(agora)
