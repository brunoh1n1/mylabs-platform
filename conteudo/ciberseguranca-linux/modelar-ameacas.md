Segurança sem prioridade vira uma lista infinita de tarefas. Modelar ameaças é a conversa de uma hora que diz o que fazer primeiro.

## Quatro perguntas

1. **O que estamos construindo?** Um desenho simples, com as partes e o caminho dos dados.
2. **O que pode dar errado?**
3. **O que vamos fazer a respeito?**
4. **Fizemos um bom trabalho?**

A resposta não precisa ser um documento de cem páginas. Um quadro e uma lista resolvem.

## Marque as fronteiras

No desenho, trace uma linha onde os dados passam de um lugar menos confiável para um mais confiável: da internet para o site, do site para a API, do computador de alguém para o servidor. **É nessas linhas que a verificação precisa acontecer.** O que vem de fora é suspeito até ser conferido.

## Seis jeitos de dar errado

O método STRIDE serve de roteiro para a segunda pergunta:

| Ameaça | Exemplo | Defesa típica |
|---|---|---|
| fingir ser outro | senha roubada | segunda etapa, chaves |
| alterar dados | mudar o preço no pedido | validar no servidor, assinar |
| negar que fez | "não fui eu" | registros confiáveis |
| expor informação | backup público | cifrar, restringir |
| negar o serviço | esgotar o sistema | limites, filas |
| ganhar privilégio | usuário comum vira root | menor privilégio, atualizar |

Percorra cada fronteira com as seis em mente.

## Priorize

Risco é **probabilidade × impacto**. Uma escala de baixo, médio e alto para cada um basta. O ponto é comparar:

- Senha fraca no painel exposto à internet: provável e grave. Hoje.
- Invasor com acesso físico ao centro de dados: improvável. Depois.

A maioria dos ataques reais não é sofisticada. Senha reaproveitada, sistema desatualizado, serviço esquecido na internet e mensagens falsas respondem por grande parte deles. Feche essas portas antes de se preocupar com espiões.

## O que fazer com cada risco

- **Reduzir:** aplicar uma proteção.
- **Eliminar:** tirar a funcionalidade. O campo que você não coleta não vaza.
- **Transferir:** usar um provedor de pagamentos em vez de guardar cartões.
- **Aceitar:** por escrito, com o nome de quem decidiu e uma data para rever.

O último é legítimo. O que não vale é aceitar sem perceber.

## As três propriedades

Toda proteção defende ao menos uma delas:

- **Confidencialidade:** só vê quem pode.
- **Integridade:** ninguém altera sem ser notado.
- **Disponibilidade:** funciona quando é preciso.

Elas competem. Bloquear a conta depois de três senhas erradas protege a primeira e permite que qualquer um derrube a terceira, errando a senha de propósito. Não há resposta universal, só escolhas conscientes.
