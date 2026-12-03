# Conceitos

Os exemplos desta página usam a plataforma de uma rede hospitalar fictícia em que o Laboratório conclui a análise de uma amostra e o serviço **Resultados** registra que o resultado do exame está disponível para consulta. Esse fato interessa a outras capacidades da plataforma que não pertencem à equipe de Resultados.

**Faturamento** registra a cobrança administrativa do exame enquanto **Notificação** avisa o paciente de que o resultado está pronto para consulta. **Auditoria** guarda o histórico dos fatos para os relatórios enviados aos convênios que pagam os exames. Cada uma dessas capacidades tem equipe e banco próprios e reage ao mesmo fato sem que Resultados precise conhecê-las.

Os verbetes definem cada conceito pelo papel que ele cumpre na integração, sem depender de um produto específico. As ODAs [09](https://aulas-marco.github.io/odas-arquitetura-software/oda-09/) e [10](https://aulas-marco.github.io/odas-arquitetura-software/oda-10/) aplicam os mesmos conceitos num tópico particionado escrito em Python e num broker Apache Kafka.

![Resultados publica o evento do resultado laboratorial no broker. Faturamento, Notificação e Auditoria reagem com fila e banco próprios. Na faixa inferior, a página Conceitos leva às ODAs 09 e 10.](../assets/images/m05-caso-resultado-laboratorial.svg)

*Figura 1 — Caso da rede hospitalar usado nos exemplos da página. Fonte: curso.*

**Leitura textual da figura:** o Laboratório conclui a análise e Resultados publica o evento `ResultadoLaboratorialDisponibilizado.v1` no broker, que funciona como central de eventos da plataforma. Faturamento registra a cobrança enquanto Notificação avisa o paciente e Auditoria guarda o histórico, cada consumidor com fila e banco próprios. A faixa inferior mostra que a página Conceitos define o vocabulário do estilo que a ODA 09 aplica em Python e que a ODA 10 aplica no Apache Kafka executado com Docker.

Numa integração síncrona, quem chama espera a resposta de quem foi chamado, de modo que o desempenho e a disponibilidade de quem responde passam a limitar quem chamou. Antes da mudança descrita no estudo de caso do módulo, Resultados chamava Faturamento e Faturamento chamava Notificações dentro da mesma requisição HTTP. Uma queda do provedor de SMS de Notificações fazia Resultados parecer indisponível mesmo com o resultado já gravado no banco de Resultados.

![Na cadeia síncrona, a falha de Notificações volta até Resultados. Na publicação de evento, Resultados publica no broker e encerra o trabalho.](../assets/images/m05-sincrono-ou-evento.svg)

*Figura 2 — Cadeia síncrona e publicação de evento. Fonte: curso.*

**Leitura textual da figura:** na faixa superior, Resultados chama Faturamento e espera a resposta enquanto Faturamento chama Notificações e também espera a resposta antes de devolver a própria. Quando o provedor de SMS de Notificações está fora do ar, a falha volta pela cadeia inteira até Resultados. Na faixa inferior, Resultados publica o fato no broker e encerra o trabalho enquanto Faturamento reage no próprio ritmo. Notificações está indisponível e a mensagem destinada a ela aguarda na fila sem que Resultados perceba a falha.

## Estilo orientado por eventos

### Produtor, consumidor e intermediário

A **arquitetura orientada por eventos** é o estilo arquitetural em que componentes desacoplados colaboram reagindo a fatos publicados por outros componentes. O nome em inglês é *event-driven architecture* e a sigla usual é EDA. O estilo aparece em microsserviços, em plataformas de IoT e em processamento de dados em tempo real.

Três papéis compõem o estilo e organizam o vocabulário do módulo inteiro. O **produtor** publica um evento quando algo acontece no seu domínio e encerra o próprio trabalho logo depois da publicação. O **consumidor** recebe o evento e decide a própria reação sem consultar o produtor. O **intermediário** recebe a publicação e a faz chegar a quem tem interesse nela. Na rede hospitalar, Resultados é o produtor enquanto Faturamento e Notificação são consumidores e o broker é o intermediário.

![Resultados publica no intermediário, que entrega a Faturamento, a Notificação e a quantos consumidores existirem.](../assets/images/m05-papeis-produtor-intermediario-consumidor.svg)

*Figura 3 — Produtor, intermediário e consumidores. Fonte: curso.*

**Leitura textual da figura:** Resultados afirma o fato e publica no intermediário, que pode ser um broker ou um mediator conforme o desenho da integração. O intermediário faz a mensagem chegar a Faturamento e a Notificação. Uma caixa tracejada indica que pode haver nenhum, um ou vários consumidores. A frase final registra que o produtor não sabe quantos consumidores existem nem quais são.

### Propriedades e custos do estilo

Trocar chamadas diretas por publicação de eventos traz quatro propriedades com um custo associado a cada uma. Cada uma delas tem um custo que a equipe passa a assumir. O **desacoplamento** dispensa o produtor de conhecer os consumidores e retira a resposta imediata que uma chamada direta daria. A **escalabilidade** permite que o canal absorva um pico de publicações e obriga alguém a operar esse canal com monitoramento e capacidade.

A **flexibilidade** permite que um consumidor novo se inscreva sem mudar o produtor, desde que o contrato do evento tenha sido pensado para isso. A **resiliência** faz a queda de um consumidor não impedir a reação dos outros consumidores do mesmo fato. Esse ganho depende de alguém perceber que o consumidor parado acumula mensagens na própria fila.

![Quatro quadros com ganho e custo do desacoplamento, da escalabilidade, da flexibilidade e da resiliência no caso hospitalar.](../assets/images/m05-propriedades-e-custos.svg)

*Figura 4 — Quatro propriedades do estilo e o custo de cada uma. Fonte: curso.*

**Leitura textual da figura:** o quadro de desacoplamento mostra que Resultados não conhece os consumidores ao custo de perder a resposta imediata. O quadro de escalabilidade mostra o pico de resultados retido no canal ao custo de alguém operar esse canal. O quadro de flexibilidade mostra Auditoria entrando sem mudança em Resultados desde que o contrato preveja essa entrada. O quadro de resiliência mostra Notificação fora do ar enquanto Faturamento segue, desde que alguém perceba a fila parada.

## Evento, comando e mensagem

### Evento

Um **evento** descreve um fato de domínio que já aconteceu. O nome do evento costuma usar verbo no particípio e a linguagem do domínio. `ResultadoLaboratorialDisponibilizado.v1` afirma que o resultado de um exame ficou disponível num momento determinado, sem pedir autorização a nenhum interessado. O produtor responde por afirmar apenas o que sabe enquanto cada consumidor responde pela própria reação ao fato.

Se Faturamento estiver fora do ar quando o evento for publicado, o resultado continua disponível para o médico e o fato continua verdadeiro. A cobrança do exame E-101 acontece quando Faturamento voltar a consumir a própria fila.

![Resultados afirma o evento do resultado disponibilizado. Faturamento decide cobrar e Notificação decide avisar.](../assets/images/m05-evento-fato.svg)

*Figura 5 — Evento como fato no passado. Fonte: curso.*

**Leitura textual da figura:** Resultados conhece o fato e afirma `ResultadoLaboratorialDisponibilizado.v1`, com nome no particípio e na linguagem do domínio hospitalar. Faturamento decide cobrar e Notificação decide avisar. Uma terceira caixa mostra Faturamento fora do ar com a anotação de que o fato continua verdadeiro. A frase final registra que cada consumidor responde pela própria reação ao fato publicado por Resultados.

### Comando

Um **comando** expressa uma intenção dirigida a um destinatário que pode aceitar, recusar por pré-condição ou devolver uma falha. `GerarCobrancaDoExame` pede a Faturamento uma ação determinada e carrega a autoridade de quem a emitiu. Na rede hospitalar, quem tem autoridade para emitir esse comando é um processo que decide quando cobrar, como o coordenador de alta do paciente.

Publicar um comando num canal de mensageria pode ser apropriado em alguns fluxos, porém a semântica continua a de uma ordem com destinatário único. Confundir comando e evento produz consumidores que tratam uma ordem como informação histórica e produtores que passam a conhecer as regras dos destinatários. Essa confusão desloca para Resultados uma regra de cobrança que pertence à equipe de Faturamento.

![O coordenador de alta ordena GerarCobrancaDoExame a Faturamento, que pode aceitar, recusar ou devolver falha.](../assets/images/m05-comando-intencao.svg)

*Figura 6 — Comando como intenção dirigida. Fonte: curso.*

**Leitura textual da figura:** o coordenador de alta tem autoridade e ordena `GerarCobrancaDoExame`, um nome no imperativo com um único destinatário. Faturamento recebe o comando como destinatário único da ordem. A faixa inferior mostra as três respostas possíveis de Faturamento, que aceita e executa, recusa por pré-condição ou devolve uma falha.

### Mensagem

**Mensagem** é o termo de transporte que reúne os bytes que trafegam, os cabeçalhos, a chave usada no roteamento e a confirmação de entrega. Uma mensagem pode carregar um evento, um comando, um documento ou um sinal técnico. A separação entre os termos impede que a escolha de AMQP, de HTTP ou de um cliente Kafka determine o vocabulário do domínio.

Ao investigar por que uma entrega falhou, a equipe examina a mensagem com os seus cabeçalhos e a sua chave. Ao decidir quem responde por um contrato, a equipe examina o evento ou o comando que a mensagem carrega. Na rede hospitalar, a mensagem do resultado leva o tipo do evento no cabeçalho, o paciente P-01 como chave e o conteúdo do evento no corpo.

![Envelope com cabeçalhos de tipo e conteúdo, chave P-01 e corpo JSON do evento, ao lado dos quatro conteúdos possíveis de uma mensagem.](../assets/images/m05-mensagem-envelope.svg)

*Figura 7 — Mensagem como envelope de transporte. Fonte: curso.*

**Leitura textual da figura:** o envelope tem três partes. Os cabeçalhos trazem o tipo `ResultadoLaboratorialDisponibilizado.v1` e o tipo de conteúdo JSON. A chave é `P-01` e o corpo traz o JSON do evento com `event_id` igual a `evt-001` e `exam_id` igual a `E-101`. Ao lado, uma lista numerada indica que a mensagem pode carregar um evento ou um comando e também um documento ou um sinal técnico. A anotação final distingue quem investiga a entrega pela mensagem de quem responde pelo contrato do evento.

### Contrato do evento

O **contrato do evento** declara os campos que o produtor se compromete a publicar e o significado de cada um. O contrato de `ResultadoLaboratorialDisponibilizado.v1` tem cinco campos obrigatórios e não inclui o laudo. O campo `result_reference` aponta para o recurso que Resultados controla e cuja leitura exige autorização.

O campo `event_id` identifica a ocorrência enquanto o campo `exam_id` identifica o exame. Duas entregas da mesma ocorrência trazem o mesmo `event_id`, que é o campo usado pelo consumidor para reconhecer a duplicata. O campo `occurred_at` registra o momento do fato, que independe do horário em que cada consumidor recebe a sua cópia.

![Os cinco campos do contrato com exemplo e papel de cada um. Abaixo, duas entregas com o mesmo event_id revelam a duplicata.](../assets/images/m05-contrato-evento.svg)

*Figura 8 — Anatomia do contrato do resultado laboratorial. Fonte: curso.*

**Leitura textual da figura:** o painel escuro lista os cinco campos do contrato com um valor de exemplo em cada linha. O campo `event_id` com `evt-001` identifica esta ocorrência e o campo `occurred_at` registra o momento do fato em vez do momento da entrega. O campo `exam_id` com `E-101` identifica o exame enquanto `patient_id` com `P-01` serve de chave de partição no Kafka. O campo `result_reference` com `/resultados/E-101` aponta o laudo sem carregá-lo. Na faixa inferior, duas entregas trazem o mesmo `event_id` e o identificador repetido revela a duplicata ao consumidor.

### Primeiro evento publicado e consumido {#primeiro-evento-publicado-e-consumido}

O exemplo mais simples de mensageria no caso hospitalar tem um produtor, um tópico e um consumidor, sem partições extras nem grupos concorrentes. O programa `alo_mundo.py` da ODA 09 reproduz em Python o modelo de um tópico do Kafka com uma única partição, guardada numa lista na memória. Resultados publica o evento do exame E-101 enquanto Faturamento lê o evento, registra a cobrança e confirma a leitura com o *commit*.

```python
# codigo/oda-09/alo_mundo.py, linhas 14 a 29
    print("1. Resultados publica um evento")
    evento = novo_evento(1, "E-101", "P-01")
    registro = topico.publicar(evento["patient_id"], evento)
    for campo, valor in evento.items():
        print(f"   {campo:<17} {valor}")
    print(f"   gravado no tópico {topico.nome}, offset {registro.offset}")
    print(f"   eventos que Faturamento ainda não leu: {topico.atraso('faturamento')}")

    print("\n2. Faturamento lê o evento")
    for r in topico.ler("faturamento", 0):
        validar(r.valor)
        print(f"   recebeu o exame {r.valor['exam_id']} do paciente {r.valor['patient_id']} no offset {r.offset}")
        print(f"   registra a cobrança do exame {r.valor['exam_id']}")
        topico.confirmar("faturamento", r)
        print(f"   confirma a leitura do offset {r.offset} (commit)")
    print(f"   eventos que Faturamento ainda não leu: {topico.atraso('faturamento')}")
```

O trecho está no arquivo [`alo_mundo.py`](https://github.com/aulas-marco/odas-arquitetura-software/blob/e85a437/codigo/oda-09/alo_mundo.py#L14-L29) do repositório das ODAs, na versão do commit `e85a437`. A saída abaixo é de `python alo_mundo.py`, executado em 03/12/2026 sem nenhuma biblioteca além da biblioteca padrão do Python.

```text
1. Resultados publica um evento
   event_id          evt-001
   occurred_at       2026-12-07T19:01:00-03:00
   exam_id           E-101
   patient_id        P-01
   result_reference  /resultados/E-101
   gravado no tópico hospital.resultados.v1, offset 0
   eventos que Faturamento ainda não leu: 1

2. Faturamento lê o evento
   recebeu o exame E-101 do paciente P-01 no offset 0
   registra a cobrança do exame E-101
   confirma a leitura do offset 0 (commit)
   eventos que Faturamento ainda não leu: 0

3. O evento continua no tópico
   registros gravados no tópico: 1
   eventos novos para Faturamento numa segunda leitura: 0
```

Antes da leitura, Faturamento tinha um evento pendente no tópico `hospital.resultados.v1`. Depois do *commit* do offset 0, o número de eventos pendentes caiu para zero enquanto o tópico continuou com o registro gravado, porque no Kafka ler não apaga o registro. As seções seguintes acrescentam a esse exemplo o broker e as filas, além das partições e dos grupos de consumidores usados nas ODAs 09 e 10.

![Resultados publica o evento do exame E-101 no tópico, Faturamento lê o evento e faz o commit do offset 0. Depois do commit, nenhum evento fica pendente e o registro continua no tópico.](../assets/images/m05-alo-mundo.svg)

*Figura 9 — Alô mundo do Kafka no caso hospitalar. Fonte: curso.*

**Leitura textual da figura:** Resultados atua como produtor e publica o evento do exame E-101 no tópico `hospital.resultados.v1`, que o grava no offset 0. Faturamento atua como consumidor, lê o evento e registra a cobrança do exame antes de fazer o *commit* do offset 0. A faixa inferior mostra o estado depois do *commit*, em que os eventos pendentes para Faturamento passam de 1 para 0 enquanto o tópico continua com 1 registro. Uma segunda leitura do mesmo grupo de Faturamento recebe 0 eventos novos.

## Broker e mediator

### Broker

Um **broker** é um intermediário que recebe a mensagem de quem publica e a faz chegar a quem deve recebê-la. Ele resolve um problema de conhecimento, porque sem broker quem publica precisa saber quem são os destinatários e onde estão. Com broker, Resultados conhece apenas o canal em que publica o resultado disponibilizado.

O broker roteia a mensagem, guarda a mensagem até a entrega e confirma o que entregou. Ele não decide regra de negócio nem a ordem das etapas de um processo. Se a regra de cobrança de um exame migrar para a configuração do broker, ela passa a viver na infraestrutura e longe da equipe de Faturamento que responde por ela.

![O broker roteia, guarda e confirma a entrega de Resultados para Faturamento e recusa decidir regra e ordenar etapas.](../assets/images/m05-broker-papel.svg)

*Figura 10 — O que o broker faz e o que recusa. Fonte: curso.*

**Leitura textual da figura:** Resultados conhece só o canal e publica no broker, que roteia para as filas, guarda a mensagem até a entrega e confirma o que entregou. Faturamento recebe a mensagem entregue pelo broker. A faixa inferior mostra as duas responsabilidades que o broker recusa, que são decidir a regra de cobrança e ordenar as etapas do processo.

### Cadeia de reações sob um broker

No ciclo de um exame, o broker produz uma cadeia descentralizada em que cada serviço termina o próprio trabalho publicando um fato. O serviço seguinte reage a esse fato sem que nenhum serviço chame outro diretamente ou espere resposta. A literatura de arquitetura de software chama esse arranjo de coreografia, termo que o Módulo 5 usa daqui em diante.

O diagrama de sequência a seguir acompanha o exame desde a solicitação no Atendimento até o aviso ao paciente. Nenhuma seta volta para quem a enviou porque cada serviço publica também uma cópia do seu fato para Notificação acompanhar o andamento do exame.

![Diagrama de sequência em que Atendimento, Coleta, Laboratório e Resultados publicam fatos adiante com cópia para Notificação.](../assets/images/m05-broker-coreografia.svg)

*Figura 11 — Cadeia de reações sob um broker no ciclo do exame. Fonte: curso.*

**Leitura textual da figura:** Atendimento publica `SolicitacaoDeExameRegistrada` e Coleta reage ao fato publicado pelo Atendimento. Coleta publica `AmostraColetada` e o Laboratório reage, depois o Laboratório publica `AnaliseConcluida` e Resultados reage. Resultados publica `ResultadoLaboratorialDisponibilizado` e Notificação avisa o paciente. Coleta, Laboratório e Resultados também publicam uma cópia do próprio fato para Notificação, desenhada com setas tracejadas que seguem adiante como todas as outras.

### Fila de erros

Um broker também responde pelo destino da mensagem que não pode ser entregue, seja por chegar corrompida, por ser rejeitada ou por não corresponder ao contrato. A **fila de erros** recebe a mensagem rejeitada e a mantém visível para inspeção em vez de descartá-la. O nome em inglês é *dead-letter queue* e a sigla usual é DLQ.

Na rede hospitalar, um resultado que não respeita o contrato segue para a fila de erros de Faturamento sem ser reentregue indefinidamente. O consumidor de Faturamento consulta antes um registro de idempotência para impedir que uma reentrega gere a segunda cobrança do mesmo exame.

![Um resultado laboratorial disponível é publicado no broker, entregue ao consumidor de Faturamento, verificado por idempotência e enviado à DLQ se inválido.](../assets/images/m05-fluxo-eventos.png)

*Figura 12 — Publicação, consumo, idempotência e fila de erros. Fonte: curso.*

**Leitura textual da figura:** o laboratório publica o fato do resultado disponível no broker, que entrega uma cópia ao consumidor de Faturamento. Antes de produzir efeito, o consumidor consulta o registro de idempotência para impedir uma cobrança duplicada do mesmo exame. Uma mensagem inválida ou que não possa ser processada segue para a DLQ, onde fica visível para diagnóstico e reprocessamento controlado.

As ferramentas a seguir exercem o papel de broker. As diferenças entre elas aparecem em [Padrões e decisões](padroes-e-decisoes.md#escolher-entre-rabbitmq-kafka-activemq-e-servicos-gerenciados).

- [RabbitMQ](https://www.rabbitmq.com/) faz roteamento flexível por regras de assinatura com confirmação de entrega.
- [Apache Kafka](https://kafka.apache.org/) mantém um log distribuído com retenção que permite reler o histórico.
- [Apache ActiveMQ](https://activemq.apache.org/) oferece mensageria interoperável e é comum onde já existe Java corporativo.
- [Apache Pulsar](https://pulsar.apache.org/) separa armazenamento de processamento e replica entre regiões geográficas.
- [NATS](https://nats.io/) é leve e de baixa latência e aparece com frequência em IoT.
- [Redis Streams](https://redis.io/docs/latest/develop/data-types/streams/) registra eventos sobre uma base Redis que a equipe já opera.
- [Amazon SQS](https://aws.amazon.com/sqs/), [Amazon EventBridge](https://aws.amazon.com/eventbridge/), [Google Pub/Sub](https://cloud.google.com/pubsub) e [Azure Service Bus](https://learn.microsoft.com/azure/service-bus-messaging/) são serviços gerenciados em que o provedor assume a operação.

### Mediator

Um **mediator** também fica entre os participantes e assume o que o broker recusa, porque conhece o processo e decide a ordem das etapas. Ele solicita uma etapa e espera a resposta antes de avaliar o resultado e decidir o próximo passo. A decisão inclui o tratamento de uma etapa que falha. A literatura de arquitetura de software chama esse arranjo de orquestração, termo que o Módulo 5 usa daqui em diante.

A concentração deixa o processo escrito num único lugar, legível e auditável pela equipe que o mantém. Em troca, todos os participantes passam a depender do coordenador para avançar. Os dois papéis convivem com frequência, porque um mediator costuma usar um broker como canal para conversar com os participantes do processo.

![Diagrama de sequência em que o Coordenador pede cada etapa do exame, espera a resposta e por fim manda Notificação avisar.](../assets/images/m05-mediator-orquestracao.svg)

*Figura 13 — Ciclo do exame sob um mediator. Fonte: curso.*

**Leitura textual da figura:** Atendimento envia a solicitação ao Coordenador, que pede a Coleta que colete a amostra e espera a resposta de amostra coletada. Em seguida o Coordenador pede ao Laboratório que analise e espera a resposta de análise concluída. Depois pede a Resultados que libere o resultado e espera a confirmação antes de mandar Notificação avisar o paciente. Cada seta de ida tem uma seta tracejada de volta, porque o Coordenador só passa à etapa seguinte depois da resposta da etapa atual.

As ferramentas a seguir exercem o papel de mediator, cada uma com o próprio modelo de estado, de nova tentativa e de compensação.

- [Apache Camel](https://camel.apache.org/) encadeia e transforma mensagens entre sistemas por rotas de integração.
- [Spring Integration](https://spring.io/projects/spring-integration) compõe fluxos com canais e tratadores dentro do ecossistema Spring.
- [NServiceBus](https://particular.net/nservicebus) coordena processos longos com estado no ecossistema .NET.
- [AWS Step Functions](https://aws.amazon.com/step-functions/), [Google Workflows](https://cloud.google.com/workflows/docs) e [Azure Logic Apps](https://learn.microsoft.com/azure/logic-apps/) são orquestradores gerenciados que declaram estados, condições e transições.

### Comparação dos dois padrões

A diferença entre os padrões aparece quando uma etapa falha. Sob o broker da Figura 11, se o Laboratório cair, a fila do Laboratório cresce sem que nenhum serviço decida o que fazer até um alerta disparar. Sob o mediator da Figura 13, o Coordenador espera a resposta da análise e decide entre nova tentativa, nova coleta ou cancelamento quando o prazo vence.

Depois do resultado disponibilizado, Faturamento e Notificação reagem de forma independente sem que uma reação comande a outra, de modo que o broker atende bem a esse caso. O cancelamento de um exame já coletado exige estornar a cobrança, descartar a amostra e registrar a justificativa numa ordem com compensação. Esse cancelamento pede a coordenação central do mediator da Figura 13.

![Sob o broker, a fila do Laboratório cresce sem decisão. Sob o mediator, o Coordenador escolhe entre tentar de novo, nova coleta e cancelar.](../assets/images/m05-broker-mediator-falha.svg)

*Figura 14 — Falha do Laboratório sob broker e sob mediator. Fonte: curso.*

**Leitura textual da figura:** na faixa do broker, Coleta publicou o fato e seguiu adiante enquanto a fila do Laboratório cresce com o Laboratório fora do ar. Nenhum serviço decide nada até um alerta disparar para a equipe responsável. Na faixa do mediator, o Coordenador pede a análise ao Laboratório fora do ar, espera e vê o prazo vencer. Três caixas mostram que o Coordenador pode tentar de novo, pedir nova coleta ou cancelar o exame.

## Fila, tópico e log distribuído

Broker e mediator respondem quem entrega a mensagem, enquanto fila, tópico e log respondem o que acontece com a mensagem depois de entregue. A resposta orienta a escolha de tecnologia mesmo quando o produto por baixo é o mesmo.

### Fila

Uma **fila** representa trabalho pendente para uma capacidade e mantém as mensagens disponíveis até um consumidor confirmar o processamento. Várias réplicas do mesmo consumidor repartem o trabalho entre si sem receber a mesma mensagem ao mesmo tempo. A fila `billing.resultados.v1` é a fila de trabalho de Faturamento no caso hospitalar.

A confirmação ocorre depois da validação e da gravação da cobrança no banco de Faturamento. Se a réplica cair entre gravar e confirmar, a fila entrega a mensagem outra vez e o consumidor precisa reconhecer a duplicata pelo `event_id`.

![Resultados publica na fila billing.resultados.v1 e duas réplicas de Faturamento repartem os exames.](../assets/images/m05-fila-trabalho.svg)

*Figura 15 — Fila de trabalho de Faturamento. Fonte: curso.*

**Leitura textual da figura:** Resultados publica na fila `billing.resultados.v1`, que guarda os exames E-101 a E-104 à espera de processamento. Duas réplicas de Faturamento repartem o trabalho, de modo que a réplica 1 recebe E-101 e a réplica 2 recebe E-102. A faixa inferior mostra a sequência em que a réplica recebe a mensagem, grava a cobrança, confirma e a mensagem sai da fila. A nota final registra que uma queda entre gravar e confirmar provoca nova entrega da mesma mensagem.

### Tópico

Um **tópico** muda o critério de distribuição, porque copia a mesma publicação para filas distintas com critério de assinatura próprio. Faturamento recebe uma cópia enquanto Notificação recebe outra e Auditoria recebe uma terceira. No protocolo AMQP usado pelo RabbitMQ, a *exchange* do tipo *topic* e as chaves de roteamento fazem essa cópia.

O tópico não transforma os consumidores numa única equipe nem lhes dá o mesmo banco, porque cada fila recebe a própria cópia e cada consumidor confirma a sua. A falha de Notificação deixa a fila de Notificação parada sem afetar a fila `billing.resultados.v1`.

![Resultados publica uma vez na exchange hospital.events, que copia a mensagem para as filas de Faturamento, Notificação e Auditoria.](../assets/images/m05-topico-copias.svg)

*Figura 16 — Tópico que copia a publicação para várias filas. Fonte: curso.*

**Leitura textual da figura:** Resultados publica uma vez na *exchange* do tipo *topic* chamada `hospital.events`, que copia a mensagem para três filas. A fila `billing.resultados.v1` entrega a Faturamento enquanto a fila de Notificação entrega a Notificação e a fila de Auditoria entrega a Auditoria. A frase final registra que cada fila recebe a própria cópia e que cada consumidor confirma a sua.

### Log distribuído

Um **log distribuído** guarda as mensagens numa sequência ordenada por um prazo definido em tempo ou em tamanho sem apagar o registro lido. Cada grupo de consumidores mantém a própria posição de leitura, chamada em inglês de *offset*, que indica até onde o grupo já leu. O Apache Kafka é a tecnologia mais conhecida desse modelo.

Além de permitir que dois grupos leiam a mesma sequência em ritmos diferentes, o log permite que um grupo recue a posição para reprocessar um trecho já lido dentro do prazo de guarda. O prazo de guarda é uma decisão de custo, de privacidade e de recuperação. Os registros mais antigos que esse prazo são descartados pelo Kafka.

![Uma partição com offsets 0 a 9. Os dois primeiros foram descartados. Faturamento lê o offset 7 e Auditoria relê a partir do offset 2.](../assets/images/m05-log-distribuido.svg)

*Figura 17 — Log distribuído com posições de leitura próprias. Fonte: curso.*

**Leitura textual da figura:** uma partição do log `hospital.resultados.v1` tem registros numerados do offset 0 ao 9. Os offsets 0 e 1 passaram do prazo de guarda e foram descartados. Faturamento lê o offset 7 enquanto Auditoria relê a partir do offset 2. Novos registros entram no fim do log a cada publicação de Resultados. A faixa inferior resume que a leitura não apaga o registro, que cada grupo guarda a própria posição e que o recuo da posição permite reprocessar.

### Comparação das três formas de distribuição

A fila reparte trabalho entre réplicas e remove a mensagem confirmada, enquanto o tópico entrega uma cópia a cada assinante e cada fila remove a sua cópia. O log mantém um único registro para todos os grupos e só o descarta quando o prazo de guarda vence.

![Três colunas comparam fila, tópico e log distribuído pela cópia, pela confirmação e pelo momento em que a mensagem sai.](../assets/images/m05-fila-topico-log.svg)

*Figura 18 — Comparação entre fila, tópico e log distribuído. Fonte: curso.*

**Leitura textual da figura:** a coluna da fila mostra que ela reparte o trabalho com uma cópia por mensagem disputada pelas réplicas e removida ao confirmar. A coluna do tópico mostra que ele copia para filas com uma cópia por assinante e que cada fila remove a sua cópia depois da confirmação. A coluna do log mostra que ele guarda em sequência um registro para todos os grupos com um offset por grupo e descarta pelo prazo.

### Partição, grupo de consumidores e atraso {#particao-grupo-de-consumidores-e-atraso}

O Kafka acrescenta ao log cinco conceitos que as ODAs 09 e 10 exercitam com o tópico `hospital.resultados.v1`. A partição e a chave decidem onde cada registro fica, enquanto o grupo de consumidores e o rebalanceamento decidem quem lê cada partição. A confirmação do offset e o atraso do grupo indicam quanto do tópico já foi processado por cada capacidade.

#### Partição e chave

No Kafka, cada tópico é dividido em **partições**. Cada partição é uma sequência própria de registros numerados a partir de zero. O número de cada registro dentro da partição é o seu offset. O produtor escolhe a partição pela **chave** da mensagem, de modo que registros com a mesma chave caem sempre na mesma partição e são lidos na ordem em que foram gravados.

No caso hospitalar, Resultados publica com a chave `patient_id` e os resultados E-101, E-103 e E-106 do paciente P-01 ficam na partição 0. A ordem vale dentro de cada partição e não existe entre os pacientes P-01 e P-02 gravados em partições diferentes.

![Seis eventos de três pacientes distribuídos em três partições pelo CRC32 do patient_id.](../assets/images/m05-particao-por-chave.svg)

*Figura 19 — Partição escolhida pela chave patient_id. Fonte: curso.*

**Leitura textual da figura:** Resultados publica seis eventos com a chave `patient_id` na ordem E-101 de P-01 seguido de E-102 de P-02 e E-103 de P-01. Os três últimos são E-104 de P-03 seguido de E-105 de P-02 e E-106 de P-01. O CRC32 de P-01 módulo 3 resulta na partição 0, que recebe E-101 no offset 0 seguido de E-103 no offset 1 e E-106 no offset 2. P-03 vai para a partição 1 com E-104 no offset 0 enquanto P-02 vai para a partição 2 com E-102 e E-105 nos offsets 0 e 1. Os números vêm da execução do programa `demo_chave_e_grupos.py` da ODA 09.

#### Grupo de consumidores

Um **grupo de consumidores** é o conjunto de processos que dividem a leitura de um tópico em nome de uma mesma capacidade. O termo em inglês é *consumer group*. Dentro do grupo, cada partição é lida por um único membro de cada vez. Grupos diferentes leem o tópico inteiro com offsets próprios, por isso Faturamento e Notificação recebem os mesmos resultados sem disputar mensagens.

O número de partições limita o paralelismo do grupo, porque num tópico com três partições um quarto membro do grupo de Faturamento ficaria sem partição para ler.

![O grupo faturamento divide as três partições entre dois membros. O grupo notificacao lê as três partições com um membro.](../assets/images/m05-grupos-de-consumidores.svg)

*Figura 20 — Dois grupos de consumidores no mesmo tópico. Fonte: curso.*

**Leitura textual da figura:** o tópico `hospital.resultados.v1` aparece ao centro com três partições ligadas aos dois grupos. À esquerda, no grupo `faturamento`, o membro `faturamento-1` lê as partições 0 e 1 e o membro `faturamento-2` lê a partição 2. À direita, no grupo `notificacao`, o membro `notificacao-1` lê as três partições com offsets próprios. A faixa inferior mostra um quarto membro do grupo de Faturamento que ficaria sem partição para ler.

#### Rebalanceamento

Sempre que um membro entra no grupo ou sai dele, o coordenador do grupo refaz a divisão das partições entre os membros. Essa redivisão se chama **rebalanceamento**, em inglês *rebalance*. Durante ela o grupo interrompe a leitura por alguns instantes. A partição que muda de dono passa a ser lida pelo novo membro a partir do último offset confirmado pelo grupo.

![Três etapas do grupo faturamento-escala na ODA 10. Com um membro, m1 lê as três partições. Com três membros, cada um lê uma partição.](../assets/images/m05-rebalanceamento.svg)

*Figura 21 — Rebalanceamento de um para três membros. Fonte: curso.*

**Leitura textual da figura:** a figura reproduz a captura da ODA 10 para o grupo `faturamento-escala`, em que m1 entra primeiro e recebe as partições 0, 1 e 2. Quando m2 entra, m1 fica com as partições 0 e 1 e m2 fica com a partição 2. Quando m3 entra, m1 fica com a partição 1 enquanto m2 fica com a 2 e m3 com a 0. A nota final registra que uma segunda execução terminou com outra divisão, porque a atribuição das partições não é fixa.

#### Confirmação do offset

O consumidor declara que terminou um registro ao **confirmar o offset**, operação chamada em inglês de *commit*. No Kafka, o offset confirmado é o do próximo registro a ler naquela partição. Quando a confirmação acontece depois do efeito de negócio, uma queda entre o efeito e a confirmação faz o registro ser entregue outra vez ao grupo. Esse é o comportamento de entrega pelo menos uma vez tratado em [Padrões e decisões](padroes-e-decisoes.md#entrega-pelo-menos-uma-vez-e-idempotencia).

![Na primeira execução, E-102 é cobrado e o processo cai antes de confirmar. Na segunda, E-102 é entregue de novo.](../assets/images/m05-commit-e-reentrega.svg)

*Figura 22 — Confirmação do offset e reentrega. Fonte: curso.*

**Leitura textual da figura:** na execução 1 do grupo de Faturamento, o offset 0 com E-101 é cobrado e confirmado antes de o consumidor ler o offset 1. O offset 1 com E-102 é cobrado e o processo cai antes de confirmar, de modo que o offset 2 com E-103 não chega a ser lido. O último registro confirmado é o do offset 0 e o próximo a ler é o do offset 1. Na execução 2, no mesmo grupo, E-102 é entregue de novo e E-103 é cobrado e confirmado. O consumidor ingênuo termina com duas cobranças de E-102 enquanto o idempotente termina com uma.

#### Atraso do grupo

O **atraso do grupo** é a diferença entre o fim do log de cada partição e o offset confirmado pelo grupo, somada em todas as partições do tópico. O termo em inglês é *consumer lag*. Um atraso que cresce indica que o grupo consome mais devagar do que o produtor publica ou que um registro está retido numa partição sem avançar.

No caso hospitalar, o atraso do grupo de Faturamento informa quantos resultados já publicados por Resultados ainda não geraram a cobrança correspondente.

![Três partições com um registro pendente em cada uma. O atraso total do grupo faturamento é 3.](../assets/images/m05-atraso-do-grupo.svg)

*Figura 23 — Atraso do grupo por partição. Fonte: curso.*

**Leitura textual da figura:** a figura reproduz a captura da ODA 10 depois de três publicações novas no tópico `hospital.resultados.v1`. A partição 0 tem fim do log em 4 e offset confirmado em 3, enquanto a partição 1 tem fim em 2 e confirmado em 1. A partição 2 tem fim em 3 e confirmado em 2, de modo que cada partição tem um registro pendente marcado em vermelho e o atraso total do grupo de Faturamento é 3.

## Tecnologias de mensageria {#tecnologias-de-mensageria}

Cada tecnologia desta seção implementa o papel de intermediário e resolve bem um problema diferente. O **RabbitMQ** organiza a entrega em filas de trabalho alimentadas por uma *exchange*, que encaminha cópias às filas segundo regras de assinatura. A mensagem confirmada sai da fila. O produto oferece prazo de validade e redirecionamento automático para a fila de erros.

O **Apache Kafka** mantém um log distribuído que preserva as mensagens pelo prazo configurado. Cada grupo guarda a própria posição, o que permite leituras independentes e releitura do histórico ao preço de operar retenção, partições e a proteção dos dados guardados. O **Apache ActiveMQ** oferece filas e tópicos com forte interoperabilidade de protocolos e atende bem sistemas Java que usam JMS, o padrão de mensageria do ecossistema Java.

Os **serviços gerenciados** transferem a operação a um provedor de nuvem. O Amazon SQS oferece filas de trabalho e o Amazon SNS distribui para vários assinantes, sendo comum combinar os dois serviços. O Amazon EventBridge roteia eventos por regras enquanto o Google Pub/Sub e o Azure Service Bus cumprem papéis equivalentes nas respectivas nuvens. O ganho é dispensar a operação de servidores ao preço da dependência do provedor.

A vazão de cada tecnologia depende do tamanho da mensagem e da política de confirmação, além do disco e da replicação configurada. Números de comparação isolados dizem pouco sobre o caso real de uma equipe. A equipe parte da semântica do que precisa trafegar e do volume esperado antes de medir o próprio caso com a própria capacidade de operação.

![Quatro colunas com as características de RabbitMQ, Apache Kafka, ActiveMQ e serviços gerenciados.](../assets/images/m05-tecnologias-mensageria.svg)

*Figura 24 — Quatro famílias de tecnologia de mensageria. Fonte: curso.*

**Leitura textual da figura:** a coluna do RabbitMQ lista roteamento por *exchange*, filas de trabalho, saída da mensagem ao confirmar e fila de erros nativa. A coluna do Apache Kafka lista log com retenção, partições e grupos, leitura que não apaga e releitura por offset. A coluna do ActiveMQ lista filas e tópicos, padrão JMS, protocolos variados e uso em Java corporativo. A coluna dos serviços gerenciados lista SNS com filas SQS, EventBridge e Pub/Sub, operação pelo provedor e dependência do provedor. A frase final registra que o caso hospitalar usou RabbitMQ na fila de Faturamento e Kafka nas ODAs 09 e 10.

## Tempo e consistência eventual

### Consistência eventual

Com integração assíncrona, uma mudança pode aparecer numa capacidade antes de aparecer em outra. Depois que Resultados publica, o médico já vê o resultado enquanto Faturamento ainda não registrou a cobrança do exame. A **consistência eventual** é a propriedade de que os estados convergem para o esperado quando as entregas e reações terminam sem novas mudanças conflitantes.

A consistência eventual não dispensa o tratamento de erro, porque a equipe decide como a tela informa o estado pendente e quanto atraso é aceitável. A equipe também nomeia quem investiga uma fila parada de Faturamento.

![Linha do tempo de um resultado. A cobrança fica pendente entre 19:01 e 19:03 e os estados convergem às 19:04.](../assets/images/m05-consistencia-eventual.svg)

*Figura 25 — Consistência eventual na linha do tempo de um resultado. Fonte: curso.*

**Leitura textual da figura:** às 19:01 Resultados publica e o médico vê o resultado enquanto a cobrança fica pendente até 19:03. Às 19:03 Faturamento registra a cobrança e às 19:04 Notificação avisa o paciente, quando os estados convergem. A faixa inferior lista as três decisões da equipe sobre a tela do pendente, o atraso aceitável e a investigação da fila parada.

### Tempo no contrato

O campo `occurred_at` permite ordenar fatos de uma mesma origem, porém os relógios de máquinas diferentes têm desvio e as entregas podem chegar fora de ordem. Quando um laudo é retificado, a segunda versão do resultado pode chegar a Auditoria antes da primeira versão. Uma projeção protegida usa versão por exame, sequência por chave ou regra de precedência declarada pelo domínio.

A hora de recebimento não serve de verdade histórica, porque uma projeção que confia nela registra a versão errada do laudo sempre que houver atraso ou releitura.

![A versão 2 de um resultado chega a Auditoria antes da versão 1. Abaixo, três regras protegem a projeção.](../assets/images/m05-tempo-e-ordem.svg)

*Figura 26 — Ordem do fato e ordem de chegada. Fonte: curso.*

**Leitura textual da figura:** a versão 1 de um resultado ocorreu às 19:01 e a versão 2, com laudo retificado, ocorreu às 19:20. A versão 2 chega antes a Auditoria e a versão 1 chega depois, marcada como atrasada. A faixa inferior mostra as três regras que protegem a projeção, que são versão por exame, sequência por chave e precedência declarada. A frase final registra que a hora de recebimento não serve de verdade histórica para Auditoria.

## Vocabulário mínimo para revisão

A revisão de uma integração orientada por eventos parte de sete perguntas que a equipe responde antes de acrescentar uma fila nova. A equipe identifica o fato ou a intenção que está nomeando e o dono do contrato, além do consumidor que tem efeito de negócio. Ela verifica a chave que preserva a ordem necessária e o momento em que a duplicação é possível. Por fim ela confere qual dado circula e onde aparecem atraso, rejeição e fila de erros.

![Sete quadros com as perguntas de revisão e a resposta de cada uma no caso hospitalar.](../assets/images/m05-perguntas-de-revisao.svg)

*Figura 27 — Perguntas de revisão de uma integração por eventos. Fonte: curso.*

**Leitura textual da figura:** sete quadros numerados trazem a pergunta de revisão e a resposta correspondente no caso hospitalar. O fato é um evento em vez de um comando e o dono do contrato é Resultados. O efeito de negócio é a cobrança única e a chave da ordem é `patient_id`. A duplicação é possível entre gravar e confirmar. O dado que circula é a referência ao laudo em vez do laudo. A falha aparece no atraso do grupo, na rejeição pelo contrato e na DLQ de Faturamento.
