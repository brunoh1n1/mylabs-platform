import pytest
from app import config, main
from app.banco import gravar, um
from starlette.websockets import WebSocketDisconnect

LAB = "/api/cursos/linux-na-pratica/aulas/organize-o-servidor/lab"
QUIZ = "/api/cursos/linux-na-pratica/aulas/revisao/quiz"


def certas():
    return [p["certa"] for p in main.CURSOS["linux-na-pratica"].aulas["revisao"].perguntas]


def test_conta_do_inicio_ao_fim(ana):
    assert ana.get("/api/eu").json()["nome"] == "ana"
    assert ana.post("/api/sair").status_code == 204
    assert ana.get("/api/eu").status_code == 401
    assert ana.post("/api/entrar", json={"nome": "ANA", "senha": "errada"}).status_code == 401
    r = ana.post("/api/entrar", json={"nome": "ANA", "senha": "senha-bem-longa"})
    assert r.status_code == 200
    assert ana.delete("/api/eu").status_code == 204
    assert ana.get("/api/eu").status_code == 401


def test_senha_e_token_nao_ficam_legiveis(ana):
    assert "senha-bem-longa" not in um("SELECT senha FROM usuarios")["senha"]
    assert ana.cookies["mylabs"] != um("SELECT token FROM logins")["token"]


@pytest.mark.parametrize("nome", ["ab", "../x", "a b c", "<b>oi</b>", "x" * 31, "-ana"])
def test_recusa_nome_ruim(cliente, nome):
    r = cliente.post("/api/cadastro", json={"nome": nome, "senha": "senha-bem-longa"})
    assert r.status_code == 422


def test_recusa_senha_curta_e_nome_repetido(ana):
    assert ana.post("/api/cadastro", json={"nome": "bia", "senha": "curta"}).status_code == 422
    r = ana.post("/api/cadastro", json={"nome": "Ana", "senha": "outra-senha-longa"})
    assert r.status_code == 409


def test_cadastro_por_convite_e_fechado(cliente, monkeypatch):
    monkeypatch.setattr(config, "CADASTRO", "convite")
    monkeypatch.setattr(config, "CODIGO_CONVITE", "turma-1")
    conta = {"nome": "bia", "senha": "senha-bem-longa"}
    assert cliente.post("/api/cadastro", json=conta).status_code == 403
    assert cliente.post("/api/cadastro", json=conta | {"convite": "turma-1"}).status_code == 201
    monkeypatch.setattr(config, "CADASTRO", "fechado")
    assert cliente.post("/api/cadastro", json=conta | {"nome": "caio"}).status_code == 403


def test_trocar_senha_derruba_outros_aparelhos(ana):
    antigo = ana.cookies["mylabs"]
    r = ana.post("/api/senha", json={"atual": "senha-bem-longa", "nova": "nova-senha-longa"})
    assert r.status_code == 204
    assert ana.get("/api/eu").status_code == 200
    ana.cookies.clear()
    ana.cookies.set("mylabs", antigo)
    assert ana.get("/api/eu").status_code == 401


def test_barra_forca_bruta(ana):
    tentar = {"nome": "ana", "senha": "errada"}
    codigos = [ana.post("/api/entrar", json=tentar).status_code for _ in range(12)]
    assert codigos[0] == 401 and codigos[-1] == 429


def test_recusa_outra_origem(ana):
    for origem in ("https://outro.example", ""):
        assert ana.post("/api/sair", headers={"origin": origem}).status_code == 403
    assert ana.get("/api/eu").status_code == 200


def test_gabarito_e_verificacao_nao_vazam(cliente):
    aula = cliente.get("/api/cursos/linux-na-pratica/aulas/revisao").json()
    assert set(aula["perguntas"][0]) == {"pergunta", "opcoes"}
    lab = cliente.get("/api/cursos/linux-na-pratica/aulas/organize-o-servidor")
    assert "verificar" not in lab.json()["tarefas"][0] and "preparar" not in lab.json()


def test_quiz_so_conclui_com_70_por_cento(ana):
    ruins = [(c + 1) % 4 for c in certas()]
    r = ana.post(QUIZ, json={"respostas": ruins}).json()
    assert not r["aprovado"] and r["correcao"][0]["explicacao"] is None
    assert ana.get("/api/eu").json()["feitas"] == []
    assert ana.post(QUIZ, json={"respostas": certas()}).json()["aprovado"]
    assert ana.get("/api/eu").json()["feitas"] == ["linux-na-pratica/revisao"]
    assert ana.post(QUIZ, json={"respostas": []}).status_code == 422


def test_lab_e_quiz_nao_concluem_por_atalho(ana):
    for aula in ("organize-o-servidor", "revisao"):
        r = ana.post(f"/api/cursos/linux-na-pratica/aulas/{aula}/concluir")
        assert r.status_code == 404


def test_lab(ana):
    assert ana.get("/api/lab").json() is None
    assert ana.post("/api/lab/verificar").status_code == 410
    assert ana.post(LAB).json()["restam"] > 60
    ana.estado["codigos"] = [0, 1, 0, 0]
    r = ana.post("/api/lab/verificar").json()
    assert r["tarefas"] == [True, False, True, True] and not r["concluido"]
    assert ana.post("/api/lab/verificar").json()["concluido"]
    assert "linux-na-pratica/organize-o-servidor" in ana.get("/api/eu").json()["feitas"]


def test_um_lab_por_pessoa_e_limpeza(ana):
    ana.post(LAB)
    primeira = um("SELECT sessao FROM labs")["sessao"]
    ana.post(LAB)
    assert ana.estado["apagadas"] == [primeira]
    segunda = um("SELECT sessao FROM labs")["sessao"]
    ana.delete("/api/eu")
    assert ana.estado["apagadas"] == [primeira, segunda]


def test_renovar_tem_teto(ana):
    ana.post(LAB)
    for _ in range(6):
        r = ana.post("/api/lab/renovar").json()
    assert r["restam"] <= config.MAX_MINUTOS_LAB * 60 and not r["pode_renovar"]


def test_terminal_exige_login_lab_e_origem(ana):
    ana.post(LAB)
    casos = [({"origin": "https://outro.example"}, True), ({}, False)]
    for cabecalhos, logado in casos:
        if not logado:
            ana.cookies.clear()
        with pytest.raises(WebSocketDisconnect) as e:
            with ana.websocket_connect("/api/lab/terminal", headers=cabecalhos):
                pass
        assert e.value.code == 4401


def test_certificado_so_com_tudo_feito(ana):
    url = "/api/cursos/linux-na-pratica/certificado"
    assert ana.post(url).status_code == 409
    uid = um("SELECT id FROM usuarios")["id"]
    for aula in main.CURSOS["linux-na-pratica"].aulas:
        main.concluir(uid, "linux-na-pratica", aula)
    codigo = ana.post(url).json()["codigo"]
    assert ana.post(url).json()["codigo"] == codigo
    ana.cookies.clear()
    publico = ana.get(f"/api/certificados/{codigo}").json()
    assert publico["nome"] == "ana" and publico["curso"] == "Linux na prática"
    assert ana.get("/api/certificados/nao-existe").status_code == 404


def test_painel_so_para_admin(ana):
    assert ana.get("/api/admin").status_code == 404
    gravar("UPDATE usuarios SET admin = 1")
    assert ana.get("/api/admin").json()["usuarios"] == 1
