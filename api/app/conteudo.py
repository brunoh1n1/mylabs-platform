"""Lê os cursos da pasta conteudo/ e recusa, já na partida, qualquer coisa malformada."""

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
NIVEIS = ("iniciante", "intermediário", "avançado")
AREAS = ("Linux", "DevOps", "SRE", "Cibersegurança", "Cloud", "AIOps", "Kubernetes", "IA")


class ConteudoInvalido(Exception):
    pass


def exigir(condicao, onde, motivo):
    if not condicao:
        raise ConteudoInvalido(f"{onde}: {motivo}")


@dataclass
class Aula:
    slug: str
    titulo: str
    tipo: str
    minutos: int
    texto: str = ""
    perguntas: list = field(default_factory=list)
    preparar: str = ""
    tarefas: list = field(default_factory=list)

    def resumo(self) -> dict:
        return {
            "slug": self.slug,
            "titulo": self.titulo,
            "tipo": self.tipo,
            "minutos": self.minutos,
        }

    def publica(self) -> dict:
        """O que o aluno pode ver: nada de gabarito nem de script de verificação."""
        return self.resumo() | {
            "texto": self.texto,
            "perguntas": [
                {"pergunta": p["pergunta"], "opcoes": p["opcoes"]} for p in self.perguntas
            ],
            "tarefas": [
                {c: t[c] for c in ("titulo", "enunciado", "dica", "solucao")} for t in self.tarefas
            ],
        }


@dataclass
class Curso:
    slug: str
    titulo: str
    resumo: str
    area: str
    nivel: str
    ordem: int
    aulas: dict[str, Aula]

    def publico(self) -> dict:
        aulas = [a.resumo() for a in self.aulas.values()]
        return {
            "slug": self.slug,
            "titulo": self.titulo,
            "resumo": self.resumo,
            "area": self.area,
            "nivel": self.nivel,
            "minutos": sum(a["minutos"] for a in aulas),
            "labs": sum(a["tipo"] == "lab" for a in aulas),
            "aulas": aulas,
        }


def _aula(pasta: Path, item: dict) -> Aula:
    onde = f"{pasta.name}/{item.get('slug')}"
    exigir(SLUG.match(item.get("slug", "")), onde, "slug inválido")
    exigir(item.get("titulo"), onde, "falta título")
    exigir(isinstance(item.get("minutos"), int) and item["minutos"] > 0, onde, "minutos inválido")
    aula = Aula(item["slug"], item["titulo"], item.get("tipo", ""), item["minutos"])
    if aula.tipo == "leitura":
        arquivo = pasta / f"{aula.slug}.md"
        exigir(arquivo.is_file(), onde, f"falta {arquivo.name}")
        aula.texto = arquivo.read_text("utf-8")
        return aula
    arquivo = pasta / f"{aula.slug}.yaml"
    exigir(arquivo.is_file(), onde, f"falta {arquivo.name}")
    dados = yaml.safe_load(arquivo.read_text("utf-8"))
    aula.texto = dados.get("texto", "")
    if aula.tipo == "quiz":
        aula.perguntas = dados["perguntas"]
        exigir(aula.perguntas, onde, "quiz sem perguntas")
        for p in aula.perguntas:
            exigir(p.get("pergunta") and p.get("explicacao"), onde, "pergunta incompleta")
            exigir(len(p.get("opcoes", [])) >= 2, onde, "pergunta precisa de opções")
            exigir(all(isinstance(o, str) for o in p["opcoes"]), onde, "opção deve ser texto")
            exigir(p.get("certa") in range(len(p["opcoes"])), onde, "resposta certa inválida")
    elif aula.tipo == "lab":
        aula.preparar = dados.get("preparar", "")
        aula.tarefas = dados["tarefas"]
        exigir(aula.tarefas, onde, "lab sem tarefas")
        for t in aula.tarefas:
            for campo in ("titulo", "enunciado", "dica", "solucao", "verificar"):
                exigir(t.get(campo), onde, f"tarefa sem {campo}")
    else:
        raise ConteudoInvalido(f"{onde}: tipo deve ser leitura, quiz ou lab")
    return aula


def carregar(raiz: Path) -> dict[str, Curso]:
    cursos = []
    for arquivo in sorted(raiz.glob("*/curso.yaml")):
        pasta, d = arquivo.parent, yaml.safe_load(arquivo.read_text("utf-8"))
        exigir(SLUG.match(pasta.name), pasta.name, "nome da pasta inválido")
        for campo in ("titulo", "resumo", "area", "nivel", "ordem", "aulas"):
            exigir(d.get(campo), pasta.name, f"falta {campo}")
        exigir(d["nivel"] in NIVEIS, pasta.name, f"nível deve ser um de {NIVEIS}")
        exigir(d["area"] in AREAS, pasta.name, f"área deve ser uma de {AREAS}")
        aulas = [_aula(pasta, a) for a in d["aulas"]]
        exigir(len({a.slug for a in aulas}) == len(aulas), pasta.name, "aula repetida")
        campos = (d[c] for c in ("titulo", "resumo", "area", "nivel", "ordem"))
        cursos.append(Curso(pasta.name, *campos, {a.slug: a for a in aulas}))
    exigir(cursos, str(raiz), "nenhum curso encontrado")
    return {c.slug: c for c in sorted(cursos, key=lambda c: (c.ordem, c.slug))}
