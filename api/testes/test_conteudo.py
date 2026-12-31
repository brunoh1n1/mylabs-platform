import pytest
from app import config, conteudo


def test_todos_os_cursos_carregam():
    cursos = conteudo.carregar(config.CONTEUDO)
    assert cursos
    for c in cursos.values():
        assert any(a.tipo == "lab" for a in c.aulas.values()), f"{c.slug} não tem laboratório"


def test_curso_malformado_e_recusado(tmp_path):
    (tmp_path / "ruim").mkdir()
    (tmp_path / "ruim" / "curso.yaml").write_text("titulo: Só o título\n")
    with pytest.raises(conteudo.ConteudoInvalido, match="falta resumo"):
        conteudo.carregar(tmp_path)


def test_resposta_certa_nao_fica_sempre_no_mesmo_lugar():
    for c in conteudo.carregar(config.CONTEUDO).values():
        for a in c.aulas.values():
            if a.tipo == "quiz":
                assert len({p["certa"] for p in a.perguntas}) > 1, f"{c.slug}/{a.slug}"


def test_carga_horaria_sai_do_conteudo():
    texto = "palavra " * 1400 + "\n```bash\nls\n```\n" * 3
    assert conteudo.minutos_de_leitura(texto) == 13
