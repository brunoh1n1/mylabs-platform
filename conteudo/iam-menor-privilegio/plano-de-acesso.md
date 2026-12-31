Organizar o acesso de uma empresa inteira parece impossível até ser dividido em etapas. Este é um plano que cabe em um trimestre.

## Semana 1: estanque

- Remova as chaves do usuário raiz e ative a segunda etapa.
- Ligue o registro de auditoria em todas as regiões, com cópia em outra conta.
- Ligue o bloqueio de acesso público.
- Liste chaves permanentes e desative as sem uso.

São tarefas de horas, e cada uma fecha uma porta muito usada.

## Semanas 2 a 4: organize as pessoas

- Uma única entrada, com a identidade da empresa e segunda etapa.
- Grupos por função. Comece com poucos: leitura, desenvolvimento, operação, financeiro, segurança.
- Acabe com usuários compartilhados.

## Semanas 5 a 8: organize os programas

- Um papel por sistema. Compartilhar papéis entre sistemas soma as permissões de todos.
- Pipelines com OIDC.
- Reduza cada política pelo uso real, um sistema por semana, começando pelos que tocam dados sensíveis.

## Semanas 9 a 12: mantenha

- Barreiras na organização.
- Acesso elevado com prazo.
- Alertas nos eventos de identidade.
- Revisão trimestral só das exceções.
- Políticas em repositório, com testes na pipeline.

## Teste de política como código

```python
def test_suporte_nao_le_folha():
    assert not pode("suporte", "s3:GetObject", "arn:aws:s3:::folha/jan.csv")


def test_financeiro_le_folha():
    assert pode("financeiro", "s3:GetObject", "arn:aws:s3:::folha/jan.csv")
```

Mantenha uma lista de "nunca pode acontecer" e rode-a a cada mudança. Ela documenta a intenção melhor que qualquer texto.

## Chave vazada: o roteiro

1. **Desative** a chave, sem apagar. O identificador será útil na busca.
2. **Corte as sessões** já emitidas a partir dela, com uma negação para o que foi emitido antes de agora.
3. **Liste** tudo o que ela fez, em **todas** as regiões. Mineradores costumam abrir máquinas nas que ninguém olha.
4. **Siga** o que ela criou: usuários, chaves, papéis, funções, máquinas.
5. **Remova** e confira a fatura.
6. **Pergunte** por que existia uma chave permanente e por que nada a barrou no repositório.

Tirar a chave do repositório **não** é um dos passos urgentes: quem precisava copiá-la já copiou.

## Conversar com as pessoas

Cortar acesso gera resistência. Ajuda dizer a verdade: não é desconfiança. Quem tem menos acesso tem menos chance de ser a origem, ou a acusada, de um incidente. E ofereça sempre o caminho rápido para pedir mais.

Comece cortando o seu próprio acesso. Nada convence melhor.
