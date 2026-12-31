from datetime import date

import pytest
from app import config, jogo, main, social
from app.banco import gravar, um

LAB = "/api/cursos/linux-na-pratica/aulas/organize-o-servidor"
LEITURA = "/api/cursos/linux-na-pratica/aulas/arquivos-e-caminhos/concluir"


def eu(c):
    return c.get("/api/eu").json()


def test_pontos_entram_uma_vez_so(ana):
    assert ana.post(LEITURA).json()["pontos"] == 10
    assert ana.post(LEITURA).json()["pontos"] == 0
    assert eu(ana)["jogo"]["pontos"] == 10


def test_lab_pontua_por_tarefa_e_solucao_vale_menos(ana):
    assert "solucao" not in ana.get(LAB).json()["tarefas"][0]
    ana.post(f"{LAB}/lab")
    assert "mkdir" in ana.post(f"{LAB}/solucao/0").json()["solucao"]
    assert ana.post(f"{LAB}/solucao/99").status_code == 404
    ana.estado["codigos"] = [0, 0, 1, 1]
    assert ana.post("/api/lab/verificar").json()["ganho"]["pontos"] == 5 + 20
    r = ana.post("/api/lab/verificar").json()
    assert r["concluido"] and r["ganho"]["pontos"] == 40
    assert [m["chave"] for m in r["ganho"]["medalhas"]] == ["primeiro-lab"]
    assert ana.post("/api/lab/verificar").json()["ganho"] == {
        "pontos": 0,
        "medalhas": [],
        "nivel": None,
    }


def test_niveis():
    assert jogo.nivel(0) == {"numero": 1, "nome": "Curioso", "base": 0, "proximo": 100}
    assert jogo.nivel(100)["nome"] == "Aprendiz"
    assert jogo.nivel(10**6)["proximo"] is None


def test_sequencia(ana):
    uid = um("SELECT id FROM usuarios")["id"]
    for d in ("2026-01-05", "2026-01-06", "2026-01-07", "2026-01-03"):
        gravar("INSERT INTO pontos VALUES (?,?,?,?)", uid, d, 10, d)
    assert jogo.sequencia(uid, date(2026, 1, 7)) == 3
    assert jogo.sequencia(uid, date(2026, 1, 8)) == 3  # hoje ainda dá tempo
    assert jogo.sequencia(uid, date(2026, 1, 9)) == 0


def test_curso_e_trilha_completos_dao_bonus(ana):
    uid = um("SELECT id FROM usuarios")["id"]
    for c in main.TRILHAS["ciberseguranca-e-cloud"].cursos:
        for a in main.CURSOS[c].aulas:
            main.concluir(uid, c, a)
    ganhas = {m["chave"] for m in eu(ana)["jogo"]["medalhas"] if m["quando"]}
    assert {"primeiro-curso", "tres-cursos", "primeira-trilha"} <= ganhas


def test_quem_ja_estudava_recebe_os_pontos(ana):
    uid = um("SELECT id FROM usuarios")["id"]
    sql = "INSERT INTO progresso (usuario, curso, aula) VALUES (?, 'linux-na-pratica', ?)"
    gravar(sql, uid, "arquivos-e-caminhos")
    gravar(sql, uid, "organize-o-servidor")
    for _ in range(2):
        jogo.recuperar(main.CURSOS)
        assert jogo.total(uid) == 10 + 80


def test_ranking_e_perfil_respeitam_quem_se_esconde(ana):
    ana.post(LEITURA)
    assert ana.get("/api/ranking/semana").json()[0]["nome"] == "ana"
    ana.patch("/api/eu", json={"nome": "ana", "visivel": False})
    assert ana.get("/api/ranking/geral").json() == []
    assert ana.get("/api/membros/ana").status_code == 200
    ana.cookies.clear()
    assert ana.get("/api/membros/ana").status_code == 404
    assert ana.get("/api/ranking/ontem").status_code == 404


# ---------- redes sociais


@pytest.fixture
def google(cliente, monkeypatch):
    monkeypatch.setenv("GOOGLE_ID", "id-de-teste")
    monkeypatch.setenv("GOOGLE_SEGREDO", "segredo-de-teste")
    cliente.conta = "1001"

    async def concluir(rede, codigo, estado, retorno):
        return cliente.conta, social._pendentes.pop(estado)[3]

    monkeypatch.setattr(social, "concluir", concluir)
    return cliente


def entrar(c, estado=None):
    destino = c.post("/api/redes/google").json()["endereco"]
    assert destino.startswith("https://accounts.google.com/") and "S256" in destino
    estado = estado or c.cookies["mylabs_estado"]
    url = f"/api/redes/google/retorno?code=x&state={estado}"
    return c.get(url, follow_redirects=False).headers["location"]


def test_rede_sem_credencial_nao_aparece(cliente):
    assert cliente.get("/api/config").json()["redes"] == []
    assert cliente.post("/api/redes/google").status_code == 404


def test_entrar_com_google_cria_uma_conta_e_depois_reusa(google):
    assert entrar(google) == "/conta?nova=1"
    primeiro = eu(google)
    assert not primeiro["tem_senha"] and primeiro["redes"] == ["google"]
    google.post("/api/sair")
    assert entrar(google) == "/"
    assert eu(google)["nome"] == primeiro["nome"]


def test_conta_social_nao_entra_por_senha_e_nao_se_tranca_fora(google):
    entrar(google)
    nome = eu(google)["nome"]
    r = google.post("/api/entrar", json={"nome": nome, "senha": ""})
    assert r.status_code == 401
    assert google.delete("/api/redes/google").status_code == 409
    assert google.post("/api/senha", json={"nova": "senha-bem-longa"}).status_code == 204
    assert google.delete("/api/redes/google").status_code == 204


def test_ligar_rede_a_conta_existente(google):
    conta = {"nome": "ana", "senha": "senha-bem-longa"}
    google.post("/api/cadastro", json=conta)
    assert entrar(google) == "/conta?ligada=1"
    assert eu(google)["nome"] == "ana" and eu(google)["redes"] == ["google"]
    google.post("/api/sair")
    google.post("/api/cadastro", json=conta | {"nome": "bia"})
    assert entrar(google) == "/conta?falha=ocupada"


def test_estado_de_outra_pessoa_e_recusado(google):
    assert entrar(google, estado="forjado") == "/entrar?falha=cancelado"
    assert google.get("/api/eu").status_code == 401


def test_rede_respeita_cadastro_fechado(google, monkeypatch):
    monkeypatch.setattr(config, "CADASTRO", "fechado")
    assert entrar(google) == "/entrar?falha=fechado"
