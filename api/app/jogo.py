"""Pontos, níveis, sequência e medalhas.

Tudo sai de um extrato (`pontos`) em que cada origem só vale uma vez: refazer uma aula não soma.
"""

from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from .banco import banco, todos, um

FUSO = ZoneInfo("America/Fortaleza")
VALOR = {"video": 10, "leitura": 10, "quiz": 30}
POR_TAREFA = 20
POR_TAREFA_COM_SOLUCAO = 5
POR_CURSO = 200
POR_TRILHA = 500

NIVEIS = [
    (0, "Curioso"),
    (100, "Aprendiz"),
    (300, "Explorador"),
    (700, "Operador"),
    (1500, "Analista"),
    (3000, "Especialista"),
    (5000, "Engenheiro"),
    (8000, "Arquiteto"),
    (12000, "Mestre"),
    (18000, "Lenda"),
]

# chave: (nome, descrição)
MEDALHAS = {
    "primeiro-lab": ("Mão na massa", "Concluiu o primeiro laboratório"),
    "dez-labs": ("Rato de laboratório", "Concluiu 10 laboratórios"),
    "cinquenta-labs": ("Dono do terminal", "Concluiu 50 laboratórios"),
    "sem-cola": ("Sem cola", "Concluiu 10 laboratórios sem abrir nenhuma solução"),
    "sequencia-3": ("Pegou o ritmo", "Estudou 3 dias seguidos"),
    "sequencia-7": ("Semana cheia", "Estudou 7 dias seguidos"),
    "sequencia-30": ("Hábito formado", "Estudou 30 dias seguidos"),
    "primeiro-curso": ("Do começo ao fim", "Concluiu um curso inteiro"),
    "tres-cursos": ("Generalista", "Concluiu 3 cursos"),
    "primeira-trilha": ("Trilheiro", "Concluiu uma trilha inteira"),
}


def hoje() -> date:
    return datetime.now(FUSO).date()


def creditar(usuario: int, origem: str, valor: int) -> int:
    """Soma os pontos se a origem for nova. Devolve quanto entrou."""
    with banco() as b:
        novo = b.execute(
            "INSERT OR IGNORE INTO pontos (usuario, origem, valor, dia) VALUES (?,?,?,?)",
            (usuario, origem, valor, hoje().isoformat()),
        ).rowcount
    return valor if novo else 0


def total(usuario: int) -> int:
    return um("SELECT COALESCE(SUM(valor), 0) n FROM pontos WHERE usuario = ?", usuario)["n"]


def nivel(pontos: int) -> dict:
    i = max(i for i, (minimo, _) in enumerate(NIVEIS) if pontos >= minimo)
    proximo = NIVEIS[i + 1][0] if i + 1 < len(NIVEIS) else None
    return {"numero": i + 1, "nome": NIVEIS[i][1], "base": NIVEIS[i][0], "proximo": proximo}


def sequencia(usuario: int, referencia: date | None = None) -> int:
    """Dias seguidos de estudo. Hoje ainda sem estudar não quebra a sequência."""
    linhas = todos("SELECT DISTINCT dia FROM pontos WHERE usuario = ?", usuario)
    dias = {linha["dia"] for linha in linhas}
    dia = referencia or hoje()
    if dia.isoformat() not in dias:
        dia -= timedelta(days=1)
    n = 0
    while dia.isoformat() in dias:
        n += 1
        dia -= timedelta(days=1)
    return n


def concluidos(usuario: int, cursos: dict) -> set[str]:
    feitas = {
        (f["curso"], f["aula"])
        for f in todos("SELECT curso, aula FROM progresso WHERE usuario = ?", usuario)
    }
    return {c.slug for c in cursos.values() if all((c.slug, a) in feitas for a in c.aulas)}


def premiar(usuario: int, cursos: dict, trilhas: dict) -> list[dict]:
    """Confere cursos, trilhas e medalhas. Devolve só as conquistas novas."""
    prontos = concluidos(usuario, cursos)
    for curso in prontos:
        creditar(usuario, f"curso:{curso}", POR_CURSO)
    trilhas_prontas = [t for t in trilhas.values() if set(t.cursos) <= prontos]
    for t in trilhas_prontas:
        creditar(usuario, f"trilha:{t.slug}", POR_TRILHA)

    labs = {(c.slug, a.slug) for c in cursos.values() for a in c.aulas.values() if a.tipo == "lab"}
    feitas = todos("SELECT curso, aula FROM progresso WHERE usuario = ?", usuario)
    meus = {(f["curso"], f["aula"]) for f in feitas} & labs
    vistas = todos("SELECT DISTINCT curso, aula FROM solucoes WHERE usuario = ?", usuario)
    limpos = meus - {(v["curso"], v["aula"]) for v in vistas}
    dias = sequencia(usuario)
    regras = {
        "primeiro-lab": len(meus) >= 1,
        "dez-labs": len(meus) >= 10,
        "cinquenta-labs": len(meus) >= 50,
        "sem-cola": len(limpos) >= 10,
        "sequencia-3": dias >= 3,
        "sequencia-7": dias >= 7,
        "sequencia-30": dias >= 30,
        "primeiro-curso": len(prontos) >= 1,
        "tres-cursos": len(prontos) >= 3,
        "primeira-trilha": bool(trilhas_prontas),
    }
    novas = []
    with banco() as b:
        for chave, ganhou in regras.items():
            sql = "INSERT OR IGNORE INTO medalhas (usuario, chave) VALUES (?,?)"
            if ganhou and b.execute(sql, (usuario, chave)).rowcount:
                novas.append({"chave": chave, "nome": MEDALHAS[chave][0]})
    return novas


def resumo(usuario: int) -> dict:
    pontos = total(usuario)
    ganhas = todos("SELECT chave, quando FROM medalhas WHERE usuario = ?", usuario)
    quando = {m["chave"]: m["quando"][:10] for m in ganhas}
    return {
        "pontos": pontos,
        "nivel": nivel(pontos),
        "sequencia": sequencia(usuario),
        "medalhas": [
            {"chave": c, "nome": n, "descricao": d, "quando": quando.get(c)}
            for c, (n, d) in MEDALHAS.items()
        ],
    }


def atividade(usuario: int, dias: int = 84) -> dict[str, int]:
    desde = (hoje() - timedelta(days=dias)).isoformat()
    linhas = todos(
        "SELECT dia, SUM(valor) n FROM pontos WHERE usuario = ? AND dia > ? GROUP BY dia",
        usuario,
        desde,
    )
    return {linha["dia"]: linha["n"] for linha in linhas}


def ranking(periodo: str, limite: int = 50) -> list[dict]:
    d = hoje()
    desde = {
        "semana": d - timedelta(days=d.weekday()),
        "mes": d.replace(day=1),
        "geral": date.min,
    }[periodo].isoformat()
    linhas = todos(
        "SELECT u.id, u.nome, SUM(p.valor) n FROM pontos p JOIN usuarios u ON u.id = p.usuario"
        " WHERE p.dia >= ? AND u.visivel = 1 GROUP BY u.id ORDER BY n DESC, MAX(p.rowid) LIMIT ?",
        desde,
        limite,
    )
    return [
        {"nome": x["nome"], "pontos": x["n"], "nivel": nivel(total(x["id"]))["nome"]}
        for x in linhas
    ]


def recuperar(cursos: dict) -> None:
    """Dá os pontos de quem já tinha estudado antes de a pontuação existir."""
    for p in todos("SELECT * FROM progresso"):
        aula = cursos[p["curso"]].aulas.get(p["aula"]) if p["curso"] in cursos else None
        if not aula:
            continue
        chave = f"{p['curso']}/{p['aula']}"
        if aula.tipo == "lab":
            for i in range(len(aula.tarefas)):
                creditar(p["usuario"], f"tarefa:{chave}/{i}", POR_TAREFA)
        else:
            creditar(p["usuario"], f"aula:{chave}", VALOR[aula.tipo])
