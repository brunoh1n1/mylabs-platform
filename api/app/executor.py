import httpx
from fastapi import HTTPException

from . import config

CABECALHO = {"Authorization": f"Bearer {config.EXECUTOR_TOKEN}"}
FORA = "Os laboratórios estão indisponíveis agora. Tente de novo em instantes."

cliente = httpx.AsyncClient(base_url=config.EXECUTOR_URL, headers=CABECALHO, timeout=75)


async def _pedir(metodo: str, caminho: str, corpo: dict | None = None) -> httpx.Response:
    try:
        return await cliente.request(metodo, caminho, json=corpo)
    except httpx.HTTPError as e:
        raise HTTPException(503, FORA) from e


async def criar(preparar: str, minutos: int) -> dict:
    r = await _pedir("POST", "/sessoes", {"preparar": preparar, "minutos": minutos})
    if r.status_code == 429:
        raise HTTPException(503, "Todos os laboratórios estão ocupados. Tente em alguns minutos.")
    if r.status_code != 200:
        raise HTTPException(503, FORA)
    return r.json()


async def executar(sessao: str, roteiro: str) -> int:
    r = await _pedir("POST", f"/sessoes/{sessao}/executar", {"roteiro": roteiro})
    if r.status_code == 404:
        raise HTTPException(410, "Este laboratório terminou. Inicie de novo.")
    if r.status_code != 200:
        raise HTTPException(503, FORA)
    return r.json()["codigo"]


async def renovar(sessao: str, expira: int) -> int:
    r = await _pedir("POST", f"/sessoes/{sessao}/renovar", {"expira": expira})
    if r.status_code != 200:
        raise HTTPException(410, "Este laboratório terminou. Inicie de novo.")
    return r.json()["expira"]


async def apagar(sessao: str) -> None:
    await _pedir("DELETE", f"/sessoes/{sessao}")


async def situacao() -> dict | None:
    try:
        r = await cliente.get("/saude", timeout=4)
        return r.json() if r.status_code == 200 else None
    except httpx.HTTPError:
        return None


def endereco_terminal(sessao: str) -> str:
    return f"{config.EXECUTOR_URL.replace('http', 'ws', 1)}/sessoes/{sessao}/terminal"
