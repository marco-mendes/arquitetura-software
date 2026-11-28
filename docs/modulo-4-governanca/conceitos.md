# Conceitos

Os exemplos desta página usam a plataforma de uma rede hospitalar fictícia que atende pacientes de planos de saúde. O serviço **Elegibilidade** decide se o beneficiário, que é o paciente coberto pelo plano, pode usar o plano naquele momento. Os consumidores externos de Elegibilidade são o portal parceiro de uma empresa conveniada e o sistema de atendimento presencial usado pela recepção, enquanto o serviço **Exames** o consulta internamente antes de gravar um pedido.

Nos diagramas desta página, o consumidor aparece como cápsula e o componente de borda como hexágono, enquanto o serviço aparece como retângulo e a infraestrutura de apoio como retângulo de borda dupla. Os dados ficam em cilindros e os documentos, respostas ou estados ficam em paralelogramos.

## Governança e política

### Governança

**Governança** é o conjunto de decisões e responsabilidades que torna explícitas e verificáveis as escolhas repetidas a cada serviço novo, como quem publica uma API e qual tráfego ela suporta. Sam Newman trata a governança na segunda edição de *Building Microservices* como responsabilidade do arquiteto exercida em colaboração com as equipes. Na rede hospitalar, a regra de que toda chamada pública a Elegibilidade passa pelo Kong com limite de chamadas é uma decisão de governança com responsável declarado.

```mermaid
flowchart TB
    D[/"Decisão registrada<br/>com responsável"/]
    P(["Portal parceiro"]) --> K{{"Kong"}}
    A(["Atendimento presencial"]) --> K
    D -.->|"aplicada em"| K
    K -->|"rota com limite"| E["Elegibilidade"]
```

**Texto alternativo:** uma decisão registrada é aplicada no Kong às chamadas dos dois consumidores.

*Figura 1 — Decisão de governança aplicada no Kong. Fonte: curso.*

**Leitura textual:** a decisão registrada com responsável é aplicada no Kong, que encaminha a Elegibilidade as chamadas dos dois consumidores dentro do limite da rota.

### Governança em tempo de projeto e em tempo de execução

O tempo de projeto é chamado em inglês de *design-time* e reúne as decisões tomadas antes da entrega, como o contrato OpenAPI e o registro de decisão arquitetural conhecido pela sigla ADR. O tempo de execução é chamado em inglês de *runtime* e reúne os controles aplicados enquanto o sistema atende chamadas reais, junto com os sinais que eles emitem. Na rede hospitalar, uma resposta `429` reproduzível e um *trace* no Jaeger mostram se o Kong aplica o limite decidido no projeto.

```mermaid
flowchart TB
    subgraph TP["Tempo de projeto"]
        C[/"Contrato OpenAPI"/] --> R[/"ADR do limite"/]
    end
    subgraph TE["Tempo de execução"]
        K{{"Kong"}} --> E["Elegibilidade"]
        K --> O[["Collector"]]
        E --> O
        O --> J[["Jaeger"]]
    end
    R -->|"configura"| K
    J -.->|"evidência para revisão"| R
```

**Texto alternativo:** o contrato e a ADR configuram o Kong, cujos traces chegam ao Jaeger.

*Figura 2 — Tempo de projeto e tempo de execução. Fonte: curso.*

**Leitura textual:** a ADR do limite derivada do contrato configura o Kong, cujos spans chegam ao Jaeger pelo Collector como evidência para revisar a ADR.

### Política verificável {#politica-como-hipotese-executavel}

Uma **política verificável** é uma regra de governança escrita de modo que o seu cumprimento possa ser conferido por configuração, por teste ou por telemetria. O texto declara a intenção e o responsável, o local de aplicação e a evidência esperada, além da condição que obriga a revisão. Na rede hospitalar, o limite de três chamadas por segundo de cada IP é aplicado pelo *plugin* `rate-limiting` do Kong e conferido por um teste que espera `429`.

```mermaid
flowchart TB
    P[/"Política: 3 chamadas<br/>por segundo por IP"/] --> K{{"Kong com rate-limiting"}}
    T(["Teste de carga"]) -->|"4 chamadas em 1 s"| K
    K -->|"3 aceitas"| E["Elegibilidade"]
    K -->|"a quarta recebe 429"| T
    K --> M[["Recusas 429"]]
    M -.->|"revisão do limite"| P
```

**Texto alternativo:** a política de limite é configurada no Kong e conferida por teste e por métrica.

*Figura 3 — Política verificável do limite de chamadas. Fonte: curso.*

**Leitura textual:** a política configura o plugin rate-limiting do Kong, o teste recebe 429 na quarta chamada do segundo e a métrica de recusas orienta a revisão.

### Catálogo de serviços

Um **catálogo de serviços** é o registro consultável das capacidades publicadas por uma organização, com a equipe responsável, o contrato em vigor e o SLO de cada capacidade. Martin Fowler chamou de *humane registry* o catálogo escrito para leitura por pessoas. O catálogo é diferente do registro de serviços descrito por Chris Richardson, chamado em inglês de *service registry*, que guarda o endereço de cada instância. Na rede hospitalar, o catálogo informa à equipe do portal parceiro o contrato de Elegibilidade, enquanto o registro informa ao Kong os endereços das instâncias a e b.

```mermaid
flowchart TB
    P(["Portal parceiro"]) -->|"a equipe consulta"| C[["Catálogo: dono,<br/>contrato e SLO"]]
    K{{"Kong"}} -->|"consulta"| R[["Registro de<br/>endereços"]]
    R --- A["Elegibilidade a"]
    R --- B["Elegibilidade b"]
    C -.->|"descreve"| A
```

**Texto alternativo:** o catálogo é lido por pessoas e o registro de endereços é lido pelo Kong.

*Figura 4 — Catálogo de serviços e registro de serviços. Fonte: curso.*

**Leitura textual:** a equipe do portal parceiro consulta no catálogo o dono e o contrato de Elegibilidade, enquanto o Kong consulta o registro com os endereços das instâncias a e b.

### Ownership

**Propriedade**, chamada em inglês de *ownership*, é a atribuição de uma capacidade a uma equipe com autoridade para priorizar a correção e a evolução dessa capacidade até a sua retirada. Sam Newman distingue em *Building Microservices* a propriedade forte, em que só a equipe dona altera o serviço, da propriedade coletiva entre várias equipes. Na rede hospitalar, a equipe de Elegibilidade aprova qualquer mudança que remova um campo lido pelo portal parceiro e responde pela regra de vigência do plano.

```mermaid
flowchart TB
    P(["Portal parceiro"]) --> C
    subgraph EQ["Equipe de Elegibilidade"]
        C[/"Contrato da rota"/] --> E["Elegibilidade"]
        E --> D[("Vínculos e vigência")]
    end
    M[/"Pedido de mudança<br/>incompatível"/] -->|"aprovação da equipe"| C
```

**Texto alternativo:** contrato, serviço e dados de Elegibilidade ficam dentro da fronteira da equipe dona.

*Figura 5 — Propriedade de Elegibilidade pela equipe dona. Fonte: curso.*

**Leitura textual:** a equipe de Elegibilidade é dona do contrato e dos dados de vigência, de modo que uma mudança incompatível pedida pelo portal parceiro depende da aprovação dela.

### Versionamento

**Versionamento** é a prática de identificar cada versão publicada de um contrato e de controlar a passagem dos consumidores de uma versão para a seguinte. Acrescentar um campo opcional é uma mudança compatível, enquanto remover um campo lido por um consumidor exige versão nova e período de descontinuação com data anunciada. O cabeçalho HTTP `Sunset`, definido na RFC 8594, informa ao consumidor a data provável de retirada do recurso. Num versionamento hipotético de Elegibilidade na rede hospitalar, os logs mostram quais consumidores ainda chamam a versão antiga.

```mermaid
flowchart TB
    P(["Portal parceiro"]) -->|"já migrou"| K{{"Kong"}}
    A(["Atendimento presencial"]) -->|"ainda usa a v1"| K
    K -->|"/v2"| E2["Elegibilidade v2"]
    K -->|"/v1 com Sunset"| E1["Elegibilidade v1"]
    E1 -.->|"retirada na data anunciada"| X[/"Fim da v1"/]
```

**Texto alternativo:** as versões 1 e 2 de Elegibilidade convivem atrás do Kong durante a migração.

*Figura 6 — Duas versões do contrato em convivência. Fonte: curso.*

**Leitura textual:** o portal parceiro já usa a versão 2 de Elegibilidade enquanto o atendimento presencial ainda usa a versão 1, que responde com o cabeçalho Sunset até a data de retirada.

### Mediação

**Mediação** é a aplicação de uma política comum entre o consumidor e a capacidade por um componente intermediário que não toma a decisão de domínio. Na rede hospitalar, o Kong aplica essas políticas aos dois consumidores, enquanto a decisão sobre a vigência do plano pertence a Elegibilidade.

```mermaid
flowchart TB
    P(["Portal parceiro"]) --> K
    A(["Atendimento presencial"]) --> K
    K{{"Kong: rota, identidade,<br/>limite e contexto"}} --> E["Elegibilidade decide<br/>a vigência do plano"]
    E --> D[("Vínculos e vigência")]
```

**Texto alternativo:** o Kong aplica políticas comuns e Elegibilidade decide sobre o plano.

*Figura 7 — Mediação no Kong e decisão no serviço. Fonte: curso.*

**Leitura textual:** o Kong aplica a política comum às chamadas dos dois consumidores, enquanto Elegibilidade decide a vigência do plano pelos dados de vínculo.

## Segurança na borda

A borda é o limite entre a rede interna da organização e os consumidores externos, onde o Kong recebe as chamadas antes de Elegibilidade.

### API gateway e agregação de respostas

Um ***API gateway*** é um serviço que recebe as chamadas dos clientes externos, encaminha cada uma ao serviço interno correspondente e aplica controles comuns a várias rotas. A **agregação de respostas**, que Richardson chama de composição de API, monta uma única resposta a partir de vários serviços internos. Na rede hospitalar, uma tela hipotética do atendimento presencial reuniria a cobertura de Elegibilidade e o horário livre de Agendamento, enquanto o Kong do laboratório faz só roteamento.

```mermaid
%%{init: {"sequence": {"width": 100, "actorMargin": 20}}}%%
sequenceDiagram
    participant A as Atendimento<br/>presencial
    participant G as API gateway
    participant E as Elegibilidade
    participant H as Agendamento
    A->>G: GET tela do beneficiário
    G->>E: consulta a cobertura
    G->>H: consulta o horário livre
    E-->>G: cobertura
    H-->>G: horário
    G-->>A: uma resposta agregada
```

**Texto alternativo:** o API gateway combina respostas de Elegibilidade e de Agendamento.

*Figura 8 — Agregação de respostas no API gateway. Fonte: curso.*

**Leitura textual:** o API gateway consulta Elegibilidade e Agendamento para o atendimento presencial e devolve uma única resposta com a cobertura e o horário livre.

### Backend for frontend

Um ***backend for frontend***, conhecido pela sigla BFF, é um *gateway* dedicado a um único tipo de cliente e mantido pela equipe que desenvolve esse cliente. Sam Newman descreveu o padrão em 2015 com base no uso que observou na REA e na SoundCloud, onde Phil Calçado deu ao padrão o nome *Backend For Frontend*. Na rede hospitalar, o portal parceiro e o atendimento presencial teriam BFFs separados, cada qual com os campos de que o seu cliente precisa.

```mermaid
flowchart TB
    P(["Portal parceiro"]) --> BP{{"BFF do portal<br/>equipe do portal"}}
    A(["Atendimento presencial"]) --> BA{{"BFF do atendimento<br/>equipe do atendimento"}}
    BP --> E["Elegibilidade"]
    BA --> E
```

**Texto alternativo:** cada consumidor tem um BFF mantido pela equipe do próprio cliente.

*Figura 9 — Um BFF para cada tipo de cliente. Fonte: curso.*

**Leitura textual:** cada consumidor chama o próprio BFF mantido pela equipe do cliente, que consulta Elegibilidade para montar a resposta do seu canal.

### Autenticação e autorização

**Autenticação** é a verificação da identidade de quem faz uma chamada, que pode ser uma pessoa ou um sistema consumidor. **Autorização** é a decisão sobre o que essa identidade pode fazer com um recurso, conforme as regras e o estado desse recurso. Na rede hospitalar, o Kong autentica o portal parceiro pela credencial, enquanto a restrição do portal aos beneficiários da própria carteira fica em Elegibilidade. A RFC 9110 separa a recusa por falta de identidade da recusa por falta de permissão, enquanto a RFC 6585 define a recusa por excesso de chamadas.

| Código | Significado e definição | Exemplo no caso hospitalar |
| --- | --- | --- |
| `401 Unauthorized` | Falta credencial válida, conforme a RFC 9110 | O portal parceiro chama a rota sem credencial |
| `403 Forbidden` | Identidade reconhecida sem permissão, conforme a RFC 9110 | O *token* é válido sem o escopo de consulta de elegibilidade |
| `429 Too Many Requests` | Limite de chamadas excedido, conforme a RFC 6585 | A quarta chamada no mesmo segundo é recusada pelo Kong |

```mermaid
flowchart TB
    P(["Portal parceiro"]) -->|"credencial"| K{{"Kong autentica"}}
    K -->|"sem credencial válida"| R1[/"401"/]
    K -->|"identidade confirmada"| E["Elegibilidade autoriza"]
    E -->|"fora da carteira"| R2[/"403"/]
    E -->|"beneficiário da carteira"| R3[/"200 com cobertura"/]
```

**Texto alternativo:** o Kong autentica o portal parceiro e Elegibilidade decide a autorização.

*Figura 10 — Autenticação na borda e autorização no serviço. Fonte: curso.*

**Leitura textual:** o Kong recusa com 401 a chamada sem credencial válida, enquanto Elegibilidade recusa com 403 a consulta a beneficiário fora da carteira do portal parceiro.

### API key

Uma ***API key*** é um identificador secreto atribuído a um sistema consumidor e enviado em cada chamada, em geral num cabeçalho HTTP. A chave identifica a aplicação e não carrega validade nem permissões, de modo que o servidor consulta um cadastro para saber a quem ela pertence. Na ODA 08, o *plugin* `key-auth` do Kong identifica o portal parceiro e o atendimento presencial por chaves próprias e recusa com `401` a chamada sem chave.

```mermaid
%%{init: {"sequence": {"width": 100, "actorMargin": 20}}}%%
sequenceDiagram
    participant P as Portal<br/>parceiro
    participant K as Kong key-auth
    participant C as Cadastro de<br/>consumidores
    participant E as Elegibilidade
    P->>K: GET com a chave do portal
    K->>C: a quem pertence a chave
    C-->>K: portal parceiro
    K->>E: chamada encaminhada
    E-->>K: 200
    K-->>P: 200 com cobertura
    P->>K: GET sem chave
    K-->>P: 401
```

**Texto alternativo:** o Kong identifica o portal parceiro pela chave enviada na chamada.

*Figura 11 — Identificação do consumidor por API key. Fonte: curso.*

**Leitura textual:** o Kong identifica no cadastro de consumidores a chave do portal parceiro antes de encaminhar a chamada e recusa com 401 a chamada sem chave.

### OAuth 2.0 e token de acesso

O **OAuth 2.0** é o *framework* de autorização delegada definido pela RFC 6749, que permite a um cliente obter acesso limitado a um recurso sem receber a senha do proprietário. Um ***token* de acesso** é a credencial com escopo e validade emitida pelo servidor de autorização e enviada no cabeçalho `Authorization: Bearer`, conforme a RFC 6750. Na rede hospitalar, o atendimento presencial é o cliente e o provedor de identidade é o servidor de autorização, enquanto Elegibilidade é o servidor de recursos.

```mermaid
%%{init: {"sequence": {"width": 100, "actorMargin": 20}}}%%
sequenceDiagram
    participant A as Atendimento<br/>presencial
    participant I as Provedor de<br/>identidade
    participant K as Kong
    participant E as Elegibilidade
    A->>I: credenciais do cliente
    I-->>A: token com escopo e validade
    A->>K: GET com Authorization Bearer
    K->>K: verifica o token
    K->>E: chamada encaminhada
    E-->>K: elegibilidade
    K-->>A: elegibilidade
```

**Texto alternativo:** o atendimento presencial obtém um token no provedor de identidade e o usa no Kong.

*Figura 12 — Obtenção e uso de um token de acesso. Fonte: curso.*

**Leitura textual:** o atendimento presencial troca as credenciais do cliente por um token no provedor de identidade, que o Kong verifica antes de encaminhar a chamada a Elegibilidade.

### JWT e assinatura

Um **JWT** é o *JSON Web Token* definido pela RFC 7519, formato compacto que transporta afirmações sobre um sujeito chamadas em inglês de *claims*, como `iss` para o emissor e `exp` para o fim da validade. A **assinatura** definida pela RFC 7515 permite ao *gateway* conferir com a chave pública do emissor que o conteúdo não foi alterado. Qualquer pessoa com o *token* lê o conteúdo, por isso um *token* da rede hospitalar não carrega dado clínico e tem validade medida em minutos.

```mermaid
flowchart TB
    I[["Provedor de identidade"]] -->|"assina com a chave privada"| T[/"JWT<br/>cabeçalho.claims.assinatura"/]
    T --> P(["Portal parceiro"])
    P -->|"Authorization Bearer"| K{{"Kong"}}
    I -.->|"publica a chave pública"| K
    K -->|"assinatura e exp válidas"| E["Elegibilidade"]
```

**Texto alternativo:** um JWT é assinado pelo provedor de identidade e verificado pelo Kong.

*Figura 13 — Assinatura e verificação de um JWT. Fonte: curso.*

**Leitura textual:** o Kong verifica com a chave pública do provedor de identidade a assinatura feita com a chave privada antes de chamar Elegibilidade.

### Escopo

Um **escopo** é o rótulo que delimita o que um *token* de acesso permite ao cliente fazer. A seção 3.3 da RFC 6749 define o escopo como uma lista de cadeias separadas por espaço, com significado definido pelo servidor de autorização. Na rede hospitalar, o Kong pode recusar com `403` um *token* sem o escopo hipotético `elegibilidade:consultar`, enquanto as regras sobre cada beneficiário continuam em Elegibilidade.

```mermaid
%%{init: {"sequence": {"width": 100, "actorMargin": 20}}}%%
sequenceDiagram
    participant P as Portal<br/>parceiro
    participant A as Atendimento<br/>presencial
    participant K as Kong
    participant E as Elegibilidade
    P->>K: token com o escopo
    K->>E: chamada encaminhada
    E-->>K: 200
    K-->>P: 200 com cobertura
    A->>K: token válido sem o escopo
    K-->>A: 403 Forbidden
```

**Texto alternativo:** o Kong aceita o token com escopo e recusa o token sem escopo.

*Figura 14 — Escopo verificado no Kong. Fonte: curso.*

**Leitura textual:** o Kong encaminha a chamada do portal parceiro com o escopo de consulta e devolve 403 ao token do atendimento presencial que não traz esse escopo.

### mTLS

O **TLS mútuo**, conhecido pela sigla mTLS, é a variante do TLS em que cliente e servidor verificam os certificados um do outro ao abrir a conexão. A RFC 8705 define o uso do mTLS para autenticar clientes no OAuth 2.0 e para vincular o *token* ao certificado do cliente. Na rede hospitalar, o mTLS permitiria a Elegibilidade confirmar pelo certificado que a chamada interna veio do serviço Exames.

```mermaid
flowchart TB
    C[["Autoridade certificadora"]] -->|"emite certificado"| X["Exames"]
    C -->|"emite certificado"| E["Elegibilidade"]
    X <-->|"cada lado verifica<br/>o certificado do outro"| E
```

**Texto alternativo:** Exames e Elegibilidade verificam os certificados um do outro na conexão.

*Figura 15 — Verificação mútua de certificados. Fonte: curso.*

**Leitura textual:** cada serviço verifica ao abrir a conexão o certificado que a autoridade certificadora emitiu para o outro.

## Resiliência na borda

### Limitação de taxa

A **limitação de taxa** é chamada em inglês de *rate limiting* e controla o número de chamadas que uma origem pode fazer numa janela de tempo, com recusa pelo código `429 Too Many Requests` da RFC 6585. No laboratório, o *plugin* `rate-limiting` do Kong aceita três chamadas por segundo de cada IP com a política `local`, que guarda a contagem na memória de cada réplica do Kong.

```mermaid
sequenceDiagram
    participant P as Portal<br/>parceiro
    participant K as Kong rate-limiting
    participant E as Elegibilidade
    loop 3 chamadas no mesmo segundo
        P->>K: GET
        K->>E: chamada encaminhada
        E-->>K: 200
        K-->>P: 200
    end
    P->>K: quarta chamada no mesmo segundo
    K-->>P: 429 com Retry-After
```

**Texto alternativo:** o Kong aceita três chamadas no mesmo segundo e recusa a quarta.

*Figura 16 — Limite de três chamadas por segundo no Kong. Fonte: curso.*

**Leitura textual:** as três primeiras chamadas do portal parceiro no mesmo segundo chegam a Elegibilidade, enquanto a quarta recebe do Kong o status 429 com o cabeçalho Retry-After.

### Disjuntor na borda

O **disjuntor** é chamado em inglês de *circuit breaker* e interrompe as chamadas a uma dependência quando as falhas recentes atingem um limite. Michael Nygard descreveu o padrão no livro *Release It!* de 2007 e Martin Fowler o detalhou no artigo *CircuitBreaker* de 2014. Na rede hospitalar, a resposta alternativa chamada em inglês de *fallback* é o `503` com o código `dependencia_indisponivel` descrito no [Módulo 3](../modulo-3-servicos/conceitos.md#chamadas-sincronas-e-falhas-parciais).

```mermaid
flowchart TB
    A(["Atendimento presencial"]) --> K{{"Kong com disjuntor"}}
    K --> F[/"Fechado"/]
    F -->|"chamadas seguem"| E["Elegibilidade"]
    F -->|"limite de falhas"| AB[/"Aberto"/]
    AB -->|"recusa sem rede"| R[/"503 dependencia_indisponivel"/]
    AB -->|"fim do tempo de abertura"| S[/"Semiaberto"/]
    S -->|"teste responde"| F
```

**Texto alternativo:** o disjuntor no Kong passa pelos estados fechado, aberto e semiaberto.

*Figura 17 — Estados do disjuntor aplicado no Kong. Fonte: curso.*

**Leitura textual:** o disjuntor fechado deixa as chamadas seguirem até o limite de falhas, quando abre e devolve 503 sem usar a rede até o teste do estado semiaberto responder.

### Cache no gateway

Um **cache no *gateway*** guarda respostas na borda para responder a chamadas repetidas sem chamar o serviço interno. O **tempo de vida** é conhecido pela sigla TTL de *time to live* e define por quanto tempo a resposta guardada é entregue, conforme a diretiva `max-age` do cabeçalho `Cache-Control` da RFC 9111. Na rede hospitalar, guardar a resposta de Elegibilidade aceita que um plano cancelado dentro do TTL apareça como vigente, escolha tratada em [Padrões e decisões](padroes-e-decisoes.md).

```mermaid
sequenceDiagram
    participant A as Atendimento<br/>presencial
    participant K as Kong com cache
    participant E as Elegibilidade
    A->>K: GET beneficiário X
    K->>E: cache vazio
    E-->>K: 200 com max-age
    K-->>A: 200
    A->>K: GET X dentro do TTL
    K-->>A: 200 do cache
```

**Texto alternativo:** a segunda consulta é respondida pelo cache do Kong.

*Figura 18 — Resposta servida pelo cache do Kong. Fonte: curso.*

**Leitura textual:** a primeira consulta passa por Elegibilidade e fica guardada no Kong, que responde à segunda consulta dentro do TTL sem chamar o serviço.

### Balanceamento de carga

O **balanceamento de carga** distribui as chamadas entre várias instâncias de um mesmo serviço. O balanceador de camada 4 decide pelo IP e pela porta, enquanto o de camada 7 decide pelo conteúdo da chamada HTTP. A **verificação de saúde**, chamada em inglês de *health check*, retira do balanceamento a instância com problema. Na rede hospitalar, o Kong distribui a rota de Elegibilidade entre as instâncias a e b e retira b depois de três falhas, como mostra [Padrões e decisões](padroes-e-decisoes.md).

```mermaid
flowchart TB
    P(["Portal parceiro"]) --> K{{"Kong na camada 7"}}
    A(["Atendimento presencial"]) --> K
    K -->|"chamadas com 200"| EA["Elegibilidade a"]
    K -.->|"retirada após 3 falhas"| EB["Elegibilidade b"]
```

**Texto alternativo:** o Kong distribui as chamadas entre as instâncias a e b de Elegibilidade.

*Figura 19 — Balanceamento entre as instâncias a e b. Fonte: curso.*

**Leitura textual:** o Kong distribui as chamadas dos dois consumidores entre as instâncias de Elegibilidade e passa a usar só a instância a depois de três falhas da instância b.

## Locais da política

### Aspecto transversal

Um **aspecto transversal** é chamado em inglês de *cross-cutting concern* e é uma necessidade presente em muitos serviços sem pertencer à regra de negócio de nenhum deles, como logs e rastreamento. O termo vem da programação orientada a aspectos proposta por Gregor Kiczales e colegas em 1997. Na rede hospitalar, Exames e Elegibilidade emitem logs com o *correlation ID* da chamada, embora nenhum dos dois tenha regra de negócio sobre logs.

```mermaid
flowchart TB
    X["Exames<br/>regra do pedido"] -->|"consulta"| E["Elegibilidade<br/>regra da cobertura"]
    X -->|"log com correlation ID"| L[["Saída de logs"]]
    E -->|"log com correlation ID"| L
    X -->|"spans"| C[["Collector"]]
    E -->|"spans"| C
```

**Texto alternativo:** Exames e Elegibilidade emitem os mesmos tipos de log e de span.

*Figura 20 — Logs e spans como aspecto transversal. Fonte: curso.*

**Leitura textual:** Exames e Elegibilidade têm regras de negócio próprias e emitem os mesmos logs com correlation ID e os mesmos spans enviados ao Collector.

### Chassi de microsserviços

Um **chassi de microsserviços** é chamado em inglês de *microservice chassis* e é um *framework* ou conjunto de bibliotecas que implementa os aspectos transversais dentro do processo de cada serviço. Chris Richardson descreve o padrão no microservices.io e cita o Spring Boot com o Spring Cloud em Java e o Go kit em Go. Na rede hospitalar, uma biblioteca comum a Exames e Elegibilidade poderia padronizar o formato dos logs e a propagação do contexto de *trace*.

```mermaid
flowchart TB
    subgraph PX["Processo de Exames"]
        X["Regra do pedido"] --> CX[["Chassi: logs,<br/>trace e configuração"]]
    end
    subgraph PE["Processo de Elegibilidade"]
        E["Regra da cobertura"] --> CE[["Chassi: logs,<br/>trace e configuração"]]
    end
    CX -->|"spans"| C[["Collector"]]
    CE -->|"spans"| C
```

**Texto alternativo:** a mesma biblioteca de chassi roda dentro do processo de cada serviço.

*Figura 21 — Chassi dentro do processo de cada serviço. Fonte: curso.*

**Leitura textual:** os processos de Exames e de Elegibilidade contêm a própria regra de negócio e uma cópia do mesmo chassi, que envia os spans ao Collector.

### Sidecar

Um ***sidecar*** é um processo ou contêiner auxiliar que roda ao lado de cada instância de serviço e implementa aspectos transversais fora do processo da aplicação. Chris Richardson registra o padrão no microservices.io, que Brendan Burns e David Oppenheimer descreveram em 2016 entre os padrões para sistemas baseados em contêineres. Na rede hospitalar, um Envoy no mesmo *pod* do Kubernetes que Elegibilidade receberia as conexões vindas de Exames.

```mermaid
flowchart TB
    subgraph POD["Pod de Elegibilidade"]
        S[["Sidecar Envoy"]] -->|"rede local"| E["Elegibilidade"]
    end
    X["Exames"] -->|"conexão de rede"| S
    S -->|"telemetria"| C[["Collector"]]
```

**Texto alternativo:** o sidecar Envoy e Elegibilidade rodam no mesmo pod do Kubernetes.

*Figura 22 — Sidecar no mesmo pod da instância. Fonte: curso.*

**Leitura textual:** a conexão de Exames chega ao sidecar Envoy no pod de Elegibilidade, que entrega a chamada ao serviço pela rede local e envia telemetria ao Collector.

### Service mesh

Uma ***service mesh*** é uma camada de infraestrutura que controla a comunicação entre serviços por *proxies* configurados por um plano de controle central, em geral na forma de *sidecars*. A documentação do Istio divide a malha num plano de dados formado pelos *proxies* Envoy e num plano de controle chamado istiod, que distribui configuração e certificados. Na rede hospitalar, a malha estabeleceria o mTLS entre Exames e Elegibilidade sem alteração no código dos dois serviços.

```mermaid
flowchart TB
    I[["istiod<br/>plano de controle"]]
    subgraph P1["Pod de Exames"]
        X["Exames"] --> SX[["Envoy"]]
    end
    subgraph P2["Pod de Elegibilidade"]
        SE[["Envoy"]] --> E["Elegibilidade"]
    end
    SX -->|"mTLS"| SE
    I -.->|"configuração e certificados"| SX
    I -.-> SE
```

**Texto alternativo:** o istiod configura os Envoy de dois pods que conversam por mTLS.

*Figura 23 — Plano de controle e plano de dados da malha. Fonte: curso.*

**Leitura textual:** o istiod envia configuração e certificados aos Envoy dos dois pods, enquanto a chamada de Exames chega por mTLS ao Envoy do pod de Elegibilidade.

### Configuração externalizada e segredo

A **configuração externalizada** fornece ao serviço na execução os valores que mudam entre ambientes, de modo que a mesma imagem de contêiner roda em teste e em produção. Um **segredo** é um valor de configuração cuja divulgação compromete a segurança, como uma senha de banco guardada num cofre com controle de acesso como o HashiCorp Vault. No laboratório, Elegibilidade recebe a variável `DATABASE_URL` com uma credencial didática gravada no arquivo do Docker Compose, que não serve de modelo para produção.

```mermaid
flowchart TB
    I[/"Imagem única de Elegibilidade"/] --> T["Elegibilidade em teste"]
    I --> PR["Elegibilidade em produção"]
    VT[/"Compose: DATABASE_URL"/] -->|"variável"| T
    V[["Cofre de segredos"]] -->|"credencial do banco"| PR
    T --> DT[("Banco de teste")]
    PR --> DP[("Banco de produção")]
```

**Texto alternativo:** a mesma imagem de Elegibilidade recebe configuração de fora em cada ambiente.

*Figura 24 — Mesma imagem com configuração de cada ambiente. Fonte: curso.*

**Leitura textual:** a mesma imagem de Elegibilidade recebe DATABASE_URL do Compose em teste e recebe a credencial do banco do cofre de segredos em produção.

### Comparação dos locais de aplicação da política

A tabela compara os locais de um aspecto transversal pelo lugar onde o componente roda e pela equipe que o mantém.

| Local | Onde roda | Quem mantém | Exemplo no caso hospitalar |
| --- | --- | --- | --- |
| *API gateway* | Na borda, em processo compartilhado por várias rotas | Equipe de plataforma | O Kong limita as chamadas e atribui o *correlation ID* |
| BFF | Na borda, em processo dedicado a um tipo de cliente | Equipe do cliente atendido | O BFF hipotético do portal parceiro |
| Chassi de microsserviços | Dentro do processo de cada serviço | Equipe de plataforma | Uma biblioteca comum de logs de Exames e Elegibilidade |
| *Sidecar* | Em processo próprio ao lado de cada instância | Equipe de plataforma | O Envoy que estabelece mTLS entre Exames e Elegibilidade |

```mermaid
flowchart TB
    P(["Portal parceiro"]) --> B{{"BFF do portal<br/>formato da resposta"}}
    B --> K{{"Kong<br/>autenticação, limite, correlação"}}
    K --> S[["Sidecar<br/>mTLS e telemetria"]]
    S --> E["Elegibilidade com chassi<br/>regra da cobertura"]
```

**Texto alternativo:** uma chamada passa pelo BFF, pelo Kong e pelo sidecar até o serviço.

*Figura 25 — Locais de aplicação da política no percurso de uma chamada. Fonte: curso.*

**Leitura textual:** a chamada do portal parceiro atravessa o BFF do portal e o Kong antes do sidecar de Elegibilidade, onde o chassi convive com a regra da cobertura.

## Evidência em execução

![Uma requisição atravessa o gateway com política e recebe um identificador de correlação antes de chegar ao serviço, que produz logs estruturados, traces e uma medida de limite.](../assets/images/m04-governanca-observavel.png)

*Figura 26 — Política aplicada e evidência observável em execução. Fonte: curso.*

**Leitura textual da figura:** a requisição entra pelo gateway, onde uma política de rota ou de limite é aplicada. O gateway acrescenta um identificador de correlação antes de encaminhar a chamada ao serviço. A execução produz logs estruturados e traces relacionados, enquanto a métrica de limite mostra quantas requisições foram recusadas ou aceitas. Nenhum desses sinais deve conter nome de paciente ou outro dado clínico identificável da rede hospitalar.

### Rastreabilidade

**Rastreabilidade** é a capacidade de reconstituir uma operação a partir do contrato e da configuração em vigor, junto com o *correlation ID* e os logs e *traces* que ela produziu. Na rede hospitalar, a investigação de uma consulta lenta começa pelo `X-Correlation-ID` devolvido ao atendimento presencial e termina no *trace* consultado no Jaeger.

```mermaid
flowchart TB
    A(["Atendimento presencial"]) -->|"informa o X-Correlation-ID"| Q[/"Investigação"/]
    Q -->|"filtra por correlation_id"| L[["Logs de Elegibilidade"]]
    Q -->|"busca pela tag correlation.id"| J[["Jaeger"]]
    J --> S[/"Spans do Kong e de<br/>Elegibilidade com duração"/]
```

**Texto alternativo:** o identificador de correlação leva aos logs e ao trace da operação.

*Figura 27 — Reconstituição de uma operação pelo identificador de correlação. Fonte: curso.*

**Leitura textual:** o X-Correlation-ID informado pelo atendimento presencial filtra os logs de Elegibilidade e localiza no Jaeger os spans da operação com a duração de cada um.

### Logs

Um **log** estruturado é o registro de um evento com o instante e cada informação num campo nomeado, o que permite filtrar falhas sem depender da frase escrita pelo programador. No laboratório, Elegibilidade grava ao fim de cada chamada um registro JSON com o serviço e o modelo da rota, além do código de resposta e do `correlation_id`.

```mermaid
flowchart TB
    A(["Atendimento presencial"]) --> K{{"Kong"}}
    K -->|"X-Correlation-ID"| E["Elegibilidade"]
    E --> L[/"Log JSON: service, route,<br/>status_code, correlation_id"/]
    L --> S[["Saída do contêiner"]]
```

**Texto alternativo:** Elegibilidade grava um log JSON com o identificador recebido do Kong.

*Figura 28 — Log estruturado de Elegibilidade. Fonte: curso.*

**Leitura textual:** Elegibilidade recebe do Kong o cabeçalho X-Correlation-ID e grava na saída do contêiner um log JSON com os campos service, route, status_code e correlation_id.

### Métricas

Uma **métrica** é uma medida numérica agregada ao longo do tempo, como a contagem de respostas `429` ou a distribuição da duração das chamadas. Um rótulo de métrica com valores ilimitados, como o identificador do paciente, multiplica as séries armazenadas e expõe dado pessoal. Na rede hospitalar, a contagem de recusas `429` mostra se o limite do Kong recusa tráfego legítimo do atendimento presencial.

```mermaid
flowchart TB
    K{{"Kong"}} -->|"cada resposta"| M[["Contador de respostas"]]
    M --> R1[/"rota elegibilidades<br/>status 200"/]
    M --> R2[/"rota elegibilidades<br/>status 429"/]
    M -.->|"rótulo evitado"| X[/"identificador do paciente"/]
```

**Texto alternativo:** um contador do Kong separa as séries por rota e status, sem rótulo de paciente.

*Figura 29 — Métrica com rótulos estáveis. Fonte: curso.*

**Leitura textual:** cada resposta do Kong incrementa um contador separado pelos rótulos de rota e de status, sem usar o identificador do paciente como rótulo.

### Traces e contexto de rastreamento

Um ***trace*** é o registro do percurso de uma operação pelos componentes de um sistema distribuído, com a duração de cada etapa, chamada em inglês de *span*. A recomendação W3C Trace Context define o cabeçalho `traceparent`, que leva os identificadores do *trace* e do *span* pai de um componente para o seguinte. No laboratório, o Kong extrai e injeta esse contexto no formato W3C, enquanto o *correlation ID* serve de identificador de busca legível por pessoas.

| Característica | *Correlation ID* | `traceparent` |
| --- | --- | --- |
| Definição | Convenção de cada organização, sem norma única | Recomendação W3C Trace Context |
| Cabeçalho no laboratório | `X-Correlation-ID`, gerado pelo Kong como UUID quando ausente | `traceparent`, extraído e injetado pelo Kong no formato W3C |
| Uso principal | Buscar nos logs a operação relatada pelo consumidor | Montar a árvore de *spans* no Jaeger |
| Devolvido ao consumidor | Sim, o Kong ecoa o cabeçalho na resposta | Não é devolvido na configuração do laboratório |

```mermaid
flowchart TB
    A(["Atendimento presencial"]) --> K{{"Kong"}}
    K -->|"traceparent"| E["Elegibilidade"]
    K -->|"span pai"| C[["Collector"]]
    E -->|"span filho"| C
    C -->|"trace com os dois spans"| J[["Jaeger"]]
```

**Texto alternativo:** o Kong propaga o traceparent e os spans chegam ao Jaeger pelo Collector.

*Figura 30 — Propagação do contexto e montagem do trace. Fonte: curso.*

**Leitura textual:** o Kong propaga o traceparent a Elegibilidade, enquanto os spans dos dois componentes chegam ao Jaeger pelo Collector e formam um único trace.

### SLO e orçamento de erro

Um **SLO** é o *Service Level Objective* que define a meta de qualidade sobre um indicador medido numa janela de tempo. O livro *Site Reliability Engineering* publicado pelo Google em 2016 chama esse indicador de SLI e distingue o SLO do SLA, que é o acordo contratual com consequência quando a meta não é cumprida. O **orçamento de erro** é chamado em inglês de *error budget* e corresponde às falhas que o SLO admite, de modo que a meta de 999 sucessos em cada mil chamadas deixa uma falha por mil como orçamento. Na rede hospitalar, um SLI possível é a proporção de consultas a Elegibilidade concluídas abaixo de 300 milissegundos em 30 dias.

```mermaid
flowchart TB
    A(["Atendimento presencial"]) -->|"consultas"| E["Elegibilidade"]
    E -->|"spans com duração"| C[["Collector"]]
    C --> I[/"SLI: proporção<br/>abaixo de 300 ms"/]
    I --> O[/"SLO: meta em 30 dias"/]
    O --> B[/"Orçamento de erro restante"/]
    B -->|"esgotado"| D[/"Prioridade para<br/>confiabilidade"/]
```

**Texto alternativo:** a duração das consultas a Elegibilidade alimenta o SLI e o SLO.

*Figura 31 — Do SLI ao orçamento de erro de Elegibilidade. Fonte: curso.*

**Leitura textual:** os spans das consultas a Elegibilidade formam o SLI avaliado pelo SLO de 30 dias, cujo orçamento de erro esgotado leva a equipe a priorizar a confiabilidade.
