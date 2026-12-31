"""Lê os cursos da pasta conteudo/ e recusa, já na partida, qualquer coisa malformada."""

import json
import math
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from . import jogo

SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
NIVEIS = ("iniciante", "intermediário", "avançado")
AREAS = ("Linux", "DevOps", "SRE", "Cibersegurança", "Cloud", "AIOps", "Kubernetes", "IA")


class ConteudoInvalido(Exception):
    pass


def exigir(condicao, onde, motivo):
    if not condicao:
        raise ConteudoInvalido(f"{onde}: {motivo}")


def minutos_de_leitura(texto: str) -> int:
    """Ritmo de estudo: 140 palavras por minuto e mais 40 s para testar cada bloco de código."""
    blocos = texto.count("```") // 2
    return max(3, math.ceil(len(re.findall(r"\w+", texto)) / 140 + blocos * 2 / 3))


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
    cenas: list = field(default_factory=list)
    modulo: str = ""

    def resumo(self) -> dict:
        return {
            "slug": self.slug,
            "titulo": self.titulo,
            "tipo": self.tipo,
            "minutos": self.minutos,
            "modulo": self.modulo,
            "pontos": self.pontos(),
        }

    def pontos(self) -> int:
        return jogo.POR_TAREFA * len(self.tarefas) if self.tipo == "lab" else jogo.VALOR[self.tipo]

    def publica(self) -> dict:
        """O que o aluno pode ver: nada de gabarito nem de script de verificação."""
        return self.resumo() | {
            "texto": self.texto,
            "perguntas": [
                {"pergunta": p["pergunta"], "opcoes": p["opcoes"]} for p in self.perguntas
            ],
            "tarefas": [{c: t[c] for c in ("titulo", "enunciado", "dica")} for t in self.tarefas],
            # O texto da narração serve de transcrição para quem não pode ou não quer ouvir.
            "transcricao": [c["fala"] for c in self.cenas],
        }


@dataclass
class Trilha:
    slug: str
    titulo: str
    resumo: str
    objetivo: str
    cursos: list[str]


@dataclass
class Curso:
    slug: str
    titulo: str
    resumo: str
    area: str
    nivel: str
    ordem: int
    aulas: dict[str, Aula]
    modulos: list[dict] = field(default_factory=list)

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
            "pontos": sum(a["pontos"] for a in aulas) + jogo.POR_CURSO,
            "modulos": self.modulos,
            "aulas": aulas,
        }


def _aula(pasta: Path, item: dict, videos: dict) -> Aula:
    onde = f"{pasta.name}/{item.get('slug')}"
    exigir(SLUG.match(item.get("slug", "")), onde, "slug inválido")
    exigir(item.get("titulo"), onde, "falta título")
    aula = Aula(item["slug"], item["titulo"], item.get("tipo", ""), 0)
    if aula.tipo == "leitura":
        arquivo = pasta / f"{aula.slug}.md"
        exigir(arquivo.is_file(), onde, f"falta {arquivo.name}")
        aula.texto = arquivo.read_text("utf-8")
        aula.minutos = minutos_de_leitura(aula.texto)
        return aula
    arquivo = pasta / f"{aula.slug}.yaml"
    exigir(arquivo.is_file(), onde, f"falta {arquivo.name}")
    dados = yaml.safe_load(arquivo.read_text("utf-8"))
    aula.texto = dados.get("texto", "")
    if aula.tipo == "video":
        aula.cenas = dados["cenas"]
        exigir(len(aula.cenas) >= 3, onde, "vídeo precisa de ao menos 3 cenas")
        for c in aula.cenas:
            exigir(c.get("fala") and c.get("titulo"), onde, "cena precisa de título e fala")
        palavras = sum(len(c["fala"].split()) for c in aula.cenas)
        segundos = videos.get(f"{pasta.name}/{aula.slug}", {}).get("segundos", palavras / 2.3)
        aula.minutos = max(1, round(segundos / 60))
    elif aula.tipo == "quiz":
        aula.perguntas = dados["perguntas"]
        aula.minutos = math.ceil(len(aula.perguntas) * 1.5)
        exigir(aula.perguntas, onde, "quiz sem perguntas")
        for p in aula.perguntas:
            exigir(p.get("pergunta") and p.get("explicacao"), onde, "pergunta incompleta")
            exigir(len(p.get("opcoes", [])) >= 2, onde, "pergunta precisa de opções")
            exigir(all(isinstance(o, str) for o in p["opcoes"]), onde, "opção deve ser texto")
            exigir(p.get("certa") in range(len(p["opcoes"])), onde, "resposta certa inválida")
    elif aula.tipo == "lab":
        aula.preparar = dados.get("preparar", "")
        aula.tarefas = dados["tarefas"]
        aula.minutos = dados.get("minutos", 3 + 6 * len(aula.tarefas))
        exigir(aula.tarefas, onde, "lab sem tarefas")
        for t in aula.tarefas:
            for campo in ("titulo", "enunciado", "dica", "solucao", "verificar"):
                exigir(t.get(campo), onde, f"tarefa sem {campo}")
    else:
        raise ConteudoInvalido(f"{onde}: tipo deve ser video, leitura, quiz ou lab")
    return aula


def carregar(raiz: Path) -> dict[str, Curso]:
    resumo = raiz / "videos.json"
    videos = json.loads(resumo.read_text("utf-8")) if resumo.is_file() else {}
    cursos = []
    for arquivo in sorted(raiz.glob("*/curso.yaml")):
        pasta, d = arquivo.parent, yaml.safe_load(arquivo.read_text("utf-8"))
        exigir(SLUG.match(pasta.name), pasta.name, "nome da pasta inválido")
        for campo in ("titulo", "resumo", "area", "nivel", "ordem", "modulos"):
            exigir(d.get(campo), pasta.name, f"falta {campo}")
        exigir(d["nivel"] in NIVEIS, pasta.name, f"nível deve ser um de {NIVEIS}")
        exigir(d["area"] in AREAS, pasta.name, f"área deve ser uma de {AREAS}")
        aulas, modulos = [], []
        for m in d["modulos"]:
            onde = f"{pasta.name}/{m.get('slug')}"
            exigir(SLUG.match(m.get("slug", "")) and m.get("titulo"), onde, "módulo incompleto")
            exigir(m.get("aulas"), onde, "módulo sem aulas")
            modulos.append({c: m.get(c, "") for c in ("slug", "titulo", "resumo")})
            for item in m["aulas"]:
                aulas.append(_aula(pasta, item, videos))
                aulas[-1].modulo = m["slug"]
        exigir(len({a.slug for a in aulas}) == len(aulas), pasta.name, "aula repetida")
        campos = (d[c] for c in ("titulo", "resumo", "area", "nivel", "ordem"))
        cursos.append(Curso(pasta.name, *campos, {a.slug: a for a in aulas}, modulos))
    exigir(cursos, str(raiz), "nenhum curso encontrado")
    return {c.slug: c for c in sorted(cursos, key=lambda c: (c.ordem, c.slug))}


def carregar_trilhas(raiz: Path, cursos: dict[str, Curso]) -> dict[str, Trilha]:
    trilhas = {}
    for d in yaml.safe_load((raiz / "trilhas.yaml").read_text("utf-8")):
        onde = f"trilha {d.get('slug')}"
        exigir(SLUG.match(d.get("slug", "")), onde, "slug inválido")
        for campo in ("titulo", "resumo", "objetivo", "cursos"):
            exigir(d.get(campo), onde, f"falta {campo}")
        for c in d["cursos"]:
            exigir(c in cursos, onde, f"curso {c} não existe")
        campos = (d[c] for c in ("slug", "titulo", "resumo", "objetivo", "cursos"))
        trilhas[d["slug"]] = Trilha(*campos)
    return trilhas
