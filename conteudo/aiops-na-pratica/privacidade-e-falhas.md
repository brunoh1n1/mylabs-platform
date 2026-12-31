Colocar um modelo no caminho de um incidente cria dois riscos novos: enviar o que não devia e depender de quem pode falhar.

## O que está nos seus registros

Faça o teste: procure por `@` em um dia de registros. Vai haver e-mails. Também é comum achar documentos, telefones, endereços, tokens em URLs e, de vez em quando, uma senha.

Se o texto vai para um serviço externo, isso é uma transferência de dados. A LGPD se aplica, e os contratos com clientes também.

## Limpar

```python
REGRAS = [
    (r"(?i)\b(senha|token|secret)=\S+", r"\1=[SEGREDO]"),
    (r"[\w.+-]+@[\w-]+(\.[\w-]+)+", "[EMAIL]"),
    (r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b", "[CPF]"),
    (r"\b\d{1,3}(\.\d{1,3}){3}\b", "[IP]"),
]
```

Use marcadores com **nome**. `[EMAIL]` ainda diz ao modelo o que havia ali. Quando for importante saber que dois trechos falam da mesma pessoa, numere: `[EMAIL_1]`, `[EMAIL_2]`.

Regras assim deixam passar o que ninguém previu. Reduza primeiro: envie só os campos necessários, e não a linha inteira. O dado que não foi enviado não vaza.

## Perguntas para o provedor

- Os dados são usados para treinar?
- Por quanto tempo ficam guardados? Dá para reduzir a zero?
- Em que país são processados?
- Existe um acordo de tratamento de dados?

As respostas mudam conforme o plano contratado. Peça por escrito. Se nada servir, há modelos abertos que rodam na sua própria infraestrutura, com outra conta de custo e qualidade.

## Quando o modelo não responde

Ele vai ficar lento ou fora do ar, e pode ser no meio do seu incidente. Prepare:

- **tempo máximo** curto, de segundos;
- **poucas tentativas**, com espera crescente;
- **caminho sem modelo**: o alerta chega do mesmo jeito, só sem o resumo.

Regra de ouro: a análise **enriquece** o alerta e nunca o **segura**. Envie o alerta na hora e acrescente a análise quando chegar.

## Limite de gasto

Uma tempestade de alertas pode virar uma tempestade de chamadas. Agrupe antes, guarde respostas de perguntas iguais e defina um teto diário com aviso. Um laço com defeito, em uma noite, gasta o orçamento do mês.

## Registre

Para cada chamada, guarde: horário, versão do pedido, modelo usado, entrada **já limpa**, saída, tempo, custo e o resultado da conferência. Sem esse histórico, não dá para avaliar, nem explicar a ninguém por que o sistema disse o que disse.
