"""Simulador de decisões do IAM da AWS, para os labs. Não acessa a nuvem.

É uma versão simplificada: vale para pedidos dentro da mesma conta e cobre as
condições mais usadas. Para casos reais, use o simulador da própria AWS.
"""

import argparse
import ipaddress
import json
import re
import sys
from datetime import datetime


def lista(x):
    return x if isinstance(x, list) else [x]


def texto(x):
    return str(x).lower() if isinstance(x, bool) else str(x)


def combina(padrao, valor, *, maiusculas=True):
    regra = "".join(".*" if c == "*" else "." if c == "?" else re.escape(c) for c in padrao)
    return (
        re.fullmatch(regra, valor, re.DOTALL if maiusculas else re.DOTALL | re.IGNORECASE)
        is not None
    )


def data(x):
    return datetime.fromisoformat(x)


# operador: (comparação entre o esperado e o recebido, é uma negação?)
OPERADORES = {
    "StringEquals": (lambda e, v: e == v, False),
    "StringNotEquals": (lambda e, v: e == v, True),
    "StringEqualsIgnoreCase": (lambda e, v: e.lower() == v.lower(), False),
    "StringLike": (combina, False),
    "StringNotLike": (combina, True),
    "ArnEquals": (combina, False),
    "ArnLike": (combina, False),
    "ArnNotEquals": (combina, True),
    "ArnNotLike": (combina, True),
    "Bool": (lambda e, v: e.lower() == v.lower(), False),
    "IpAddress": (lambda e, v: ipaddress.ip_address(v) in ipaddress.ip_network(e), False),
    "NotIpAddress": (lambda e, v: ipaddress.ip_address(v) in ipaddress.ip_network(e), True),
    "NumericEquals": (lambda e, v: float(v) == float(e), False),
    "NumericLessThan": (lambda e, v: float(v) < float(e), False),
    "NumericLessThanEquals": (lambda e, v: float(v) <= float(e), False),
    "NumericGreaterThan": (lambda e, v: float(v) > float(e), False),
    "NumericGreaterThanEquals": (lambda e, v: float(v) >= float(e), False),
    "DateLessThan": (lambda e, v: data(v) < data(e), False),
    "DateGreaterThan": (lambda e, v: data(v) > data(e), False),
}


def trocar_variaveis(padrao, contexto):
    """Troca ${aws:username} pelo valor. Devolve None se a chave não veio no pedido."""
    falta = False

    def troca(m):
        nonlocal falta
        valor = contexto.get(m[1].lower())
        falta = falta or valor is None
        return texto(valor)

    pronto = re.sub(r"\$\{([^}]+)\}", troca, padrao)
    return None if falta else pronto


def condicoes_ok(bloco, contexto):
    for nome, chaves in (bloco or {}).items():
        opcional = nome.endswith("IfExists")
        base = nome.removesuffix("IfExists")
        for chave, esperado in chaves.items():
            valor = contexto.get(chave.lower())
            if base == "Null":
                if (valor is None) != (texto(lista(esperado)[0]) == "true"):
                    return False
                continue
            if base not in OPERADORES:
                raise ValueError(f"condição desconhecida: {nome}")
            comparar, negacao = OPERADORES[base]
            if valor is None:
                if opcional or negacao:
                    continue
                return False
            esperados = [trocar_variaveis(texto(e), contexto) for e in lista(esperado)]
            achou = any(
                comparar(e, texto(v)) for e in esperados if e is not None for v in lista(valor)
            )
            if achou == negacao:
                return False
    return True


def principal_ok(regra, principal):
    if "Principal" not in regra:
        return True
    p = regra["Principal"]
    for alvo in ["*"] if p == "*" else [x for v in p.values() for x in lista(v)]:
        conta = re.fullmatch(r"(?:arn:aws:iam::)?(\d{12})(?::root)?", alvo)
        if alvo in ("*", principal) or (conta and f"::{conta[1]}:" in principal):
            return True
    return False


def regra_vale(regra, acao, recurso, contexto, principal):
    if "NotAction" in regra:
        acao_ok = not any(combina(a, acao, maiusculas=False) for a in lista(regra["NotAction"]))
    else:
        acao_ok = any(combina(a, acao, maiusculas=False) for a in lista(regra["Action"]))
    if "NotResource" in regra:
        recurso_ok = not any(combina(r, recurso) for r in lista(regra["NotResource"]))
    elif "Resource" in regra:
        padroes = [trocar_variaveis(r, contexto) for r in lista(regra["Resource"])]
        recurso_ok = any(combina(r, recurso) for r in padroes if r is not None)
    else:
        recurso_ok = True
    return (
        acao_ok
        and recurso_ok
        and principal_ok(regra, principal)
        and condicoes_ok(regra.get("Condition"), contexto)
    )


def decidir(
    politicas, acao, recurso, contexto=None, *, principal="", do_recurso=None, limite=None, scp=None
):
    """Devolve (permitido, motivo)."""
    contexto = {k.lower(): v for k, v in (contexto or {}).items()}

    def efeitos(politica):
        regras = lista(politica["Statement"]) if politica else []
        return {r["Effect"] for r in regras if regra_vale(r, acao, recurso, contexto, principal)}

    identidade = set().union(*(efeitos(p) for p in politicas))
    recurso_, limite_, scp_ = efeitos(do_recurso), efeitos(limite), efeitos(scp)
    if "Deny" in identidade | recurso_ | limite_ | scp_:
        return False, "negação explícita"
    if scp and "Allow" not in scp_:
        return False, "a organização (SCP) não permite"
    if "Allow" in recurso_:
        return True, "a política do recurso permite"
    if "Allow" not in identidade:
        return False, "nenhuma regra permite"
    if limite and "Allow" not in limite_:
        return False, "o limite de permissões não permite"
    return True, "a política da identidade permite"


def main():
    a = argparse.ArgumentParser(
        prog="iam-simular", description="Diz se um pedido seria permitido. Não acessa a nuvem."
    )
    a.add_argument(
        "politicas", nargs="*", metavar="POLITICA", help="políticas da identidade, em JSON"
    )
    a.add_argument("-a", "--acao", required=True, help="por exemplo, s3:GetObject")
    a.add_argument("-r", "--recurso", default="*", help="o ARN do recurso")
    a.add_argument(
        "-c", "--contexto", action="append", default=[], metavar="CHAVE=VALOR", help="pode repetir"
    )
    a.add_argument("-p", "--principal", default="", help="o ARN de quem pede")
    a.add_argument("--do-recurso", metavar="ARQUIVO", help="política do recurso ou de confiança")
    a.add_argument(
        "--limite", metavar="ARQUIVO", help="limite de permissões (permissions boundary)"
    )
    a.add_argument("--scp", metavar="ARQUIVO", help="política da organização")
    o = a.parse_args()

    def ler(caminho):
        if not caminho:
            return None
        with open(caminho) as f:
            return json.load(f)

    try:
        permitido, motivo = decidir(
            [ler(p) for p in o.politicas],
            o.acao,
            o.recurso,
            dict(c.split("=", 1) for c in o.contexto),
            principal=o.principal,
            do_recurso=ler(o.do_recurso),
            limite=ler(o.limite),
            scp=ler(o.scp),
        )
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as erro:
        print(f"não consegui avaliar: {type(erro).__name__}: {erro}", file=sys.stderr)
        sys.exit(2)
    print(f"{'permitido' if permitido else 'negado'}: {motivo}")
    sys.exit(0 if permitido else 1)


if __name__ == "__main__":
    main()
