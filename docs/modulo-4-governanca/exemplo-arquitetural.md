# Exemplo arquitetural

O exemplo usa o caso do módulo, a plataforma de uma rede hospitalar fictícia que atende pacientes de planos de saúde. Quando um médico pede um exame, a recepção consulta o serviço Elegibilidade, que decide se o beneficiário pode usar o plano naquele momento. O beneficiário é o paciente coberto por um plano de saúde. Elegibilidade recebe chamadas de dois consumidores externos ao serviço, que são o portal parceiro de uma empresa com contrato com o hospital e o sistema de atendimento presencial usado pela recepção nas unidades.

O exemplo acompanha a consulta `GET /hospital/elegibilidades/{beneficiario_id}` no laboratório da [Oficina de ferramentas](oficina-de-ferramentas.md). No laboratório, as chamadas externas passam primeiro pelo Kong, o *API gateway* que recebe cada chamada na borda e a encaminha ao serviço. O endereço público contém o prefixo `/hospital` para identificar a entrada governada, enquanto o serviço mantém o contrato interno `/elegibilidades/{beneficiario_id}`. Essa separação impede que o consumidor dependa do nome de rede de um contêiner e não transfere ao Kong a responsabilidade por Elegibilidade. O [catálogo de serviços](conceitos.md#catalogo-de-servicos) registra a equipe de Elegibilidade como responsável pela regra, pelo banco e pelo contrato, assim como pelo objetivo de nível de serviço (SLO) da capacidade.

## Componentes e redes do laboratório

A configuração declarativa do laboratório define os cinco componentes da tabela antes da primeira requisição.

| Componente | Redes | Papel no exemplo |
| --- | --- | --- |
| PostgreSQL | Rede de banco | Guarda os dados sintéticos de Elegibilidade |
| Elegibilidade em FastAPI | Rede de banco e rede de aplicação | Consulta o banco e expõe as rotas de saúde e de consulta |
| Kong | Rede de aplicação | Publica a rota pública e aplica correlação, limite e rastreamento |
| OpenTelemetry Collector | Rede de aplicação | Recebe a telemetria do Kong e do serviço e a exporta ao Jaeger |
| Jaeger | Rede de aplicação | Guarda os *traces* e responde às consultas da sua API |

O Kong alcança o serviço pela rede de aplicação e não alcança o PostgreSQL, que fica somente na rede de banco. Essa topologia preserva a fronteira física entre serviço e banco apresentada no [Módulo 3](../modulo-3-servicos/index.md), de modo que a inclusão da observabilidade não dá ao *gateway* acesso direto aos dados.

## Percurso de uma consulta pelo gateway

Quando a chamada chega, o Kong identifica a rota e aplica os *plugins* que o arquivo `kong.yml` declara para todas as rotas. A política de correlação procura o identificador de correlação, chamado em inglês de *correlation ID*, no cabeçalho `X-Correlation-ID` e cria um UUID quando o consumidor não o envia. A política de [limitação de taxa](conceitos.md#limitacao-de-taxa) conta as chamadas de cada endereço IP de origem numa janela de um segundo, aceita as três primeiras e responde `429` à quarta. O cabeçalho de correlação volta ao consumidor na resposta mesmo quando ele não o enviou na requisição.

O *trace* é o registro do percurso de uma chamada entre os componentes e é formado por trechos chamados *spans*. A política OpenTelemetry do Kong extrai o cabeçalho `traceparent`, cria o *span* `kong-gateway` e encaminha o contexto de rastreamento ao serviço. Elegibilidade extrai o mesmo contexto e registra um *span* filho com o *correlation ID* como atributo seguro antes de responder à chamada.

O OpenTelemetry Collector recebe a telemetria no protocolo OTLP, agrupa os *spans* em lotes e os exporta ao Jaeger sem guardá-los. Essa separação permite alterar o destino ou os filtros da telemetria sem reescrever o serviço. O Jaeger agrupa os *spans* pelo identificador do *trace*, chamado de *trace ID*. Na oficina, o teste cria um *trace ID* conhecido, chama o *gateway* e consulta `/api/traces/{traceId}` até encontrar o *trace*. Em seguida, o teste confirma a presença dos processos `kong-gateway` e `elegibilidade`, de modo que a evidência cobre a borda e o serviço além do log de acesso do *gateway*. A [rastreabilidade](conceitos.md#rastreabilidade) obtida liga o contrato da rota à política declarada e à execução observada, sem provar a correção clínica da resposta nem a autorização de domínio.

```mermaid
flowchart TB
    C[Cliente] -->|GET /hospital/...| K[Kong]
    K -->|GET /elegibilidades/...| E[Serviço Elegibilidade]
    E -->|consulta| D[(PostgreSQL)]
    K -->|OTLP| O[Collector]
    E -->|OTLP| O
    O --> J[Jaeger]
    K -. X-Correlation-ID e traceparent .-> E
```

**Texto alternativo:** o cliente acessa o Kong, que chama Elegibilidade. Somente o serviço acessa o PostgreSQL, enquanto o Kong e o serviço enviam telemetria ao Collector, que a exporta ao Jaeger.

*Figura 1 — Rota governada e telemetria da consulta de Elegibilidade. Fonte: curso.*

**Leitura textual:** o Kong recebe a rota pública e chama Elegibilidade, que é o único componente com acesso ao banco. O Kong e o serviço enviam telemetria ao Collector, que a encaminha ao Jaeger. Os cabeçalhos `X-Correlation-ID` e `traceparent` acompanham a chamada do Kong até o serviço.

## Evidências e afirmações que cada uma sustenta {#o-que-cada-evidencia-permite-afirmar}

A tabela relaciona cada evidência produzida no laboratório ao que ela demonstra e ao que ela ainda não demonstra.

| Evidência | O que demonstra | O que ainda não demonstra |
| --- | --- | --- |
| Resposta `200` em `http://localhost:18001/elegibilidades/{beneficiario_id}` | O serviço e o dado didático estão disponíveis no acesso direto | O roteamento pelo *gateway* |
| Resposta `200` em `http://localhost:18000/hospital/elegibilidades/{beneficiario_id}` | O roteamento pelo *gateway* | A aplicação das demais políticas da rota |
| Cabeçalho `X-Correlation-ID` na resposta | A política de correlação foi aplicada naquela resposta | A estrutura correta dos registros de log futuros |
| Resposta `429` numa sequência controlada | A proteção de tráfego para aquele endereço IP e aquela janela | A capacidade global com várias réplicas do *gateway* |
| *Trace* com os processos `kong-gateway` e `elegibilidade` | A propagação do contexto nesta rota | A instrumentação das dependências que o serviço vier a ter |

A distinção entre essas evidências é necessária para definir um [SLO](conceitos.md#slo-e-orcamento-de-erro). Uma meta possível é concluir 99,5% das consultas válidas em menos de 300 ms numa janela de 28 dias. Antes de publicar esse número, a equipe define o que é uma consulta válida e qual é a fonte dos tempos, além das exclusões e do responsável pela meta. Uma resposta `429` indica que a proteção funcionou e também representa uma falha de experiência para um consumidor mal configurado, por isso as métricas precisam separar essa classe de resposta. Uma chamada que passou pelo *gateway* e falhou no banco pode ter um *trace* completo e mesmo assim deixar de atender ao objetivo do usuário.

## Alteração do limite em configuração versionada {#mudanca-segura-de-politica}

Para elevar o limite local de três para cinco chamadas por segundo, a alteração se restringe a trocar `second: 3` por `second: 5` em `infra/kong/kong.yml`, revisar a diferença no controle de versão e reiniciar o contêiner `kong`. O Kong em modo DB-less lê a configuração declarativa somente na inicialização do processo. Depois do reinício, a verificação repete a chamada nominal, envia seis chamadas no mesmo segundo e guarda a resposta que contém `429`. A configuração não deve ser editada dentro do contêiner, porque a alteração seria perdida na recriação do contêiner e não passaria por revisão. O painel do Jaeger também não serve como única confirmação, porque a API de *traces* produz um artefato que pode ser obtido de novo pelo mesmo comando.

Na ODA 08, o limite de três chamadas por segundo é contado por consumidor autenticado pelo *plugin* `key-auth`, com uma cota para o portal parceiro e outra para o atendimento presencial. A seção [Limite por endereço de origem e limite por consumidor](padroes-e-decisoes.md#limite-por-origem-e-por-consumidor) compara as duas chaves de contagem com o código e a saída da ODA.

## Falhas e decisões pendentes

Se o Kong estiver saudável e o serviço responder `503`, a política de borda funcionou e a falha está na capacidade. Se o Collector estiver ausente, a rota pode continuar respondendo sem que os *traces* sejam registrados. Essa perda de evidência deve ser detectada pelo monitoramento da própria esteira de telemetria. Se o Jaeger receber apenas o *span* do *gateway*, a propagação de contexto no serviço precisa ser investigada. As causas comuns são a ausência do cabeçalho `traceparent`, a falta de inicialização do SDK do OpenTelemetry e a falta do exportador. A correção consiste em localizar o componente que violou a política declarada, sem acrescentar regra clínica ao *gateway*.
