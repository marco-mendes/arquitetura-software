# Projeto integrador

## Enunciado

Você é a pessoa responsável pela arquitetura do backend da Loja Aurora, uma varejista que vende pela internet e precisa substituir a aplicação única que hoje atende o site, o aplicativo e um marketplace parceiro. O [contexto de comércio eletrônico](contexto-comercio-eletronico.md) descreve a empresa, os sistemas externos e os incidentes que motivaram a mudança.

Cada aula da disciplina gera uma entrega do projeto. As seis entregas ficam no mesmo repositório do GitHub, em uma pasta por entrega. Cada entrega tem artefatos de arquitetura, um registro de decisão arquitetural (ADR) e uma prova de conceito (POC) que executa a decisão principal da aula em código. A entrega seguinte parte da anterior, de modo que o repositório final mostra a arquitetura completa e a ordem em que as decisões foram tomadas.

O trabalho é individual e cada estudante mantém o próprio repositório do início ao fim da disciplina. A POC pode ser escrita em Python ou JavaScript, em C# ou Java, em PHP ou em outra linguagem de sua preferência. O README de cada POC informa os comandos que executam o programa na máquina de quem corrige.

## Entregas por aula

| Aula | Tema | O que a entrega decide | ADR | POC |
| --- | --- | --- | --- | --- |
| 1 | Estilos arquiteturais | Estrutura inicial do backend | `ADR-001` | Fechamento de pedido em camadas com frete como *plugin* |
| 2 | APIs | Contrato da API de Pedidos e integração com parceiros | `ADR-002` | API de Pedidos que cumpre o contrato OpenAPI |
| 3 | Serviços | Fronteiras de serviço, dono de cada dado e coordenação do pedido | `ADR-003` | SAGA do fechamento de pedido com falhas simuladas |
| 4 | Governança | Políticas comuns, local de cada política e observabilidade | `ADR-004` | *Gateway* com autenticação, escopo, limite e correlação |
| 5 | Eventos | Eventos do pedido, consumidores e efeito único | `ADR-005` | Produtor com *outbox* e consumidor idempotente com DLQ |
| 6 | Nuvem | Modelo de execução, topologia, implantação e recuperação | `ADR-006` | Implantação em contêiner com rollback ou função acionada por evento |

A página [Entregas por aula](incrementos.md) detalha os artefatos, a POC e os commits de cada entrega.

## Como fazer o trabalho

1. Leia o [contexto de comércio eletrônico](contexto-comercio-eletronico.md).
2. Crie o repositório e faça o primeiro commit seguindo a página [Repositório e commits no GitHub](repositorio-github.md).
3. Depois de cada aula, produza a entrega correspondente descrita em [Entregas por aula](incrementos.md) e marque-a com a tag `entrega-N`.
4. Use os [modelos de entrega](modelos-de-entrega.md) para escrever cenários, contratos, ADRs e evidências.
5. Antes de enviar, confira o [mapa de cobertura da disciplina](cobertura-da-disciplina.md) e os [critérios de avaliação](criterios-de-avaliacao.md).
6. Crie a tag `entrega-final` e envie o endereço do repositório na atividade da disciplina no ambiente virtual.

## Regras do trabalho

- O repositório é público e pertence à sua conta no GitHub.
- Cada artefato listado em uma entrega recebe pelo menos um commit próprio.
- A POC de cada entrega executa com os comandos escritos no README dela e guarda a saída da execução em `evidencia.md`.
- Código das ODAs e dos exemplos do portal pode ser reaproveitado na POC quando for adaptado ao caso da Loja Aurora e a origem for citada no README da POC.
- Uma decisão anterior pode mudar quando uma entrega nova trouxer um motivo. A mudança é feita com um ADR novo que substitui o antigo. O ADR antigo permanece no repositório com o estado "substituída".

Os termos novos estão no [glossário](../referencia/glossario.md) e os padrões citados nas entregas estão no [catálogo de padrões](../referencia/catalogo-de-padroes.md).
