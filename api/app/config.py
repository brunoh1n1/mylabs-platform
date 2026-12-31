import os
from pathlib import Path

DADOS = Path(os.environ.get("DADOS", "dados"))
CONTEUDO = Path(os.environ.get("CONTEUDO", Path(__file__).resolve().parents[2] / "conteudo"))
EXECUTOR_URL = os.environ.get("EXECUTOR_URL", "http://executor:9000")
EXECUTOR_TOKEN = os.environ.get("EXECUTOR_TOKEN", "")
# aberto: qualquer pessoa cria conta | convite: exige CODIGO_CONVITE | fechado: ninguém cria
CADASTRO = os.environ.get("CADASTRO", "aberto")
CODIGO_CONVITE = os.environ.get("CODIGO_CONVITE", "")
COOKIE_SEGURO = os.environ.get("COOKIE_SEGURO", "sim") == "sim"
DIAS_LOGIN = 30
MAX_MINUTOS_LAB = 120

if CADASTRO not in ("aberto", "convite", "fechado"):
    raise SystemExit("CADASTRO deve ser aberto, convite ou fechado")
if CADASTRO == "convite" and not CODIGO_CONVITE:
    raise SystemExit("CADASTRO=convite exige CODIGO_CONVITE")
