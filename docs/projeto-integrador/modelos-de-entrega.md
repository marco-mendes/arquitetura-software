# Modelos de entrega

Os modelos desta página mantêm as entregas da Loja Aurora comparáveis entre si. Cada artefato novo aponta para a restrição do [contexto de comércio eletrônico](contexto-comercio-eletronico.md) que o motivou e para a evidência que permite revisá-lo.

## README de cada entrega

O `README.md` da pasta de cada entrega começa com o bloco abaixo.

```text
Entrega:
Pergunta da aula:
Artefatos desta pasta:
ADR registrado:
Decisões anteriores revistas:
Suposições adotadas:
Como executar a POC:
```

## Registro de decisão

Use o [template de ADR](../referencia/template-adr.md) e mantenha o índice `adr/README.md` com o estado, a decisão, os artefatos afetados e o ADR substituto quando houver. Uma decisão compara as alternativas pelas mesmas forças e declara consequências favoráveis e desfavoráveis.

```text
Identificador e título:
Contexto e forças:
Alternativas comparadas:
Decisão e justificativa:
Consequências:
Caso real citado:
Evidências:
Gatilho de revisão:
```

O [catálogo de padrões](../referencia/catalogo-de-padroes.md) ajuda a reconhecer as opções. A justificativa de cada decisão usa as forças do caso, porque o nome de um padrão sozinho não justifica a escolha.

## Cenário de atributo de qualidade

A estrutura detalhada de um cenário está em [atributos de qualidade](../referencia/atributos-de-qualidade.md).

```text
Atributo:
Fonte do estímulo:
Estímulo:
Ambiente:
Elemento afetado:
Resposta esperada:
Medida da resposta:
Evidência que será coletada:
```

Um cenário útil tem medida observável. A frase "o fechamento de pedido deve ser rápido" não informa carga, ambiente nem limite aceitável, enquanto "120 pedidos por minuto com 95% das respostas abaixo de 800 ms" informa os três.

## Contrato de integração

```text
Participantes e responsabilidade:
Capacidade atendida:
Operação, comando ou evento:
Dados obrigatórios e significado:
Identidade e autorização:
Resultado e estados de erro:
Limites de tempo e repetição:
Idempotência e correlação:
Compatibilidade e evolução:
Exemplos e teste de contrato:
```

O contrato distingue erro de negócio, indisponibilidade temporária e mensagem inválida. Dados pessoais do cliente entram no contrato somente quando o consumidor precisa deles para cumprir a responsabilidade dele.

## Contrato de evento

```text
Nome e versão do evento:
Fato que o evento registra:
Produtor:
Consumidores:
Chave de partição:
Campos e significado:
Identificador para idempotência:
Regra de compatibilidade da próxima versão:
Destino da mensagem que falha:
```

## Quadro de dados e eventos

| Informação ou evento | Responsável | Quem pode usar | Consistência necessária | Retenção ou descarte | Recuperação e reconciliação |
| --- | --- | --- | --- | --- | --- |
| Reserva de estoque | Estoque | Pedidos | Imediata para a última unidade | Descartada após confirmação ou cancelamento | Liberação pela compensação da SAGA |

## Evidência reproduzível

O arquivo `evidencia.md` de cada POC segue o modelo abaixo. As ferramentas sugeridas estão no [guia de ferramentas](../referencia/guia-de-ferramentas.md).

```text
Decisão ou cenário verificado:
Linguagem e versão:
Comandos de execução:
Entrada controlada:
Resultado esperado:
Resultado observado:
Limitações da evidência:
```

Uma captura de tela pode ilustrar o resultado. A evidência principal é o texto da saída do programa colado no arquivo, que permite a outra pessoa repetir a verificação e comparar as saídas.

## Lista de consistência antes da entrega

- Os nomes de capacidades, atores e estados são iguais no texto, no contrato e no diagrama.
- Cada ADR aponta para restrições do contexto e para os artefatos afetados.
- Dados e eventos têm responsável e regras de acesso explícitas.
- Falhas externas têm estado observável, recuperação e correlação.
- Cada POC executa com os comandos do README e guarda a saída em `evidencia.md`.
- Mudanças em decisões anteriores aparecem como ADR novo no índice `adr/README.md`.
