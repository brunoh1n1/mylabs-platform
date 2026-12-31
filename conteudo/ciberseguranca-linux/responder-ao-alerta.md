Um alerta de segurança disparou. Entre "é um ataque" e "é o estagiário testando um script" há um processo, chamado triagem, que deve levar minutos.

## Os primeiros cinco minutos

1. **O que a regra diz?** Leia a descrição, e não só o título.
2. **Qual é o alvo?** Um servidor de teste isolado ou o banco de clientes?
3. **É normal para este usuário, esta máquina, este horário?**
4. **Há outros sinais** em volta, nos trinta minutos antes e depois?
5. **Decida:** alarme falso, investigar mais ou declarar incidente.

Anote a decisão **e o motivo**. Um alerta fechado com "ok" não ajuda ninguém. "Fechado: varredura mensal autorizada, chamado 812" ajuda.

## Enriquecer

Um IP sozinho diz pouco. Com contexto, decide:

| Dado bruto | Contexto útil |
|---|---|
| IP | país, provedor, já visto antes? |
| usuário | função, está de férias? |
| máquina | para que serve, dono, exposta à internet? |
| arquivo | assinado? quantas máquinas o têm? |

Automatize essa coleta. Se cada alerta exige abrir seis telas, ninguém fará isso no trigésimo do dia.

Cuidado ao consultar serviços públicos: enviar um arquivo a um analisador na internet pode **publicá-lo**. Envie só a soma, e não o arquivo.

## Resposta automática

Algumas ações podem acontecer sozinhas, se forem reversíveis e de baixo impacto:

- bloquear um IP por uma hora: sim;
- exigir a segunda etapa de novo: sim;
- desativar a conta de um diretor às 3h: melhor chamar alguém;
- isolar o servidor do banco principal: nunca sem uma pessoa.

Lembre que o invasor pode usar a sua automação contra você. Se cinco senhas erradas bloqueiam uma conta, ele bloqueia todas.

O `fail2ban` é um bom exemplo do primeiro caso: lê o registro, conta falhas e cria uma regra temporária no firewall. Ainda assim, desligar a entrada por senha resolve a mesma questão de forma definitiva.

## Iscas

- Uma conta `backup-admin` que nunca é usada.
- Uma chave de nuvem sem nenhuma permissão, em um arquivo com nome tentador.
- Um registro falso no banco, que não deveria aparecer em consulta nenhuma.

O custo é quase zero, e o alarme falso é raro. É das melhores relações entre esforço e resultado em toda a segurança.

## Meça para melhorar

- **Tempo até detectar** e **tempo até conter**.
- **Proporção de alarmes falsos**, por regra. Acima de 90%, conserte ou apague.
- **Cobertura:** quais técnicas relevantes não têm nenhuma regra?

E, depois de cada incidente, uma pergunta obrigatória: que regra teria mostrado isso antes? Escreva-a na mesma semana, com o registro do caso como teste.
