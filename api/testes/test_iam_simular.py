import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[2] / "laboratorio"))
from iam_simular import decidir  # noqa: E402

OBJ = "arn:aws:s3:::relatorios/a.csv"


def pol(*regras):
    return {"Version": "2012-10-17", "Statement": list(regras)}


def regra(efeito="Allow", acao="s3:GetObject", recurso="arn:aws:s3:::relatorios/*", **k):
    return {"Effect": efeito, "Action": acao, "Resource": recurso, **k}


def ok(*a, **k):
    return decidir(*a, **k)[0]


def test_nega_por_padrao_e_negacao_vence():
    assert not ok([], "s3:GetObject", OBJ)
    assert ok([pol(regra())], "S3:getobject", OBJ)
    assert not ok([pol(regra()), pol(regra("Deny", "s3:*", "*"))], "s3:GetObject", OBJ)


def test_not_action_e_curinga():
    guarda = pol(regra("Deny", None, "*", NotAction=["iam:*"]))
    del guarda["Statement"][0]["Action"]
    tudo = pol(regra(acao="*", recurso="*"))
    assert ok([tudo, guarda], "iam:ListUsers", "*")
    assert not ok([tudo, guarda], "s3:GetObject", OBJ)
    assert not ok([pol(regra(acao="s3:Get?"))], "s3:GetObject", OBJ)


@pytest.mark.parametrize(
    ("condicao", "contexto", "esperado"),
    [
        ({"IpAddress": {"aws:SourceIp": "203.0.113.0/24"}}, {"aws:SourceIp": "203.0.113.9"}, True),
        ({"IpAddress": {"aws:SourceIp": "203.0.113.0/24"}}, {"aws:SourceIp": "192.0.2.1"}, False),
        ({"IpAddress": {"aws:SourceIp": "203.0.113.0/24"}}, {}, False),
        (
            {"Bool": {"aws:MultiFactorAuthPresent": True}},
            {"aws:multifactorauthpresent": "true"},
            True,
        ),
        ({"BoolIfExists": {"aws:MultiFactorAuthPresent": "true"}}, {}, True),
        (
            {"StringNotEquals": {"aws:RequestedRegion": "sa-east-1"}},
            {"aws:RequestedRegion": "us-east-1"},
            True,
        ),
        ({"StringNotEquals": {"aws:RequestedRegion": "sa-east-1"}}, {}, True),
        ({"StringEquals": {"a": ["x", "y"]}}, {"a": "y"}, True),
        (
            {"StringEquals": {"aws:ResourceTag/t": "${aws:PrincipalTag/t}"}},
            {"aws:ResourceTag/t": "1"},
            False,
        ),
        ({"Null": {"aws:TokenIssueTime": "true"}}, {}, True),
    ],
)
def test_condicoes(condicao, contexto, esperado):
    assert ok([pol(regra(Condition=condicao))], "s3:GetObject", OBJ, contexto) is esperado


def test_variavel_no_recurso():
    p = [pol(regra(recurso="arn:aws:s3:::relatorios/${aws:username}/*"))]
    assert ok(p, "s3:GetObject", "arn:aws:s3:::relatorios/ana/x", {"aws:username": "ana"})
    assert not ok(p, "s3:GetObject", "arn:aws:s3:::relatorios/ana/x", {"aws:username": "bia"})
    assert not ok(p, "s3:GetObject", "arn:aws:s3:::relatorios/ana/x")


def test_limite_scp_e_politica_do_recurso():
    p = [pol(regra(acao="*", recurso="*"))]
    so_s3 = pol(regra(acao="s3:*", recurso="*"))
    assert ok(p, "s3:GetObject", OBJ, limite=so_s3, scp=so_s3)
    assert not ok(p, "ec2:RunInstances", "*", limite=so_s3)
    assert not ok(p, "ec2:RunInstances", "*", scp=so_s3)
    assert not ok([], "s3:GetObject", OBJ, limite=so_s3)
    ana = "arn:aws:iam::111122223333:user/ana"
    balde = pol(regra(Principal={"AWS": "111122223333"}))
    assert ok([], "s3:GetObject", OBJ, principal=ana, do_recurso=balde)
    assert not ok(
        [], "s3:GetObject", OBJ, principal=ana.replace("1111", "4444", 1), do_recurso=balde
    )
