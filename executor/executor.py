"""Cria, vigia e apaga os ambientes dos alunos.

É o único serviço com acesso ao Docker. Não é publicado: só a API o alcança, e com token.
"""

import asyncio
import contextlib
import hmac
import json
import logging
import os
import re
import time
import uuid

import aiodocker
from aiohttp import WSMsgType, web

log = logging.getLogger("executor")

TOKEN = os.environ.get("EXECUTOR_TOKEN", "")
IMAGEM = os.environ.get("LAB_IMAGEM", "mylabs-laboratorio")
RUNTIME = os.environ.get("LAB_RUNTIME", "")
MAX_SESSOES = int(os.environ.get("LAB_MAX_SESSOES", "5"))
MEMORIA_MB = int(os.environ.get("LAB_MEMORIA_MB", "128"))
CPUS = float(os.environ.get("LAB_CPUS", "0.5"))
MAX_MINUTOS = 180
MAX_SAIDA = 20_000
ROTULO = "br.com.mylabs.sessao"
ID_VALIDO = re.compile(r"^[0-9a-f]{32}$")

RUIM = (ValueError, KeyError, TypeError, aiodocker.DockerError)

# O roteiro chega por variável de ambiente, e não por argumento, para não aparecer no `ps` do aluno.
RODAR = ["bash", "-c", 'r=$ROTEIRO; unset ROTEIRO; eval "$r"']


def configuracao(expira: int) -> dict:
    """Contêiner descartável: sem rede, sem escrita em disco e com o mínimo de privilégio."""
    host = {
        "NetworkMode": "none",
        "ReadonlyRootfs": True,
        "Tmpfs": {
            "/opt/lab": "rw,exec,nosuid,nodev,size=8m,mode=0755",
            "/home/aluno": "rw,exec,nosuid,nodev,size=48m,uid=1000,gid=1000,mode=0755",
            "/tmp": "rw,exec,nosuid,nodev,size=16m,mode=1777",
            "/srv": "rw,exec,nosuid,nodev,size=16m,mode=0755",
        },
        "Memory": MEMORIA_MB * 1024 * 1024,
        "MemorySwap": MEMORIA_MB * 1024 * 1024,
        "NanoCpus": int(CPUS * 1e9),
        "PidsLimit": 100,
        "CapDrop": ["ALL"],
        # Só o root das verificações usa; o aluno não tem como obtê-las.
        "CapAdd": ["CHOWN", "DAC_OVERRIDE", "FOWNER", "KILL", "SETGID", "SETUID"],
        "SecurityOpt": ["no-new-privileges:true"],
        "Ulimits": [{"Name": "nofile", "Soft": 1024, "Hard": 1024}],
        "LogConfig": {"Type": "none", "Config": {}},
        "Init": True,
    }
    if RUNTIME:
        host["Runtime"] = RUNTIME
    return {
        "Image": IMAGEM,
        "Hostname": "lab",
        "User": "0:0",
        "Labels": {ROTULO: "1", f"{ROTULO}.expira": str(expira)},
        "HostConfig": host,
    }


class Executor:
    def __init__(self) -> None:
        self.docker = aiodocker.Docker()
        self.expira: dict[str, int] = {}
        self.trava = asyncio.Lock()

    def nome(self, sessao: str) -> str:
        return f"lab-{sessao}"

    async def recuperar(self) -> None:
        """Depois de um reinício, reassume os ambientes que já existiam."""
        filtro = json.dumps({"label": [ROTULO]})
        for c in await self.docker.containers.list(all=True, filters=filtro):
            nome = c["Names"][0].lstrip("/")
            expira = int(c["Labels"].get(f"{ROTULO}.expira", 0))
            self.expira[nome.removeprefix("lab-")] = expira

    async def criar(self, preparar: str, minutos: int) -> dict:
        async with self.trava:
            if len(self.expira) >= MAX_SESSOES:
                raise web.HTTPTooManyRequests(text="lotado")
            sessao = uuid.uuid4().hex
            expira = int(time.time()) + min(minutos, MAX_MINUTOS) * 60
            self.expira[sessao] = expira
        try:
            c = await self.docker.containers.create(configuracao(expira), name=self.nome(sessao))
            await c.start()
            casa = "cp -r /etc/skel/. /home/aluno/ && chown -R aluno:aluno /home/aluno\n"
            codigo, saida = await self.executar(sessao, casa + preparar, 40)
            if codigo != 0:
                raise RuntimeError(f"preparação terminou com {codigo}: {saida[-500:]}")
        except BaseException:
            await self.apagar(sessao)
            raise
        return {"id": sessao, "expira": expira}

    async def executar(self, sessao: str, roteiro: str, prazo: int = 20) -> tuple[int, str]:
        c = self.docker.containers.container(self.nome(sessao))
        ex = await c.exec(
            ["timeout", "-k", "2", str(prazo), *RODAR],
            user="0:0",
            environment={"ROTEIRO": roteiro},
            workdir="/home/aluno",
        )
        saida = b""
        async with asyncio.timeout(prazo + 10):
            async with ex.start(detach=False) as fluxo:
                while (m := await fluxo.read_out()) is not None:
                    if len(saida) < MAX_SAIDA:
                        saida += m.data
        # O código de saída pode demorar um instante depois do fim do fluxo.
        for _ in range(20):
            info = await ex.inspect()
            if not info["Running"]:
                return info["ExitCode"], saida[:MAX_SAIDA].decode(errors="replace")
            await asyncio.sleep(0.05)
        return 124, saida[:MAX_SAIDA].decode(errors="replace")

    async def apagar(self, sessao: str) -> None:
        with contextlib.suppress(aiodocker.DockerError):
            await self.docker.containers.container(self.nome(sessao)).delete(force=True, v=True)
        self.expira.pop(sessao, None)

    async def faxina(self) -> None:
        while True:
            for sessao, expira in list(self.expira.items()):
                if expira < time.time():
                    log.info("sessão %s expirou", sessao[:8])
                    await self.apagar(sessao)
            await asyncio.sleep(10)


EXECUTOR = web.AppKey("executor", Executor)


@web.middleware
async def autenticar(pedido: web.Request, handler):
    if pedido.path != "/saude":
        recebido = pedido.headers.get("Authorization", "")
        if not hmac.compare_digest(recebido.encode(), f"Bearer {TOKEN}".encode()):
            raise web.HTTPUnauthorized()
    return await handler(pedido)


def sessao_do(pedido: web.Request) -> str:
    sessao = pedido.match_info["id"]
    if not ID_VALIDO.match(sessao) or sessao not in pedido.app[EXECUTOR].expira:
        raise web.HTTPNotFound()
    return sessao


async def saude(pedido: web.Request):
    ex = pedido.app[EXECUTOR]
    await ex.docker.version()
    return web.json_response({"ok": True, "sessoes": len(ex.expira), "maximo": MAX_SESSOES})


async def criar(pedido: web.Request):
    corpo = await pedido.json()
    try:
        r = await pedido.app[EXECUTOR].criar(corpo["preparar"], int(corpo["minutos"]))
    except web.HTTPException:
        raise
    except Exception:
        log.exception("não consegui criar o ambiente")
        raise web.HTTPBadGateway(text="falha ao criar") from None
    return web.json_response(r)


async def executar(pedido: web.Request):
    sessao = sessao_do(pedido)
    corpo = await pedido.json()
    try:
        codigo, saida = await pedido.app[EXECUTOR].executar(sessao, corpo["roteiro"])
    except TimeoutError:
        codigo, saida = 124, ""
    return web.json_response({"codigo": codigo, "saida": saida})


async def renovar(pedido: web.Request):
    sessao = sessao_do(pedido)
    corpo = await pedido.json()
    # O rótulo do contêiner guarda o prazo original; se o executor reiniciar, vale o menor.
    expira = min(int(corpo["expira"]), int(time.time()) + MAX_MINUTOS * 60)
    pedido.app[EXECUTOR].expira[sessao] = expira
    return web.json_response({"expira": expira})


async def apagar(pedido: web.Request):
    await pedido.app[EXECUTOR].apagar(sessao_do(pedido))
    return web.Response(status=204)


async def terminal(pedido: web.Request):
    """Ponte entre o navegador e o tmux do ambiente. Binário é teclado; texto é redimensionar."""
    sessao = sessao_do(pedido)
    ex = pedido.app[EXECUTOR]
    ws = web.WebSocketResponse(heartbeat=25, max_msg_size=64 * 1024)
    await ws.prepare(pedido)
    c = ex.docker.containers.container(ex.nome(sessao))
    processo = await c.exec(
        ["tmux", "new-session", "-A", "-D", "-s", "lab"],
        stdin=True,
        tty=True,
        user="1000:1000",
        environment={"HOME": "/home/aluno", "TERM": "xterm-256color", "USER": "aluno"},
        workdir="/home/aluno",
    )
    async with processo.start(detach=False) as fluxo:

        async def saida():
            while (m := await fluxo.read_out()) is not None:
                await ws.send_bytes(m.data)
            await ws.close()

        leitor = asyncio.create_task(saida())
        try:
            async for m in ws:
                if m.type == WSMsgType.BINARY:
                    await fluxo.write_in(m.data)
                elif m.type == WSMsgType.TEXT:
                    with contextlib.suppress(
                        ValueError, KeyError, TypeError, aiodocker.DockerError
                    ):
                        t = json.loads(m.data)
                        await processo.resize(
                            h=max(2, min(int(t["linhas"]), 300)),
                            w=max(10, min(int(t["colunas"]), 500)),
                        )
        finally:
            leitor.cancel()
            with contextlib.suppress(asyncio.CancelledError, ConnectionError):
                await leitor
    return ws


async def ciclo(app: web.Application):
    ex = app[EXECUTOR] = Executor()
    await ex.recuperar()
    tarefa = asyncio.create_task(ex.faxina())
    yield
    tarefa.cancel()
    await ex.docker.close()


def montar() -> web.Application:
    if len(TOKEN) < 32:
        raise SystemExit("EXECUTOR_TOKEN precisa ter ao menos 32 caracteres (openssl rand -hex 32)")
    app = web.Application(middlewares=[autenticar], client_max_size=512 * 1024)
    app.cleanup_ctx.append(ciclo)
    app.add_routes(
        [
            web.get("/saude", saude),
            web.post("/sessoes", criar),
            web.post("/sessoes/{id}/executar", executar),
            web.post("/sessoes/{id}/renovar", renovar),
            web.get("/sessoes/{id}/terminal", terminal),
            web.delete("/sessoes/{id}", apagar),
        ]
    )
    return app


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    web.run_app(montar(), port=9000, access_log=None)
