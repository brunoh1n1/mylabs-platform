Toda mudança pode dar errado. As estratégias de publicação não impedem o erro: elas limitam **quantas pessoas** são atingidas e **por quanto tempo**.

## As opções

**Parar e trocar.** Desliga a versão antiga e liga a nova. Simples, com alguns minutos fora do ar. Aceitável para sistemas internos, em horário combinado.

**Gradual (*rolling*).** Troca uma cópia por vez. É o padrão do Kubernetes. Não exige máquinas a mais, mas as duas versões convivem por alguns minutos.

**Azul e verde.** Dois ambientes completos. A troca é instantânea, e a volta também. O custo é ter o dobro de recursos durante a mudança.

**Canário.** Uma fração do tráfego vai para a versão nova. É a mais segura, porque o defeito aparece com pouca gente. Exige medir as duas versões em separado e volume suficiente para a comparação significar algo. Com 50 acessos por hora, 1% não diz nada.

| | Fora do ar | Volta | Custo extra |
|---|---|---|---|
| Parar e trocar | sim | lenta | nenhum |
| Gradual | não | minutos | pequeno |
| Azul e verde | não | segundos | dobro, por pouco tempo |
| Canário | não | segundos | pequeno, mais monitoração |

## O problema das duas versões ao mesmo tempo

Fora a primeira, todas têm um momento em que a versão antiga e a nova atendem juntas, e usam **o mesmo banco**. Se a nova renomeia uma coluna, a antiga quebra na hora.

A saída é fazer a mudança em etapas, no padrão *expandir e contrair*:

1. **Expandir:** crie a coluna nova, sem tocar na antiga.
2. Publique a versão que grava nas duas e lê a antiga.
3. Copie os dados que faltam.
4. Publique a versão que lê a nova.
5. **Contrair:** quando ninguém mais usa a antiga, apague.

São mais passos, e cada um pode ser desfeito. Um `RENAME COLUMN` direto não pode.

A mesma lógica vale para APIs e para mensagens em filas: primeiro aceite os dois formatos, depois passe a produzir o novo.

## A volta

Voltar a versão do programa é fácil. O difícil é o que ela já fez: dados gravados em formato novo, e-mails enviados. Antes de publicar, responda: **se voltarmos daqui a uma hora, o que quebra?**

Quando a volta é impossível, o caminho é corrigir para a frente. Tudo bem, desde que seja uma decisão tomada antes, e não uma descoberta durante o incidente.

## Sexta-feira

"Não publicamos na sexta" costuma indicar que a equipe não confia no próprio processo. Se a volta leva 30 segundos e a monitoração avisa em dois minutos, a sexta é um dia comum. Se não é assim, a regra é sensata, e o processo é o que precisa de atenção.
