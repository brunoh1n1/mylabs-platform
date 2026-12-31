"""Entrar com Google, GitHub, LinkedIn ou Discord (OAuth 2.0 com PKCE).

Guardamos só o número da conta no provedor. Nome, foto e e-mail não são pedidos nem salvos, e contas
nunca são unidas por e-mail: para ligar uma rede a uma conta, a pessoa precisa estar dentro dela.
"""

import base64
import hashlib
import os
import secrets
import time
from dataclasses import dataclass
from urllib.parse import urlencode

import httpx


@dataclass(frozen=True)
class Provedor:
    nome: str
    autorizar: str
    token: str
    perfil: str
    escopo: str
    campo: str


PROVEDORES = {
    "google": Provedor(
        "Google",
        "https://accounts.google.com/o/oauth2/v2/auth",
        "https://oauth2.googleapis.com/token",
        "https://openidconnect.googleapis.com/v1/userinfo",
        "openid",
        "sub",
    ),
    "github": Provedor(
        "GitHub",
        "https://github.com/login/oauth/authorize",
        "https://github.com/login/oauth/access_token",
        "https://api.github.com/user",
        "",
        "id",
    ),
    "linkedin": Provedor(
        "LinkedIn",
        "https://www.linkedin.com/oauth/v2/authorization",
        "https://www.linkedin.com/oauth/v2/accessToken",
        "https://api.linkedin.com/v2/userinfo",
        "openid profile",
        "sub",
    ),
    "discord": Provedor(
        "Discord",
        "https://discord.com/oauth2/authorize",
        "https://discord.com/api/oauth2/token",
        "https://discord.com/api/users/@me",
        "identify",
        "id",
    ),
}
VALIDADE = 600
_pendentes: dict[str, tuple[float, str, str, int | None]] = {}


class Recusado(Exception):
    pass


def credencial(chave: str) -> tuple[str, str]:
    prefixo = chave.upper()
    return os.environ.get(f"{prefixo}_ID", ""), os.environ.get(f"{prefixo}_SEGREDO", "")


def ativos() -> list[dict]:
    """Só aparece na tela o provedor que tem credencial configurada."""
    return [{"chave": c, "nome": p.nome} for c, p in PROVEDORES.items() if all(credencial(c))]


def comecar(chave: str, retorno: str, usuario: int | None) -> tuple[str, str]:
    """Devolve o endereço do provedor e o estado, que também vai num cookie."""
    p, (cliente, _) = PROVEDORES[chave], credencial(chave)
    agora = time.time()
    for velho in [e for e, v in _pendentes.items() if v[0] < agora]:
        del _pendentes[velho]
    if len(_pendentes) > 5000:
        raise Recusado("Muitos pedidos agora. Tente de novo em instantes.")
    estado, verificador = secrets.token_urlsafe(32), secrets.token_urlsafe(48)
    _pendentes[estado] = (agora + VALIDADE, chave, verificador, usuario)
    desafio = base64.urlsafe_b64encode(hashlib.sha256(verificador.encode()).digest()).rstrip(b"=")
    dados = {
        "client_id": cliente,
        "redirect_uri": retorno,
        "response_type": "code",
        "state": estado,
        "code_challenge": desafio.decode(),
        "code_challenge_method": "S256",
    }
    if p.escopo:
        dados["scope"] = p.escopo
    return f"{p.autorizar}?{urlencode(dados)}", estado


async def concluir(chave: str, codigo: str, estado: str, retorno: str) -> tuple[str, int | None]:
    """Troca o código pela identidade. Devolve (número da conta, usuário que pediu a ligação)."""
    expira, de, verificador, usuario = _pendentes.pop(estado, (0, "", "", None))
    if expira < time.time() or de != chave:
        raise Recusado("O pedido de entrada expirou. Tente de novo.")
    p, (cliente, segredo) = PROVEDORES[chave], credencial(chave)
    dados = {
        "client_id": cliente,
        "client_secret": segredo,
        "code": codigo,
        "grant_type": "authorization_code",
        "redirect_uri": retorno,
        "code_verifier": verificador,
    }
    # O LinkedIn recusa o verificador do PKCE em aplicações que usam segredo.
    if chave == "linkedin":
        del dados["code_verifier"]
    try:
        async with httpx.AsyncClient(timeout=10, headers={"Accept": "application/json"}) as c:
            token = (await c.post(p.token, data=dados)).raise_for_status().json()["access_token"]
            r = await c.get(p.perfil, headers={"Authorization": f"Bearer {token}"})
            conta = r.raise_for_status().json()[p.campo]
    except (httpx.HTTPError, KeyError, ValueError) as e:
        raise Recusado(f"O {p.nome} não confirmou a entrada. Tente de novo.") from e
    return str(conta), usuario
