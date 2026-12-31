import asyncio
import hmac
import secrets
import sqlite3
import time
from contextlib import asynccontextmanager
from typing import Annotated

import websockets
from fastapi import Depends, FastAPI, HTTPException, Request, Response, WebSocket
from fastapi.responses import JSONResponse, RedirectResponse
from pydantic import BaseModel, Field

from . import banco, config, conteudo, executor, jogo, roteiros, seguranca, social
from .banco import gravar, todos, um
from .seguranca import COOKIE, Limite, usuario_atual

CURSOS = conteudo.carregar(config.CONTEUDO)
TRILHAS = conteudo.carregar_trilhas(config.CONTEUDO, CURSOS)
Usuario = Annotated[sqlite3.Row, Depends(usuario_atual)]

limite_ip = Limite(100, 300)
limite_conta = Limite(10, 300)
limite_cadastro = Limite(40, 3600)
limite_lab = Limite(12, 600)
limite_verificar = Limite(40, 60)
trava_lab: dict[int, asyncio.Lock] = {}


@asynccontextmanager
async def ciclo(_):
    banco.abrir()
    jogo.recuperar(CURSOS)
    yield
    await executor.cliente.aclose()
    banco.fechar()


app = FastAPI(title="MyLabs", lifespan=ciclo, docs_url=None, redoc_url=None, openapi_url=None)


@app.middleware("http")
async def proteger(pedido: Request, seguir):
    if pedido.method not in ("GET", "HEAD") and not seguranca.mesma_origem(pedido.headers):
        return JSONResponse({"detail": "Pedido de outra origem recusado."}, 403)
    resposta = await seguir(pedido)
    resposta.headers["Cache-Control"] = "no-store"
    return resposta


# ---------- conta


class Entrada(BaseModel):
    nome: str = Field(max_length=30)
    senha: str = Field(max_length=200)


class Cadastro(Entrada):
    convite: str = Field("", max_length=200)


class TrocaSenha(BaseModel):
    atual: str = Field("", max_length=200)
    nova: str = Field(max_length=200)


def ip(pedido: Request) -> str:
    return pedido.client.host if pedido.client else "?"


def senha_boa(senha: str) -> None:
    if len(senha) < 10:
        raise HTTPException(422, "A senha precisa ter ao menos 10 caracteres.")


def dar_cookie(resposta: Response, usuario: int) -> None:
    resposta.set_cookie(
        COOKIE,
        seguranca.abrir_login(usuario),
        max_age=config.DIAS_LOGIN * 86400,
        httponly=True,
        secure=config.COOKIE_SEGURO,
        samesite="lax",
    )


@app.get("/api/saude")
def saude():
    um("SELECT 1")
    return {"ok": True}


@app.get("/api/config")
def configuracao():
    return {"cadastro": config.CADASTRO, "redes": social.ativos()}


@app.post("/api/cadastro", status_code=201)
def cadastrar(dados: Cadastro, pedido: Request, resposta: Response):
    if config.CADASTRO == "fechado":
        raise HTTPException(403, "O cadastro está fechado no momento.")
    limite_cadastro.usar(ip(pedido))
    if config.CADASTRO == "convite" and not hmac.compare_digest(
        dados.convite.strip().encode(), config.CODIGO_CONVITE.encode()
    ):
        raise HTTPException(403, "Código de convite inválido.")
    nome_bom(dados.nome)
    senha_boa(dados.senha)
    try:
        gravar(
            "INSERT INTO usuarios (nome, senha) VALUES (?,?)",
            dados.nome,
            seguranca.embaralhar(dados.senha),
        )
    except sqlite3.IntegrityError:
        raise HTTPException(409, "Esse nome de usuário já existe.") from None
    dar_cookie(resposta, um("SELECT id FROM usuarios WHERE nome = ?", dados.nome)["id"])
    return {"nome": dados.nome}


@app.post("/api/entrar")
def entrar(dados: Entrada, pedido: Request, resposta: Response):
    limite_ip.usar(ip(pedido))
    limite_conta.usar(f"{ip(pedido)}|{dados.nome.lower()}")
    u = um("SELECT * FROM usuarios WHERE nome = ?", dados.nome)
    certa = seguranca.confere(dados.senha, u["senha"] if u else seguranca.SENHA_FALSA)
    if not u or not certa:
        raise HTTPException(401, "Usuário ou senha incorretos.")
    dar_cookie(resposta, u["id"])
    return {"nome": u["nome"]}


@app.post("/api/sair", status_code=204)
def sair(pedido: Request, resposta: Response):
    if token := pedido.cookies.get(COOKIE):
        seguranca.fechar_login(token)
    resposta.delete_cookie(COOKIE)


@app.get("/api/eu")
def eu(u: Usuario):
    feitas = todos("SELECT curso, aula FROM progresso WHERE usuario = ?", u["id"])
    certificados = todos("SELECT curso, codigo FROM certificados WHERE usuario = ?", u["id"])
    return {
        "nome": u["nome"],
        "admin": bool(u["admin"]),
        "feitas": [f"{f['curso']}/{f['aula']}" for f in feitas],
        "certificados": {c["curso"]: c["codigo"] for c in certificados},
        "visivel": bool(u["visivel"]),
        "tem_senha": bool(u["senha"]),
        "redes": [
            r["provedor"]
            for r in todos("SELECT provedor FROM identidades WHERE usuario = ?", u["id"])
        ],
        "jogo": jogo.resumo(u["id"]),
    }


class Perfil(BaseModel):
    nome: str = Field(max_length=30)
    visivel: bool


def nome_bom(nome: str) -> None:
    if not seguranca.NOME.match(nome):
        raise HTTPException(422, "Use de 3 a 30 letras, números, ponto, hífen ou sublinhado.")


@app.patch("/api/eu", status_code=204)
def mudar_perfil(dados: Perfil, u: Usuario):
    nome_bom(dados.nome)
    sql = "UPDATE usuarios SET nome = ?, visivel = ? WHERE id = ?"
    try:
        gravar(sql, dados.nome, dados.visivel, u["id"])
    except sqlite3.IntegrityError:
        raise HTTPException(409, "Esse nome de usuário já existe.") from None


@app.post("/api/senha", status_code=204)
def trocar_senha(dados: TrocaSenha, u: Usuario, resposta: Response):
    limite_conta.usar(f"senha|{u['id']}")
    if u["senha"] and not seguranca.confere(dados.atual, u["senha"]):
        raise HTTPException(403, "A senha atual está incorreta.")
    senha_boa(dados.nova)
    nova = seguranca.embaralhar(dados.nova)
    gravar("UPDATE usuarios SET senha = ? WHERE id = ?", nova, u["id"])
    gravar("DELETE FROM logins WHERE usuario = ?", u["id"])
    dar_cookie(resposta, u["id"])


@app.delete("/api/eu", status_code=204)
async def apagar_conta(u: Usuario, resposta: Response):
    if lab := lab_de(u["id"]):
        await executor.apagar(lab["sessao"])
    gravar("DELETE FROM usuarios WHERE id = ?", u["id"])
    resposta.delete_cookie(COOKIE)


# ---------- entrar com rede social

COOKIE_ESTADO = "mylabs_estado"


def achar_rede(rede: str) -> None:
    if rede not in {r["chave"] for r in social.ativos()}:
        raise HTTPException(404, "Essa forma de entrar não está disponível.")


def retorno_da(rede: str, pedido: Request) -> str:
    esquema = "https" if config.COOKIE_SEGURO else "http"
    return f"{esquema}://{pedido.headers['host']}/api/redes/{rede}/retorno"


@app.post("/api/redes/{rede}")
def comecar_rede(rede: str, pedido: Request, resposta: Response):
    """POST com origem conferida: outro site não consegue iniciar a ligação por conta da pessoa."""
    achar_rede(rede)
    limite_ip.usar(ip(pedido))
    u = seguranca.usuario_do_token(pedido.cookies.get(COOKIE))
    try:
        endereco, estado = social.comecar(rede, retorno_da(rede, pedido), u["id"] if u else None)
    except social.Recusado as e:
        raise HTTPException(503, str(e)) from e
    resposta.set_cookie(
        COOKIE_ESTADO,
        estado,
        max_age=social.VALIDADE,
        httponly=True,
        secure=config.COOKIE_SEGURO,
        samesite="lax",
        path="/api/redes",
    )
    return {"endereco": endereco}


@app.get("/api/redes/{rede}/retorno")
async def voltar_da_rede(rede: str, pedido: Request, code: str = "", state: str = ""):
    achar_rede(rede)

    def ir(destino: str) -> RedirectResponse:
        r = RedirectResponse(destino, 303)
        r.delete_cookie(COOKIE_ESTADO, path="/api/redes")
        return r

    esperado = pedido.cookies.get(COOKIE_ESTADO, "")
    if not code or not state or not hmac.compare_digest(state.encode(), esperado.encode()):
        return ir("/entrar?falha=cancelado")
    try:
        conta, dono = await social.concluir(rede, code, state, retorno_da(rede, pedido))
    except social.Recusado:
        return ir("/entrar?falha=rede")

    ligada = um("SELECT usuario FROM identidades WHERE provedor = ? AND conta = ?", rede, conta)
    if dono is not None:
        if ligada and ligada["usuario"] != dono:
            return ir("/conta?falha=ocupada")
        gravar("INSERT OR IGNORE INTO identidades VALUES (?,?,?)", rede, conta, dono)
        return ir("/conta?ligada=1")
    destino = "/"
    if ligada:
        usuario = ligada["usuario"]
    else:
        if config.CADASTRO != "aberto":
            return ir("/entrar?falha=fechado")
        with banco.banco() as b:
            nome = f"membro-{secrets.token_hex(4)}"
            sql = "INSERT INTO usuarios (nome, senha) VALUES (?, '')"
            usuario = b.execute(sql, (nome,)).lastrowid
            b.execute("INSERT INTO identidades VALUES (?,?,?)", (rede, conta, usuario))
        destino = "/conta?nova=1"
    r = ir(destino)
    dar_cookie(r, usuario)
    return r


@app.delete("/api/redes/{rede}", status_code=204)
def desligar_rede(rede: str, u: Usuario):
    outras = um(
        "SELECT COUNT(*) n FROM identidades WHERE usuario = ? AND provedor != ?", u["id"], rede
    )["n"]
    if not u["senha"] and not outras:
        raise HTTPException(409, "Crie uma senha antes, para não perder o acesso à conta.")
    gravar("DELETE FROM identidades WHERE usuario = ? AND provedor = ?", u["id"], rede)


# ---------- cursos e trilhas


def achar_curso(curso: str) -> conteudo.Curso:
    if curso not in CURSOS:
        raise HTTPException(404, "Curso não encontrado.")
    return CURSOS[curso]


def achar_aula(curso: str, aula: str, tipo: str | None = None) -> conteudo.Aula:
    a = achar_curso(curso).aulas.get(aula)
    if not a or (tipo and a.tipo != tipo):
        raise HTTPException(404, "Aula não encontrada.")
    return a


def concluir(usuario: int, curso: str, aula: str, antes: int | None = None) -> dict:
    """Registra a aula e devolve o que a pessoa ganhou com ela."""
    antes = jogo.total(usuario) if antes is None else antes
    gravar(
        "INSERT OR IGNORE INTO progresso (usuario, curso, aula) VALUES (?,?,?)",
        usuario,
        curso,
        aula,
    )
    a = CURSOS[curso].aulas[aula]
    if a.tipo != "lab":  # no lab, os pontos já entraram tarefa por tarefa
        jogo.creditar(usuario, f"aula:{curso}/{aula}", jogo.VALOR[a.tipo])
    return ganhos(usuario, antes)


def ganhos(usuario: int, antes: int) -> dict:
    medalhas = jogo.premiar(usuario, CURSOS, TRILHAS)
    depois = jogo.total(usuario)
    subiu = jogo.nivel(depois)["numero"] > jogo.nivel(antes)["numero"]
    return {
        "pontos": depois - antes,
        "medalhas": medalhas,
        "nivel": jogo.nivel(depois)["nome"] if subiu else None,
    }


@app.get("/api/cursos")
def listar_cursos():
    return [c.publico() for c in CURSOS.values()]


@app.get("/api/cursos/{curso}/aulas/{aula}")
def ver_aula(curso: str, aula: str):
    return achar_aula(curso, aula).publica()


@app.get("/api/trilhas")
def listar_trilhas():
    return [vars(t) for t in TRILHAS.values()]


@app.post("/api/cursos/{curso}/aulas/{aula}/concluir")
def concluir_leitura(curso: str, aula: str, u: Usuario):
    if achar_aula(curso, aula).tipo not in ("leitura", "video"):
        raise HTTPException(404, "Aula não encontrada.")
    return concluir(u["id"], curso, aula)


class Respostas(BaseModel):
    respostas: list[int] = Field(max_length=100)


@app.post("/api/cursos/{curso}/aulas/{aula}/quiz")
def corrigir(curso: str, aula: str, dados: Respostas, u: Usuario):
    perguntas = achar_aula(curso, aula, "quiz").perguntas
    if len(dados.respostas) != len(perguntas):
        raise HTTPException(422, "Responda todas as perguntas.")
    pares = list(zip(perguntas, dados.respostas, strict=True))
    acertos = sum(p["certa"] == r for p, r in pares)
    aprovado = acertos / len(perguntas) >= 0.7
    ganho = concluir(u["id"], curso, aula) if aprovado else None
    return {
        "ganho": ganho,
        "acertos": acertos,
        "total": len(perguntas),
        "aprovado": aprovado,
        "correcao": [
            {"acertou": p["certa"] == r, "explicacao": p["explicacao"] if aprovado else None}
            for p, r in pares
        ],
    }


# ---------- certificados


@app.post("/api/cursos/{curso}/certificado")
def emitir(curso: str, u: Usuario):
    aulas = set(achar_curso(curso).aulas)
    feitas = todos("SELECT aula FROM progresso WHERE usuario = ? AND curso = ?", u["id"], curso)
    if aulas - {f["aula"] for f in feitas}:
        raise HTTPException(409, "Conclua todas as aulas do curso para emitir o certificado.")
    gravar(
        "INSERT OR IGNORE INTO certificados (codigo, usuario, curso) VALUES (?,?,?)",
        secrets.token_hex(8),
        u["id"],
        curso,
    )
    c = um("SELECT codigo FROM certificados WHERE usuario = ? AND curso = ?", u["id"], curso)
    return {"codigo": c["codigo"]}


@app.get("/api/certificados/{codigo}")
def conferir_certificado(codigo: str):
    c = um(
        "SELECT c.*, u.nome FROM certificados c JOIN usuarios u ON u.id = c.usuario"
        " WHERE codigo = ?",
        codigo,
    )
    if not c:
        raise HTTPException(404, "Certificado não encontrado.")
    curso = CURSOS.get(c["curso"])
    return {
        "codigo": codigo,
        "nome": c["nome"],
        "curso": curso.titulo if curso else c["curso"],
        "minutos": curso.publico()["minutos"] if curso else None,
        "quando": c["quando"][:10],
    }


# ---------- laboratórios


def lab_de(usuario: int):
    return um("SELECT * FROM labs WHERE usuario = ? AND expira > ?", usuario, int(time.time()))


def lab_ou_410(usuario: int):
    lab = lab_de(usuario)
    if not lab:
        raise HTTPException(410, "Este laboratório terminou. Inicie de novo.")
    return lab


def mostrar(lab) -> dict:
    return {
        "curso": lab["curso"],
        "aula": lab["aula"],
        "restam": max(0, lab["expira"] - int(time.time())),
        "pode_renovar": lab["expira"] < lab["inicio"] + config.MAX_MINUTOS_LAB * 60,
    }


@app.get("/api/lab")
def ver_lab(u: Usuario):
    lab = lab_de(u["id"])
    return mostrar(lab) if lab else None


@app.post("/api/cursos/{curso}/aulas/{aula}/lab")
async def iniciar_lab(curso: str, aula: str, u: Usuario):
    a = achar_aula(curso, aula, "lab")
    limite_lab.usar(str(u["id"]))
    async with trava_lab.setdefault(u["id"], asyncio.Lock()):
        if antigo := lab_de(u["id"]):
            await executor.apagar(antigo["sessao"])
            gravar("DELETE FROM labs WHERE usuario = ?", u["id"])
        s = await executor.criar(a.preparar, min(a.minutos * 2, config.MAX_MINUTOS_LAB))
        gravar(
            "INSERT OR REPLACE INTO labs VALUES (?,?,?,?,?,?)",
            u["id"],
            s["id"],
            curso,
            aula,
            int(time.time()),
            s["expira"],
        )
    return mostrar(lab_ou_410(u["id"]))


@app.post("/api/lab/verificar")
async def verificar(u: Usuario):
    limite_verificar.usar(str(u["id"]))
    lab = lab_ou_410(u["id"])
    tarefas = achar_aula(lab["curso"], lab["aula"], "lab").tarefas
    codigos = [await executor.executar(lab["sessao"], roteiros.verificacao(t)) for t in tarefas]
    certas = [c == 0 for c in codigos]
    antes, chave = jogo.total(u["id"]), f"{lab['curso']}/{lab['aula']}"
    vistas = solucoes_vistas(u["id"], lab["curso"], lab["aula"])
    for i, certa in enumerate(certas):
        if certa:
            valor = jogo.POR_TAREFA_COM_SOLUCAO if i in vistas else jogo.POR_TAREFA
            jogo.creditar(u["id"], f"tarefa:{chave}/{i}", valor)
    if all(certas):
        ganho = concluir(u["id"], lab["curso"], lab["aula"], antes)
    else:
        ganho = ganhos(u["id"], antes)
    return {"tarefas": certas, "concluido": all(certas), "ganho": ganho}


def solucoes_vistas(usuario: int, curso: str, aula: str) -> set[int]:
    sql = "SELECT tarefa FROM solucoes WHERE usuario = ? AND curso = ? AND aula = ?"
    return {s["tarefa"] for s in todos(sql, usuario, curso, aula)}


@app.post("/api/cursos/{curso}/aulas/{aula}/solucao/{tarefa}")
def ver_solucao(curso: str, aula: str, tarefa: int, u: Usuario):
    tarefas = achar_aula(curso, aula, "lab").tarefas
    if not 0 <= tarefa < len(tarefas):
        raise HTTPException(404, "Tarefa não encontrada.")
    gravar("INSERT OR IGNORE INTO solucoes VALUES (?,?,?,?)", u["id"], curso, aula, tarefa)
    return {"solucao": tarefas[tarefa]["solucao"].strip()}


# ---------- comunidade


@app.get("/api/ranking/{periodo}")
def ver_ranking(periodo: str):
    if periodo not in ("semana", "mes", "geral"):
        raise HTTPException(404, "Período não encontrado.")
    return jogo.ranking(periodo)


@app.get("/api/membros/{nome}")
def ver_membro(nome: str, pedido: Request):
    m = um("SELECT * FROM usuarios WHERE nome = ?", nome)
    eu_mesmo = seguranca.usuario_do_token(pedido.cookies.get(COOKIE))
    if not m or not (m["visivel"] or (eu_mesmo and eu_mesmo["id"] == m["id"])):
        raise HTTPException(404, "Perfil não encontrado.")
    prontos = jogo.concluidos(m["id"], CURSOS)
    return {
        "nome": m["nome"],
        "desde": m["criado"][:10],
        "cursos": [c.titulo for c in CURSOS.values() if c.slug in prontos],
        "atividade": jogo.atividade(m["id"]),
        **jogo.resumo(m["id"]),
    }


@app.post("/api/lab/renovar")
async def renovar(u: Usuario):
    lab = lab_ou_410(u["id"])
    teto = lab["inicio"] + config.MAX_MINUTOS_LAB * 60
    expira = await executor.renovar(lab["sessao"], min(lab["expira"] + 30 * 60, teto))
    gravar("UPDATE labs SET expira = ? WHERE usuario = ?", expira, u["id"])
    return mostrar(lab_ou_410(u["id"]))


@app.delete("/api/lab", status_code=204)
async def encerrar(u: Usuario):
    if lab := lab_de(u["id"]):
        await executor.apagar(lab["sessao"])
        gravar("DELETE FROM labs WHERE usuario = ?", u["id"])


@app.websocket("/api/lab/terminal")
async def terminal(ws: WebSocket):
    u = await asyncio.to_thread(seguranca.usuario_do_token, ws.cookies.get(COOKIE))
    lab = lab_de(u["id"]) if u else None
    if not lab or not seguranca.mesma_origem(ws.headers):
        await ws.close(4401)
        return
    try:
        destino = await websockets.connect(
            executor.endereco_terminal(lab["sessao"]),
            additional_headers=executor.CABECALHO,
            max_size=2**20,
            proxy=None,
        )
    except (OSError, websockets.WebSocketException):
        await ws.close(4410)
        return
    await ws.accept()

    async def ida():
        while True:
            m = await ws.receive()
            if m["type"] == "websocket.disconnect":
                return
            dado = m.get("bytes") if m.get("bytes") is not None else m.get("text")
            if dado is not None and len(dado) <= 32_768:
                await destino.send(dado)

    async def volta():
        async for m in destino:
            await ws.send_bytes(m if isinstance(m, bytes) else m.encode())

    async with destino:
        lados = [asyncio.create_task(ida()), asyncio.create_task(volta())]
        _, pendentes = await asyncio.wait(lados, return_when=asyncio.FIRST_COMPLETED)
        for t in pendentes:
            t.cancel()
        await asyncio.gather(*lados, return_exceptions=True)
    try:
        await ws.close()
    except RuntimeError:
        pass  # o navegador já tinha fechado


# ---------- administração


@app.get("/api/admin")
async def painel(u: Usuario):
    if not u["admin"]:
        raise HTTPException(404, "Não encontrado.")
    por_curso = todos(
        "SELECT curso, COUNT(DISTINCT usuario) alunos, COUNT(*) aulas FROM progresso GROUP BY curso"
    )
    recentes = todos(
        "SELECT u.nome, u.criado, (SELECT COUNT(*) FROM progresso p WHERE p.usuario = u.id) aulas"
        " FROM usuarios u ORDER BY u.id DESC LIMIT 50"
    )
    return {
        "usuarios": um("SELECT COUNT(*) n FROM usuarios")["n"],
        "certificados": um("SELECT COUNT(*) n FROM certificados")["n"],
        "executor": await executor.situacao(),
        "cursos": [dict(c) for c in por_curso],
        "recentes": [dict(r) for r in recentes],
    }
