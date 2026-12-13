# Mapa de cobertura da disciplina

As tabelas desta página ligam cada assunto dos seis módulos ao artefato ou à prova de conceito do projeto integrador que o aplica. Todos os assuntos de Conceitos e de Padrões e decisões aparecem em pelo menos uma entrega. O caso real estudado em cada módulo é citado no ADR da entrega correspondente. Os nomes de arquivo seguem a página [Entregas por aula](incrementos.md).

## Módulo 1 e entrega 1

| Assunto do módulo | Página do módulo | Onde é aplicado |
| --- | --- | --- |
| Mapa dos estilos arquiteturais | [Conceitos](../modulo-1-visao-geral/conceitos.md) | `comparacao-de-estilos.md` |
| Comparação dos quatro estilos | [Padrões e decisões](../modulo-1-visao-geral/padroes-e-decisoes.md) | `comparacao-de-estilos.md` |
| Camadas e regra na camada de domínio | [Padrões e decisões](../modulo-1-visao-geral/padroes-e-decisoes.md) | `estrutura.md` e POC |
| Camadas lógicas e camadas físicas | [Padrões e decisões](../modulo-1-visao-geral/padroes-e-decisoes.md) | `estrutura.md` |
| *Pipes and filters* | [Padrões e decisões](../modulo-1-visao-geral/padroes-e-decisoes.md) | Importação do catálogo em `estrutura.md` |
| Microkernel e formas de implantação dos *plugins* | [Padrões e decisões](../modulo-1-visao-geral/padroes-e-decisoes.md) | Frete como *plugin* na POC |
| Monólito modular | [Padrões e decisões](../modulo-1-visao-geral/padroes-e-decisoes.md) | `estrutura.md` e POC |
| Cenários de atributos de qualidade | [Atributos de qualidade](../referencia/atributos-de-qualidade.md) | `cenarios-de-qualidade.md` |
| Registro da escolha em ADR | [Padrões e decisões](../modulo-1-visao-geral/padroes-e-decisoes.md) | `ADR-001` |
| Prime Video | [Casos reais](../modulo-1-visao-geral/casos-reais.md) | Argumento do `ADR-001` |
| ODAs 01 e 02 | [Portal das ODAs](https://aulas-marco.github.io/odas-arquitetura-software/) | POC da entrega 1 |

## Módulo 2 e entrega 2

| Assunto do módulo | Página do módulo | Onde é aplicado |
| --- | --- | --- |
| API como fronteira de colaboração | [Conceitos](../modulo-2-apis/conceitos.md) | `consumidores.md` e `adaptadores.md` |
| Necessidades de cada tipo de consumidor | [Conceitos](../modulo-2-apis/conceitos.md) | `consumidores.md` |
| Semântica do HTTP com recursos e erros | [Conceitos](../modulo-2-apis/conceitos.md) | `openapi.yaml` e `mapa-de-erros.md` |
| Restrições REST de Fielding | [Conceitos](../modulo-2-apis/conceitos.md) | `estilos-de-api.md` |
| Estilos gRPC, GraphQL e WebSocket | [Exemplo arquitetural](../modulo-2-apis/exemplo-arquitetural.md) | `estilos-de-api.md` |
| Contrato verificável e evolução | [Conceitos](../modulo-2-apis/conceitos.md) | `evolucao-do-contrato.md` e teste de contrato da POC |
| Tipos de API para web e móvel | [Padrões e decisões](../modulo-2-apis/padroes-e-decisoes.md) | `consumidores.md` |
| Tipos de API para nuvem e integração | [Padrões e decisões](../modulo-2-apis/padroes-e-decisoes.md) | `consumidores.md` e `adaptadores.md` |
| Tipos de API multicanal e IoT | [Padrões e decisões](../modulo-2-apis/padroes-e-decisoes.md) | `consumidores.md` |
| Plataforma de APIs e agenda do arquiteto | [Padrões e decisões](../modulo-2-apis/padroes-e-decisoes.md) | `plataforma-de-apis.md` |
| *Gateway* e adaptador de sistema externo | [Exemplo arquitetural](../modulo-2-apis/exemplo-arquitetural.md) | `adaptadores.md` |
| Idempotência na criação de recurso | [Estudo de caso](../modulo-2-apis/estudo-de-caso.md) | `Idempotency-Key` na POC |
| API do Twitter | [Casos reais](../modulo-2-apis/casos-reais.md) | Argumento do `ADR-002` |
| ODAs 03 e 04 com a oficina do módulo | [Oficina de ferramentas](../modulo-2-apis/oficina-de-ferramentas.md) | POC da entrega 2 |

## Módulo 3 e entrega 3

| Assunto do módulo | Página do módulo | Onde é aplicado |
| --- | --- | --- |
| Capacidade de negócio e *bounded context* | [Conceitos](../modulo-3-servicos/conceitos.md) | `fronteiras.md` |
| Coesão e acoplamento | [Conceitos](../modulo-3-servicos/conceitos.md) | `fronteiras.md` |
| Fronteira lógica e fronteira física | [Conceitos](../modulo-3-servicos/conceitos.md) | `fronteiras.md` |
| Serviço e microsserviço | [Conceitos](../modulo-3-servicos/conceitos.md) | `fronteiras.md` |
| Propriedade dos dados | [Conceitos](../modulo-3-servicos/conceitos.md) | `propriedade-de-dados.md` |
| Falha parcial | [Conceitos](../modulo-3-servicos/conceitos.md) | `resiliencia.md` e POC |
| Consistência e partição | [Conceitos](../modulo-3-servicos/conceitos.md) | `consistencia.md` |
| Orçamento de falha e prazo de espera | [Padrões e decisões](../modulo-3-servicos/padroes-e-decisoes.md) | `resiliencia.md` |
| Nova tentativa, disjuntor e resposta alternativa | [Padrões e decisões](../modulo-3-servicos/padroes-e-decisoes.md) | `resiliencia.md` e POC |
| Teorema CAP e resolução de conflitos | [Padrões e decisões](../modulo-3-servicos/padroes-e-decisoes.md) | `consistencia.md` |
| SAGA com coreografia ou orquestração | [Padrões e decisões](../modulo-3-servicos/padroes-e-decisoes.md) | `saga-fechamento-pedido.md` e POC |
| CQRS | [Padrões e decisões](../modulo-3-servicos/padroes-e-decisoes.md) | `consistencia.md` |
| Monólito modular, macrosserviços e microsserviços | [Padrões e decisões](../modulo-3-servicos/padroes-e-decisoes.md) | `fronteiras.md` |
| Banco por serviço e persistência poliglota | [Padrões e decisões](../modulo-3-servicos/padroes-e-decisoes.md) | `propriedade-de-dados.md` |
| *Event sourcing* | [Padrões e decisões](../modulo-3-servicos/padroes-e-decisoes.md) | `consistencia.md` |
| Chassi arquitetural e padrão estrangulador | [Padrões e decisões](../modulo-3-servicos/padroes-e-decisoes.md) | `migracao.md` |
| Netflix | [Casos reais](../modulo-3-servicos/casos-reais.md) | Argumento do `ADR-003` |
| ODAs 05 e 06 | [Portal das ODAs](https://aulas-marco.github.io/odas-arquitetura-software/) | POC da entrega 3 |

## Módulo 4 e entrega 4

| Assunto do módulo | Página do módulo | Onde é aplicado |
| --- | --- | --- |
| Governança em tempo de projeto e de execução | [Conceitos](../modulo-4-governanca/conceitos.md) | `politicas.md` |
| Política verificável | [Conceitos](../modulo-4-governanca/conceitos.md) | `politicas.md` e POC |
| Catálogo de serviços, *ownership* e versionamento | [Conceitos](../modulo-4-governanca/conceitos.md) | `catalogo-de-servicos.md` |
| *Gateway*, agregação e *backend for frontend* | [Conceitos](../modulo-4-governanca/conceitos.md) | `borda.md` |
| Autenticação com chave de API, OAuth 2.0 e JWT | [Conceitos](../modulo-4-governanca/conceitos.md) | `politicas.md` e POC |
| Escopo exigido pela rota | [Padrões e decisões](../modulo-4-governanca/padroes-e-decisoes.md) | Resposta `403` na POC |
| Códigos `401`, `403` e `429` | [Padrões e decisões](../modulo-4-governanca/padroes-e-decisoes.md) | POC |
| mTLS entre serviços | [Padrões e decisões](../modulo-4-governanca/padroes-e-decisoes.md) | `politicas.md` |
| Limite por origem e por consumidor | [Padrões e decisões](../modulo-4-governanca/padroes-e-decisoes.md) | `politicas.md` e resposta `429` na POC |
| Custo e risco da telemetria | [Padrões e decisões](../modulo-4-governanca/padroes-e-decisoes.md) | `observabilidade.md` |
| Locais da política com chassi, *sidecar* e *service mesh* | [Conceitos](../modulo-4-governanca/conceitos.md) | `locais-da-politica.md` |
| Configuração externalizada e segredo | [Padrões e decisões](../modulo-4-governanca/padroes-e-decisoes.md) | `politicas.md` |
| Versões diferentes do chassi | [Padrões e decisões](../modulo-4-governanca/padroes-e-decisoes.md) | `locais-da-politica.md` |
| Balanceamento e verificação de saúde passiva | [Padrões e decisões](../modulo-4-governanca/padroes-e-decisoes.md) | `borda.md` |
| Resposta alternativa e *cache* no *gateway* | [Padrões e decisões](../modulo-4-governanca/padroes-e-decisoes.md) | `borda.md` |
| Correlação e rastreamento distribuído | [Padrões e decisões](../modulo-4-governanca/padroes-e-decisoes.md) | `observabilidade.md` e POC |
| *Logs*, métricas, *traces* e SLO | [Conceitos](../modulo-4-governanca/conceitos.md) | `observabilidade.md` |
| Knight Capital | [Casos reais](../modulo-4-governanca/casos-reais.md) | Argumento do `ADR-004` |
| ODAs 07 e 08 | [Portal das ODAs](https://aulas-marco.github.io/odas-arquitetura-software/) | POC da entrega 4 |

## Módulo 5 e entrega 5

| Assunto do módulo | Página do módulo | Onde é aplicado |
| --- | --- | --- |
| Estilo orientado por eventos com produtor, consumidor e intermediário | [Conceitos](../modulo-5-eventos/conceitos.md) | `eventos.md` |
| Evento, comando e mensagem | [Conceitos](../modulo-5-eventos/conceitos.md) | `eventos.md` |
| Contrato do evento | [Conceitos](../modulo-5-eventos/conceitos.md) | `contrato-pedido-confirmado.yaml` |
| *Broker* e *mediator* | [Conceitos](../modulo-5-eventos/conceitos.md) | `topologia.md` |
| Fila, tópico e *log* distribuído | [Conceitos](../modulo-5-eventos/conceitos.md) | `topologia.md` |
| Partição, grupo de consumidores e atraso | [Conceitos](../modulo-5-eventos/conceitos.md) | `topologia.md` e POC |
| Tempo e consistência eventual | [Conceitos](../modulo-5-eventos/conceitos.md) | `entrega-confiavel.md` |
| Entrega pelo menos uma vez e idempotência | [Padrões e decisões](../modulo-5-eventos/padroes-e-decisoes.md) | `entrega-confiavel.md` e POC |
| *Payload* completo ou referência | [Padrões e decisões](../modulo-5-eventos/padroes-e-decisoes.md) | `eventos.md` |
| Ordem de entrega por chave | [Padrões e decisões](../modulo-5-eventos/padroes-e-decisoes.md) | `topologia.md` |
| Esquema, compatibilidade e evolução | [Padrões e decisões](../modulo-5-eventos/padroes-e-decisoes.md) | `contrato-pedido-confirmado.yaml` |
| DLQ e atraso do grupo | [Padrões e decisões](../modulo-5-eventos/padroes-e-decisoes.md) | `topologia.md` e POC |
| *Outbox* e *inbox* | [Padrões e decisões](../modulo-5-eventos/padroes-e-decisoes.md) | `entrega-confiavel.md` e POC |
| RabbitMQ, Kafka, ActiveMQ e serviços gerenciados | [Padrões e decisões](../modulo-5-eventos/padroes-e-decisoes.md) | `tecnologia.md` |
| LinkedIn | [Casos reais](../modulo-5-eventos/casos-reais.md) | Argumento do `ADR-005` |
| ODAs 09 e 10 | [Portal das ODAs](https://aulas-marco.github.io/odas-arquitetura-software/) | POC da entrega 5 |

## Módulo 6 e entrega 6

| Assunto do módulo | Página do módulo | Onde é aplicado |
| --- | --- | --- |
| Nuvem como modelo operacional e os quatro modelos de serviço | [Conceitos](../modulo-6-nuvem/conceitos.md) | `modelo-de-execucao.md` |
| Serviços gerenciados e funções | [Conceitos](../modulo-6-nuvem/conceitos.md) | `modelo-de-execucao.md` e opção B da POC |
| Região, zona e fronteiras de falha | [Conceitos](../modulo-6-nuvem/conceitos.md) | `topologia.md` |
| Imagem, contêiner e orquestração | [Conceitos](../modulo-6-nuvem/conceitos.md) | Opção A da POC |
| Estado desejado com prontidão e vitalidade | [Conceitos](../modulo-6-nuvem/conceitos.md) | `deployment.yaml` da opção A |
| Entrega contínua de contêineres | [Conceitos](../modulo-6-nuvem/conceitos.md) | `entrega-e-iac.md` |
| Infraestrutura como código | [Conceitos](../modulo-6-nuvem/conceitos.md) | `entrega-e-iac.md` |
| Doze fatores e estado fora da réplica | [Padrões e decisões](../modulo-6-nuvem/padroes-e-decisoes.md) | `doze-fatores.md` |
| Configuração e segredo fora do código | [Padrões e decisões](../modulo-6-nuvem/padroes-e-decisoes.md) | `doze-fatores.md` |
| Modelo de execução e função disparada por evento | [Padrões e decisões](../modulo-6-nuvem/padroes-e-decisoes.md) | `modelo-de-execucao.md` e opção B da POC |
| Gatilho de fila, *fan-out* e DLQ na fila | [Padrões e decisões](../modulo-6-nuvem/padroes-e-decisoes.md) | Opção B da POC |
| Emulador local da AWS | [Padrões e decisões](../modulo-6-nuvem/padroes-e-decisoes.md) | Opção B da POC |
| Elasticidade e escalabilidade | [Padrões e decisões](../modulo-6-nuvem/padroes-e-decisoes.md) | `capacidade.md` |
| Resiliência, *rollout* e *rollback* | [Padrões e decisões](../modulo-6-nuvem/padroes-e-decisoes.md) | `runbook.md` e opção A da POC |
| Swarm ou Kubernetes | [Padrões e decisões](../modulo-6-nuvem/padroes-e-decisoes.md) | `entrega-e-iac.md` |
| Estratégia de entrega e infraestrutura como código | [Padrões e decisões](../modulo-6-nuvem/padroes-e-decisoes.md) | `entrega-e-iac.md` |
| Custo e *lock-in* | [Padrões e decisões](../modulo-6-nuvem/padroes-e-decisoes.md) | `custo-e-modernizacao.md` |
| Os seis Rs da modernização | [Padrões e decisões](../modulo-6-nuvem/padroes-e-decisoes.md) | `custo-e-modernizacao.md` |
| iFood | [Casos reais](../modulo-6-nuvem/casos-reais.md) | Argumento em `custo-e-modernizacao.md` e no `ADR-006` |
| ODAs 11, 12 e 13 | [Portal das ODAs](https://aulas-marco.github.io/odas-arquitetura-software/) | POC da entrega 6 |
