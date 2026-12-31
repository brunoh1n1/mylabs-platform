#!/usr/bin/env python3
"""Prova que cada lab funciona: começa com as tarefas pendentes e termina com todas resolvidas.

docker build -t mylabs-laboratorio laboratorio
python scripts/testar_labs.py [curso[/aula]]
"""

import asyncio
import os
import shlex
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ / "api"), str(RAIZ / "executor")]
os.environ.setdefault("LAB_MAX_SESSOES", "8")

from app import conteudo, roteiros  # noqa: E402

from executor import Executor  # noqa: E402

COMO_ALUNO = (
    "export S; exec setpriv --reuid=1000 --regid=1000 --clear-groups"
    " env HOME=/home/aluno USER=aluno bash -c 'eval \"$S\"'"
)


async def testar(ex: Executor, curso: str, aula: conteudo.Aula) -> list[str]:
    erros = []
    sessao = (await ex.criar(aula.preparar, 5))["id"]
    try:

        async def conferir(t):
            return (await ex.executar(sessao, roteiros.verificacao(t)))[0] == 0

        for t in aula.tarefas:
            if await conferir(t):
                erros.append(f"“{t['titulo']}” já passa antes de o aluno fazer algo")
        for t in aula.tarefas:
            await ex.executar(sessao, f"S={shlex.quote(t['solucao'])}; {COMO_ALUNO}")
            if not await conferir(t):
                saida = await ex.executar(sessao, "set -x\n" + roteiros.verificacao(t))
                erros.append(f"“{t['titulo']}” não passa com a solução: {saida[1][-600:]}")
        for t in aula.tarefas:
            if not await conferir(t):
                erros.append(f"“{t['titulo']}” deixou de passar no fim do lab")
    finally:
        await ex.apagar(sessao)
    print(("✗" if erros else "✓"), f"{curso}/{aula.slug}", flush=True)
    return [f"{curso}/{aula.slug}: {e}" for e in erros]


async def principal(filtro: str) -> int:
    cursos = conteudo.carregar(RAIZ / "conteudo")
    labs = [
        (c.slug, a)
        for c in cursos.values()
        for a in c.aulas.values()
        if a.tipo == "lab" and f"{c.slug}/{a.slug}".startswith(filtro)
    ]
    ex = Executor()
    vagas = asyncio.Semaphore(4)

    async def um(curso, aula):
        async with vagas:
            return await testar(ex, curso, aula)

    try:
        erros = sum(await asyncio.gather(*(um(*lab) for lab in labs)), [])
    finally:
        await ex.docker.close()
    print(*erros, sep="\n")
    print(f"{len(labs)} labs, {len(erros)} problemas")
    return bool(erros) or not labs


if __name__ == "__main__":
    sys.exit(asyncio.run(principal(sys.argv[1] if len(sys.argv) > 1 else "")))
