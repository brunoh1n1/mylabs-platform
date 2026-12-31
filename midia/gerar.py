#!/usr/bin/env python3
"""Transforma os roteiros (aulas do tipo vídeo) em MP4 narrado, com legenda e capa.

    pip install -r midia/requirements.txt && playwright install chromium
    python midia/gerar.py [curso[/aula]] [--tudo]

Só refaz o que mudou. O resumo fica em conteudo/videos.json, usado para a duração e o download.
"""

import hashlib
import json
import re
import subprocess
import sys
import tempfile
import urllib.request
import wave
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
MIDIA, SAIDA = RAIZ / "midia", RAIZ / "videos"
RESUMO = RAIZ / "conteudo" / "videos.json"
VOZ = "pt_BR-faber-medium"
ORIGEM_VOZ = "https://huggingface.co/rhasspy/piper-voices/resolve/main/pt/pt_BR/faber/medium"
PAUSA = 0.55


def baixar_voz() -> Path:
    pasta = SAIDA / ".voz"
    pasta.mkdir(parents=True, exist_ok=True)
    for nome in (f"{VOZ}.onnx", f"{VOZ}.onnx.json"):
        if not (pasta / nome).exists():
            parcial = pasta / f"{nome}.parcial"
            urllib.request.urlretrieve(f"{ORIGEM_VOZ}/{nome}", parcial)
            parcial.rename(pasta / nome)
    return pasta / f"{VOZ}.onnx"


def para_voz(texto: str, termos: dict[str, str]) -> str:
    texto = texto.replace("`", "")
    chaves = sorted(termos, key=len, reverse=True)
    padrao = r"(?<![\w-])(" + "|".join(map(re.escape, chaves)) + r")(?![\w-])"
    return re.sub(padrao, lambda m: termos[m[1]], texto)


def passos(cena: dict, duracao: float) -> list[tuple[int, float]]:
    """(estado do slide, segundos) para revelar o conteúdo junto com a fala."""
    if "terminal" in cena:
        texto, estados, i = cena["terminal"].rstrip("\n"), [], 0
        for linha in texto.split("\n"):
            fim = i + len(linha)
            if linha.startswith("$ "):  # comando é digitado; saída aparece de uma vez
                estados += [(p, 0.07) for p in range(i + 2, fim, 2)]
            estados.append((fim, 0.35))
            i = fim + 1
        gasto = sum(t for _, t in estados)
        limite = duracao * 0.85
        if gasto > limite:
            estados = [(p, t * limite / gasto) for p, t in estados]
        gasto = sum(t for _, t in estados)
        return [*estados[:-1], (len(texto), estados[-1][1] + duracao - gasto)]
    itens = cena.get("pontos") or cena.get("tabela") or cena.get("fluxo")
    if not itens:
        return [(999, duracao)]
    # Tabela já começa com o cabeçalho; a revelação termina antes do fim da fala.
    primeiro = 1
    n = len(itens) - primeiro
    fatia = duracao * 0.8 / (n + 1)
    return [
        *[(primeiro + k, fatia) for k in range(n)],
        (len(itens), duracao - fatia * n),
    ]


def marca(s: float) -> str:
    return f"{int(s // 3600):02d}:{int(s // 60 % 60):02d}:{s % 60:06.3f}"


def legendas(falas: list[tuple[str, float, float]]) -> str:
    """Divide cada fala em trechos curtos, com tempo proporcional ao tamanho."""
    linhas = ["WEBVTT", ""]
    for texto, inicio, duracao in falas:
        palavras, trechos, atual = texto.replace("`", "").split(), [], ""
        for p in palavras:
            if atual and (len(atual) + len(p) > 74 or atual[-1] in ".?!:"):
                trechos.append(atual)
                atual = p
            else:
                atual = f"{atual} {p}".strip()
        trechos.append(atual)
        soma, t = sum(map(len, trechos)), inicio
        for trecho in trechos:
            d = duracao * len(trecho) / soma
            linhas += [f"{marca(t)} --> {marca(t + d)}", trecho, ""]
            t += d
    return "\n".join(linhas)


def assinatura(arquivo: Path) -> str:
    h = hashlib.sha256(arquivo.read_bytes())
    for parte in ("gerar.py", "slide.html", "pronuncia.yaml"):
        h.update((MIDIA / parte).read_bytes())
    return h.hexdigest()[:16]


def gerar(chave: str, arquivo: str, titulo_curso: str) -> tuple[str, dict]:
    from piper import PiperVoice, SynthesisConfig
    from playwright.sync_api import sync_playwright

    cenas = yaml.safe_load(Path(arquivo).read_text("utf-8"))["cenas"]
    termos = yaml.safe_load((MIDIA / "pronuncia.yaml").read_text("utf-8"))
    voz = PiperVoice.load(baixar_voz())
    base = SAIDA / chave
    base.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
        tmp = Path(tmp)
        navegador = p.chromium.launch()
        pagina = navegador.new_page(viewport={"width": 1280, "height": 720})
        pagina.goto((MIDIA / "slide.html").as_uri())
        som = wave.open(str(tmp / "voz.wav"), "wb")
        lista, falas, tempo, n = [], [], 0.0, 0
        for i, cena in enumerate(cenas):
            if i == 0:
                cena = {"capa": cena.get("capa", titulo_curso), **cena}
            quadros = b""
            for parte in voz.synthesize(
                para_voz(cena["fala"], termos), SynthesisConfig(length_scale=1.06)
            ):
                if som.getnframes() == 0 and not quadros and i == 0:
                    som.setnchannels(1)
                    som.setsampwidth(2)
                    som.setframerate(parte.sample_rate)
                quadros += parte.audio_int16_bytes
            taxa = som.getframerate()
            falada = len(quadros) / 2 / taxa
            som.writeframes(quadros + b"\0\0" * int(PAUSA * taxa))
            duracao = falada + int(PAUSA * taxa) / taxa
            falas.append((cena["fala"], tempo, falada))
            for estado, segundos in passos(cena, duracao):
                coube = pagina.evaluate(
                    "([c, e, r]) => mostrar(c, e, r)", [cena, estado, titulo_curso]
                )
                if not coube:
                    raise SystemExit(f"{chave}: a cena “{cena['titulo']}” não cabe na tela")
                foto = tmp / f"{n:05d}.png"
                pagina.screenshot(path=foto)
                lista.append(f"file '{foto}'\nduration {segundos:.4f}")
                n += 1
            tempo += duracao
        som.close()
        navegador.close()
        lista.append(f"file '{tmp / f'{n - 1:05d}.png'}'")
        (tmp / "lista.txt").write_text("\n".join(lista))
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i"]
            + [tmp / "lista.txt", "-i", tmp / "voz.wav"]
            + ["-vf", "fps=15,format=yuv420p", "-c:v", "libx264", "-preset", "medium"]
            + ["-tune", "stillimage", "-crf", "27", "-g", "150", "-threads", "2"]
            + ["-af", "loudnorm=I=-16:TP=-1.5", "-ar", "44100", "-c:a", "aac", "-b:a", "80k"]
            + ["-t", f"{tempo:.3f}", "-movflags", "+faststart", f"{base}.mp4"],
            check=True,
        )
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", tmp / "00000.png", "-q:v", "4"]
            + [f"{base}.jpg"],
            check=True,
        )
    Path(f"{base}.vtt").write_text(legendas(falas), "utf-8")
    arquivos = {
        ext: hashlib.sha256(Path(f"{base}.{ext}").read_bytes()).hexdigest()
        for ext in ("mp4", "jpg", "vtt")
    }
    dados = {
        "assinatura": assinatura(Path(arquivo)),
        "segundos": round(tempo),
        "arquivos": arquivos,
    }
    return chave, dados


def principal(args: list[str]) -> int:
    filtro = next((a for a in args if not a.startswith("--")), "")
    resumo = json.loads(RESUMO.read_text()) if RESUMO.exists() else {}
    pedidos, validas = [], set()
    for arquivo in sorted((RAIZ / "conteudo").glob("*/curso.yaml")):
        curso = yaml.safe_load(arquivo.read_text("utf-8"))
        for aula in (a for m in curso["modulos"] for a in m["aulas"] if a["tipo"] == "video"):
            chave = f"{arquivo.parent.name}/{aula['slug']}"
            roteiro = arquivo.parent / f"{aula['slug']}.yaml"
            validas.add(chave)
            pronto = (SAIDA / f"{chave}.mp4").exists()
            igual = resumo.get(chave, {}).get("assinatura") == assinatura(roteiro)
            if chave.startswith(filtro) and ("--tudo" in args or not (pronto and igual)):
                pedidos.append((chave, str(roteiro), curso["titulo"]))
    baixar_voz()
    with ProcessPoolExecutor(4) as grupo:
        for futuro in [grupo.submit(gerar, *p) for p in pedidos]:
            chave, dados = futuro.result()
            resumo[chave] = dados
            print(f"{chave}: {dados['segundos']} s", flush=True)
            RESUMO.write_text(json.dumps(resumo, indent=1, sort_keys=True) + "\n")
    resumo = {c: d for c, d in resumo.items() if c in validas}
    RESUMO.write_text(json.dumps(resumo, indent=1, sort_keys=True) + "\n")
    print(f"{len(pedidos)} gerados, {len(resumo)} no total")
    return 0


if __name__ == "__main__":
    sys.exit(principal(sys.argv[1:]))
