# Entregas por aula

Cada aula da disciplina corresponde a uma entrega do projeto da [Loja Aurora](contexto-comercio-eletronico.md). Cada entrega fica em uma pasta própria do repositório e os ADRs de todas as entregas ficam juntos na pasta `adr/`. A estrutura completa do repositório e os comandos do Git estão em [Repositório e commits no GitHub](repositorio-github.md).

Todas as entregas seguem o mesmo formato com as cinco partes descritas abaixo.

- **Pergunta da aula:** a decisão de arquitetura que a entrega responde.
- **Artefatos:** os arquivos que a pasta da entrega precisa conter.
- **Prova de conceito:** o programa que executa a decisão principal e a evidência que a execução deixa em `evidencia.md`.
- **Conteúdo exercitado:** os assuntos do módulo que a entrega aplica, detalhados no [mapa de cobertura](cobertura-da-disciplina.md).
- **Commits e tag:** as mensagens de commit esperadas e a tag que marca a entrega concluída.

## Entrega 1 · Estilos arquiteturais {#entrega-1}

### Pergunta da aula

Qual estrutura inicial organiza as oito capacidades da Loja Aurora e atende aos atributos de qualidade que mais pesam no caso?

### Artefatos

Pasta `entrega-1-estilos/`:

- `contexto.md` com o diagrama de contexto em Mermaid da Loja Aurora com os atores e os sistemas externos, seguido da tabela das oito capacidades.
- `cenarios-de-qualidade.md` com quatro cenários no [formato de seis partes](../referencia/atributos-de-qualidade.md) para disponibilidade no pico, consistência do estoque, evolução de contrato e modificabilidade.
- `comparacao-de-estilos.md` com a comparação dos estilos camadas, *pipes and filters*, microkernel e monólito modular diante dos quatro cenários. O arquivo registra a consequência negativa de cada estilo.
- `estrutura.md` com o diagrama de módulos da estrutura escolhida e as dependências permitidas entre eles. O mesmo arquivo descreve a importação diária do catálogo do fornecedor como uma sequência de filtros.
- `adr/ADR-001-estilo-inicial.md` com a decisão sobre o estilo inicial. O ADR usa o caso do Prime Video, estudado em [Casos reais do Módulo 1](../modulo-1-visao-geral/casos-reais.md), como argumento a favor ou contra a decisão.

### Prova de conceito

Implemente o caso de uso "fechar pedido" em um monólito modular organizado em camadas. A regra que recusa pedido sem itens ou com quantidade acima do estoque fica na camada de domínio. Um teste automatizado prova essa regra sem banco de dados. O cálculo de frete funciona como *plugin* de um núcleo com dois *plugins* registrados, um para retirada na loja e outro para transportadora com tabela fixa. A evidência mostra a saída dos testes e um pedido calculado com cada *plugin*.

As ODAs [01](https://aulas-marco.github.io/odas-arquitetura-software/oda-01/) e [02](https://aulas-marco.github.io/odas-arquitetura-software/oda-02/) trazem programas de referência para camadas, monólito modular e microkernel.

### Conteúdo exercitado

- Estilos arquiteturais e características de cada estilo
- Camadas e regra de negócio na camada de domínio
- *Pipes and filters*
- Microkernel e monólito modular
- Cenários de atributos de qualidade
- Registro da escolha em ADR

### Commits e tag

```text
docs(entrega-1): contexto e capacidades da Loja Aurora
docs(entrega-1): cenários de qualidade
docs(entrega-1): comparação de estilos
docs(entrega-1): estrutura inicial e importação do catálogo
docs(adr): ADR-001 estilo inicial
feat(entrega-1): POC de fechamento de pedido em camadas com frete como plugin
test(entrega-1): testes da regra de pedido e evidência
```

Tag `entrega-1`.

## Entrega 2 · APIs {#entrega-2}

### Pergunta da aula

Como o site, o aplicativo e o marketplace parceiro conversam com a Loja Aurora sem depender do modelo interno da plataforma? Esta entrega parte das capacidades e da estrutura definidas na entrega 1.

### Artefatos

Pasta `entrega-2-apis/`:

- `consumidores.md` com uma tabela que relaciona cada consumidor ao tipo de API do [Módulo 2](../modulo-2-apis/padroes-e-decisoes.md) e às necessidades dele. A tabela inclui o site e o aplicativo móvel, o marketplace parceiro e o *webhook* do provedor de pagamento. Também inclui a transportadora e os coletores de código de barras do centro de distribuição.
- `estilos-de-api.md` com a comparação dos estilos REST, gRPC, GraphQL e WebSocket. A comparação usa três necessidades da Loja Aurora, que são a vitrine do aplicativo, o acompanhamento do pedido em tempo real e a consulta interna de estoque.
- `openapi.yaml` com o contrato OpenAPI 3 da API de Pedidos. O contrato descreve a criação com o cabeçalho `Idempotency-Key` e também a consulta por identificador e o cancelamento. As respostas de erro `400`, `404` e `409` e as respostas `422` e `503` usam o formato de detalhe de problema.
- `mapa-de-erros.md` com a separação entre erro de negócio, indisponibilidade temporária e mensagem inválida. O arquivo indica o código HTTP de cada caso.
- `adaptadores.md` com o adaptador do provedor de pagamento e o da transportadora. O arquivo mostra como cada modelo externo é traduzido para a linguagem da Loja Aurora.
- `evolucao-do-contrato.md` com a regra de versionamento e compatibilidade que teria evitado o incidente da versão antiga do aplicativo.
- `plataforma-de-apis.md` com a ferramenta escolhida para cada parte da plataforma de APIs, do desenho e da documentação até o teste, a publicação e a descoberta.
- `adr/ADR-002-estilo-de-api.md` com a decisão sobre o estilo de API e a fronteira de adaptação. O ADR usa o caso da API do Twitter, estudado em [Casos reais do Módulo 2](../modulo-2-apis/casos-reais.md).

### Prova de conceito

Implemente a API de Pedidos que cumpre o `openapi.yaml`. A evidência registra os três resultados listados abaixo.

- A validação do contrato com uma ferramenta de *lint* como o Spectral.
- Um teste automatizado que compara as respostas da API ao contrato.
- A repetição de uma criação com a mesma `Idempotency-Key`, que devolve o mesmo pedido sem criar outro.

As ODAs [03](https://aulas-marco.github.io/odas-arquitetura-software/oda-03/) e [04](https://aulas-marco.github.io/odas-arquitetura-software/oda-04/) e a [oficina do Módulo 2](../modulo-2-apis/oficina-de-ferramentas.md) trazem programas de referência para os quatro estilos de API e para o teste de contrato.

### Conteúdo exercitado

- API como fronteira de colaboração e semântica do HTTP
- Recursos, representações, erros e restrições REST
- Estilos de API REST, gRPC, GraphQL e WebSocket
- Tipos de API por consumidor
- Contrato verificável e evolução do contrato
- Adaptador para sistemas externos e idempotência
- Plataforma de APIs

### Commits e tag

```text
docs(entrega-2): consumidores e tipos de API
docs(entrega-2): comparação de estilos de API
feat(entrega-2): contrato OpenAPI da API de Pedidos
docs(entrega-2): mapa de erros
docs(entrega-2): adaptadores de pagamento e transportadora
docs(entrega-2): evolução do contrato e plataforma de APIs
docs(adr): ADR-002 estilo de API e fronteira de adaptação
feat(entrega-2): POC da API de Pedidos
test(entrega-2): teste de contrato, idempotência e evidência
```

Tag `entrega-2`.

## Entrega 3 · Serviços {#entrega-3}

### Pergunta da aula

Onde ficam as fronteiras de serviço e de dados da Loja Aurora e como o fechamento de pedido se comporta quando uma das partes falha? Esta entrega parte dos contratos da entrega 2.

### Artefatos

Pasta `entrega-3-servicos/`:

- `fronteiras.md` com o caminho que vai das capacidades até os *bounded contexts* e os serviços. O arquivo justifica coesão e acoplamento e escolhe entre monólito modular, macrosserviços e microsserviços. Também traz o diagrama de contêineres em Mermaid.
- `propriedade-de-dados.md` com o dono de cada dado e a aplicação do banco por serviço. O arquivo escolhe a tecnologia de persistência do catálogo, do carrinho, do pedido e do estoque.
- `saga-fechamento-pedido.md` com os passos e as compensações da SAGA do fechamento de pedido. O arquivo mostra os estados intermediários e escolhe entre coreografia e orquestração.
- `resiliencia.md` com o orçamento de falha das chamadas ao provedor de pagamento e à transportadora. O arquivo define o prazo de espera e a nova tentativa com espera exponencial e chave de idempotência. Também define o disjuntor e a resposta alternativa aceita em cada chamada.
- `consistencia.md` com o comportamento do estoque durante uma partição de rede segundo o teorema CAP e a regra que resolve conflitos depois dela. O arquivo também avalia CQRS para a consulta "meus pedidos" e *event sourcing* para o histórico do pedido.
- `migracao.md` com o uso do padrão estrangulador para retirar capacidades da aplicação atual e com o chassi comum dos serviços novos.
- `adr/ADR-003-fronteiras-e-coordenacao.md` com a decisão sobre fronteiras e coordenação. O ADR usa o caso da Netflix, estudado em [Casos reais do Módulo 3](../modulo-3-servicos/casos-reais.md).

### Prova de conceito

Implemente a SAGA orquestrada do fechamento de pedido com estoque e pagamento simulados em memória. A evidência registra os quatro cenários listados abaixo.

- Pedido confirmado.
- Pagamento recusado com a reserva de estoque liberada.
- Provedor de pagamento indisponível com novas tentativas até o disjuntor abrir.
- Compensação que falha e deixa o pedido no estado `requer_intervencao`.

As ODAs [05](https://aulas-marco.github.io/odas-arquitetura-software/oda-05/) e [06](https://aulas-marco.github.io/odas-arquitetura-software/oda-06/) trazem programas de referência para resiliência, SAGA e CQRS.

### Conteúdo exercitado

- Capacidade de negócio e *bounded context*
- Coesão, acoplamento e fronteira lógica ou física
- Monólito modular, macrosserviços e microsserviços
- Banco por serviço e persistência poliglota
- Falha parcial e resiliência da chamada síncrona
- Consistência entre serviços e teorema CAP
- SAGA, CQRS e *event sourcing*
- Padrão estrangulador e chassi arquitetural

### Commits e tag

```text
docs(entrega-3): fronteiras de serviço e diagrama de contêineres
docs(entrega-3): propriedade de dados
docs(entrega-3): SAGA do fechamento de pedido
docs(entrega-3): resiliência das chamadas externas
docs(entrega-3): consistência, CQRS e event sourcing
docs(entrega-3): migração com estrangulador
docs(adr): ADR-003 fronteiras e coordenação
feat(entrega-3): POC da SAGA do fechamento de pedido
test(entrega-3): cenários de falha e evidência
```

Tag `entrega-3`.

## Entrega 4 · Governança {#entrega-4}

### Pergunta da aula

Que políticas valem para todos os serviços da Loja Aurora, onde cada uma é aplicada e que evidência mostra que ela está em vigor? Esta entrega parte dos contratos da entrega 2 e dos serviços da entrega 3.

### Artefatos

Pasta `entrega-4-governanca/`:

- `politicas.md` com o catálogo de políticas, em que cada política tem dono e local de aplicação, além da exceção e do prazo de revisão. O catálogo cobre a chave de API do marketplace e o JWT com escopo do aplicativo. Cobre também a autorização de domínio dentro do serviço, o limite de tráfego por consumidor, o mTLS entre serviços e o segredo fora do código.
- `locais-da-politica.md` com a comparação dos locais de aplicação para as políticas do catálogo. Os locais comparados são o *gateway* e o *backend for frontend*, o chassi, o *sidecar* e o *service mesh*.
- `borda.md` com o desenho do *gateway* e do *backend for frontend* do aplicativo. O desenho inclui agregação de respostas e balanceamento com verificação de saúde passiva. Também inclui o *cache* do catálogo e a resposta alternativa.
- `catalogo-de-servicos.md` com o dono, a versão e o contrato de cada API e com as regras de versionamento.
- `observabilidade.md` com o padrão de *logs* estruturados com correlação, as métricas e os *traces*. O arquivo define um SLO do fechamento de pedido com o orçamento de erro e avalia o custo da telemetria.
- `adr/ADR-004-local-das-politicas.md` com a decisão sobre onde cada política é aplicada. O ADR usa o caso da Knight Capital, estudado em [Casos reais do Módulo 4](../modulo-4-governanca/casos-reais.md).

### Prova de conceito

Coloque um *gateway* na frente da API de Pedidos da entrega 2, que pode ser um *gateway* mínimo escrito por você ou uma ferramenta pronta como Kong, Nginx ou Ocelot. A evidência registra as três observações da lista abaixo, obtidas com chamadas feitas por `curl` ou por um cliente HTTP como o Bruno.

- A resposta `401` sem credencial e a `403` sem o escopo exigido.
- A resposta `429` acima do limite de tráfego e a `200` com credencial válida.
- O mesmo identificador de correlação no *log* do *gateway* e no *log* da API.

As ODAs [07](https://aulas-marco.github.io/odas-arquitetura-software/oda-07/) e [08](https://aulas-marco.github.io/odas-arquitetura-software/oda-08/) trazem programas de referência com *gateway* mínimo, Kong e Jaeger.

### Conteúdo exercitado

- Governança em tempo de projeto e em tempo de execução
- Política verificável, catálogo de serviços, *ownership* e versionamento
- Segurança na borda com chave de API, JWT, escopo e mTLS
- Limites de tráfego e códigos `401`, `403` e `429`
- Locais da política, configuração externalizada e segredo
- Resiliência na borda com balanceamento, verificação passiva e *cache*
- Correlação e rastreamento distribuído
- *Logs*, métricas e *traces*
- SLO e orçamento de erro

### Commits e tag

```text
docs(entrega-4): catálogo de políticas
docs(entrega-4): comparação dos locais da política
docs(entrega-4): desenho da borda
docs(entrega-4): catálogo de serviços e versionamento
docs(entrega-4): observabilidade e SLO
docs(adr): ADR-004 local das políticas
feat(entrega-4): POC do gateway com autenticação, escopo e limite
test(entrega-4): respostas da borda, correlação e evidência
```

Tag `entrega-4`.

## Entrega 5 · Eventos {#entrega-5}

### Pergunta da aula

Que fatos do pedido devem ser publicados como eventos, quem reage a eles e como garantir efeito único quando uma mensagem chega duas vezes? Esta entrega parte das fronteiras da entrega 3 e das políticas da entrega 4.

### Artefatos

Pasta `entrega-5-eventos/`:

- `eventos.md` com o catálogo de eventos do pedido, separando evento, comando e mensagem. O arquivo informa o produtor e os consumidores de cada evento e decide entre *payload* completo e referência.
- `contrato-pedido-confirmado.yaml` com o contrato do evento `PedidoConfirmado.v1` em AsyncAPI ou JSON Schema, acompanhado da regra de compatibilidade para a versão seguinte.
- `topologia.md` com a escolha entre *broker* e *mediator* e entre fila, tópico e *log* distribuído. O arquivo define a chave de partição e os grupos de consumidores de Nota fiscal, Notificações e Entrega. Também define a ordem por chave e a DLQ com o acompanhamento do atraso do grupo.
- `entrega-confiavel.md` com o *outbox* no serviço de Pedidos e o *inbox* com idempotência nos consumidores. O arquivo explica também a consistência eventual que o cliente percebe no aplicativo.
- `tecnologia.md` com a comparação entre RabbitMQ, Kafka, ActiveMQ e um serviço gerenciado para a Loja Aurora.
- `adr/ADR-005-mensageria.md` com a decisão sobre a mensageria. O ADR usa o caso do LinkedIn, estudado em [Casos reais do Módulo 5](../modulo-5-eventos/casos-reais.md).

### Prova de conceito

Implemente o produtor com *outbox* e um consumidor idempotente que solicita a nota fiscal ao emissor simulado. O programa pode usar uma fila em memória ou um *broker* real como Kafka ou RabbitMQ. A evidência registra a saída do programa nos três cenários da lista abaixo, executados em sequência.

- A mesma mensagem entregue duas vezes gera uma única solicitação de nota fiscal.
- Uma mensagem inválida vai para a DLQ depois do número de tentativas configurado.
- O atraso do grupo de consumidores volta a zero depois do desvio para a DLQ.

As ODAs [09](https://aulas-marco.github.io/odas-arquitetura-software/oda-09/) e [10](https://aulas-marco.github.io/odas-arquitetura-software/oda-10/) trazem programas de referência com tópico em memória e com Kafka.

### Conteúdo exercitado

- Estilo orientado por eventos
- Evento, comando, mensagem e contrato do evento
- *Broker* e *mediator*
- Fila, tópico e *log* distribuído com partição e grupo de consumidores
- Entrega pelo menos uma vez e idempotência
- Ordem por chave e evolução de esquema
- DLQ, *outbox* e *inbox*
- Consistência eventual e escolha da tecnologia de mensageria

### Commits e tag

```text
docs(entrega-5): catálogo de eventos
feat(entrega-5): contrato do evento PedidoConfirmado.v1
docs(entrega-5): topologia de mensageria
docs(entrega-5): outbox, inbox e consistência eventual
docs(entrega-5): comparação de tecnologias de mensageria
docs(adr): ADR-005 mensageria
feat(entrega-5): POC de outbox e consumidor idempotente
test(entrega-5): reentrega, DLQ e evidência
```

Tag `entrega-5`.

## Entrega 6 · Nuvem {#entrega-6}

### Pergunta da aula

Como a Loja Aurora roda na nuvem, atende ao pico da Black Friday e volta ao estado anterior quando uma atualização falha? Esta entrega parte dos serviços da entrega 3 e da mensageria da entrega 5.

### Artefatos

Pasta `entrega-6-nuvem/`:

- `modelo-de-execucao.md` com o modelo escolhido para cada serviço entre IaaS e PaaS, contêiner orquestrado, função e serviço gerenciado. O arquivo traz a responsabilidade que fica com a Loja Aurora em cada modelo. Inclui uma função acionada por evento que gera as miniaturas das imagens de produto com fila, *fan-out* e DLQ declarados.
- `topologia.md` com o diagrama de implantação em Mermaid, as regiões e zonas usadas e as fronteiras de falha.
- `doze-fatores.md` com o estado do carrinho fora da réplica e com a configuração e o segredo fora do código.
- `capacidade.md` com o plano de elasticidade para 120 pedidos por minuto e o limite de escala de cada serviço.
- `entrega-e-iac.md` com a esteira de entrega dos contêineres e a estratégia de *rollout* e *rollback*. O arquivo escolhe a ferramenta de infraestrutura como código e decide entre Swarm e Kubernetes.
- `custo-e-modernizacao.md` com a estimativa de custo e o risco de *lock-in*. O arquivo indica qual dos seis Rs da modernização se aplica a cada parte da aplicação atual e usa o caso do iFood, estudado em [Casos reais do Módulo 6](../modulo-6-nuvem/casos-reais.md).
- `runbook.md` com o procedimento para uma atualização bloqueada e para o *rollback*.
- `adr/ADR-006-implantacao.md` com a decisão sobre o modelo de execução e a implantação.

### Prova de conceito

Escolha uma das duas opções abaixo.

- **Opção A, contêiner.** Escreva o `Dockerfile` da API de Pedidos e um `deployment.yaml` com duas réplicas, `maxUnavailable: 0` e as verificações de prontidão e vitalidade. Execute em kind, minikube ou Docker Desktop. A evidência mostra um Pod apagado e recriado, uma atualização com imagem inexistente bloqueada e o `rollout undo`.
- **Opção B, função acionada por evento.** Simule armazenamento de objetos, fila e função com o Moto em Python ou com outra biblioteca de simulação. A evidência mostra o envio de uma imagem que gera a miniatura e a mesma notificação entregue a duas filas. Também mostra a mensagem que falha indo para a DLQ.

As ODAs [11](https://aulas-marco.github.io/odas-arquitetura-software/oda-11/), [12](https://aulas-marco.github.io/odas-arquitetura-software/oda-12/) e [13](https://aulas-marco.github.io/odas-arquitetura-software/oda-13/) trazem programas de referência para as duas opções.

### Conteúdo exercitado

- Modelos de serviço, serviços gerenciados e funções
- Região, zona e fronteiras de falha
- Imagem, contêiner, orquestração e estado desejado
- Prontidão e vitalidade
- Doze fatores, estado fora da réplica e segredo fora do código
- Elasticidade e escalabilidade
- *Rollout*, *rollback* e entrega contínua de contêineres
- Infraestrutura como código e escolha entre Swarm e Kubernetes
- Custo, *lock-in* e os seis Rs da modernização

### Commits e tag

```text
docs(entrega-6): modelo de execução por serviço
docs(entrega-6): topologia de implantação
docs(entrega-6): doze fatores aplicados
docs(entrega-6): plano de capacidade
docs(entrega-6): entrega contínua e infraestrutura como código
docs(entrega-6): custo e modernização
docs(entrega-6): runbook de atualização bloqueada
docs(adr): ADR-006 modelo de execução e implantação
feat(entrega-6): POC de implantação
test(entrega-6): recuperação e evidência
docs: README final com índice das entregas
```

Tags `entrega-6` e `entrega-final`.
