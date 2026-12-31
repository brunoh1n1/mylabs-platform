# Vai antes de toda verificação. `como_aluno` roda o que o aluno escreveu sem privilégio de root.
PRELUDIO = """
CASA=/home/aluno
como_aluno() {
  setpriv --reuid=1000 --regid=1000 --clear-groups \\
    env -i HOME=/home/aluno USER=aluno LANG=C.UTF-8 PATH=/usr/local/bin:/usr/bin:/bin "$@"
}
"""


def verificacao(tarefa: dict) -> str:
    return PRELUDIO + tarefa["verificar"]
