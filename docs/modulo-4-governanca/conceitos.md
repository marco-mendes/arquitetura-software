# Conceitos

Os exemplos desta página vêm do caso usado ao longo do curso, a plataforma de uma rede hospitalar fictícia que atende pacientes de planos de saúde. Quando um médico pede um exame, a recepção registra o pedido no serviço de **Exames**. Antes de gravar o pedido, Exames consulta o serviço de **Elegibilidade**, que decide se o beneficiário pode usar o plano de saúde naquele momento.

Neste módulo o serviço Elegibilidade passa a receber chamadas externas pela rota pública `/hospital/elegibilidades`, publicada no Kong do laboratório da [Oficina de ferramentas](oficina-de-ferramentas.md). A rota limita a três por segundo o número de chamadas aceitas de cada endereço IP e atribui a cada operação um identificador de correlação, chamado em inglês de *correlation ID*. O OpenTelemetry transporta o contexto de rastreamento de cada chamada até o Jaeger, onde a operação pode ser consultada depois de concluída.

## Governança e política

### Governança

Uma arquitetura distribuída repete as mesmas decisões a cada serviço novo, como a definição de quem publica uma API e de quem pode alterá-la. Outras decisões recorrentes tratam do volume de tráfego que a API suporta e da indisponibilidade que os consumidores aceitam. **Governança** é o conjunto de decisões e responsabilidades que torna essas escolhas explícitas e verificáveis, de modo que elas deixem de depender da memória de pessoas específicas.

Sam Newman trata a governança no capítulo sobre o arquiteto evolutivo da segunda edição de *Building Microservices* como uma responsabilidade do arquiteto exercida em colaboração com as equipes. Os padrões comuns propostos nesse capítulo são adotados pelas equipes porque facilitam o trabalho delas. Neste curso a forma mínima de governança é um acordo curto, acessível e verificável que dispensa um comitê de aprovação para cada mudança. Na rede hospitalar, a regra de que toda chamada pública a Elegibilidade passa pelo Kong com limite por origem é uma decisão de governança, porque vale para todos os consumidores da rota e tem um responsável declarado.

### Governança em tempo de projeto e em tempo de execução

A governança atua em dois momentos do ciclo de vida de uma API. O tempo de projeto é chamado em inglês de *design-time* e reúne as decisões tomadas antes da entrega, como a revisão de um contrato OpenAPI e o registro de uma decisão arquitetural. Esse registro é conhecido pela sigla ADR, de *Architecture Decision Record*. Ele guarda o contexto e a decisão tomada junto com as consequências aceitas pela equipe.

O tempo de execução é chamado em inglês de *runtime* e reúne os controles aplicados pela infraestrutura e pelo código enquanto o sistema atende chamadas reais, junto com os sinais que esses controles emitem. Uma resposta `429` reproduzível e um *trace* consultável no Jaeger pertencem ao tempo de execução, porque mostram se o sistema fez o que foi decidido no tempo de projeto.

| Momento | Pergunta que orienta o momento | Artefatos típicos | Exemplo no caso hospitalar |
| --- | --- | --- | --- |
| Tempo de projeto | O que será permitido e por qual motivo | Contrato OpenAPI, ADR, catálogo, convenção de versões | Revisão do contrato da rota `/hospital/elegibilidades` antes da publicação |
| Tempo de execução | O sistema fez o que foi decidido | Configuração aplicada, logs, métricas, traces | Recusa com `429` da quarta chamada de um mesmo IP dentro do mesmo segundo |

Os dois momentos dependem um do outro, porque sinais coletados sem uma intenção declarada não indicam o que deve ser conferido pela equipe. Uma intenção declarada sem sinais em execução também não pode ser confirmada. A Figura 1 mostra como o tempo de projeto alimenta o tempo de execução até a revisão do SLO.

```mermaid
flowchart TB
    D["Tempo de projeto: contrato, ADR, catálogo"] --> P["Política verificável"]
    P --> G["Gateway: rota, limite, correlação"]
    P --> S["Serviço: regra e autorização de domínio"]
    G --> O["Tempo de execução: logs, métricas, traces"]
    S --> O
    O --> R["Revisão do SLO e da decisão"]
```

**Texto alternativo:** fluxo vertical em que contratos e ADRs definem uma política aplicada pelo gateway e pelo serviço, cujos sinais alimentam a revisão do SLO.

*Figura 1 — Contrato, política e evidência em dois momentos. Fonte: curso.*

**Leitura textual:** o contrato, a ADR e o catálogo do tempo de projeto orientam uma política verificável. O gateway aplica a parte da política que trata de rota, limite e correlação, enquanto o serviço aplica a regra e a autorização de domínio. Os dois componentes emitem logs, métricas e traces em tempo de execução, que sustentam a revisão do SLO e da decisão que originou a política.

### Política verificável {#politica-como-hipotese-executavel}

Uma **política verificável** é uma regra de governança escrita de modo que o seu cumprimento possa ser conferido por configuração, por teste ou por consulta de telemetria. O texto de uma política útil declara a intenção e o responsável, o local de aplicação e a evidência esperada, além da condição que obriga a equipe a revisá-la. Uma política que só existe numa apresentação não governa o comportamento do sistema em execução, porque nenhum componente a aplica e nenhum sinal mostra o seu efeito.

As políticas são classificadas pelo momento em que atuam em relação à falha que pretendem controlar, como mostra a tabela.

| Tipo de política | Momento de atuação | Exemplo no caso hospitalar |
| --- | --- | --- |
| Preventiva | Antes de a falha acontecer | Uma verificação automática do contrato recusa uma rota sem descrição de erro antes da entrega |
| Detectiva | Depois de a falha acontecer | Uma métrica conta as respostas `5xx` da rota de Elegibilidade a cada minuto |
| Corretiva | Depois de a falha ser detectada | Um alerta abre a investigação quando a contagem de respostas `5xx` ultrapassa o limite combinado |

Um alerta corretivo inicia a investigação de uma falha sem alterar por conta própria uma regra de domínio, que continua sob a decisão da equipe responsável pela capacidade. A política deixa explícita a ligação entre a intenção e a evidência, como no encadeamento da política de limitar a entrada pública de Elegibilidade.

1. A política declara que a entrada pública de Elegibilidade aceita até três chamadas por segundo de cada IP.
2. A configuração do Kong aplica o *plugin* `rate-limiting` com esse limite.
3. Um teste envia mais chamadas do que o limite e recebe `429 Too Many Requests`.
4. Uma métrica conta as recusas por `429` ao longo do dia.
5. A equipe revisa o limite quando a métrica mostra recusas a consumidores legítimos.

Essa ligação permite tratar a política como uma hipótese executável, porque a métrica de recusas mostra se o limite escolhido protege o serviço sem recusar o tráfego normal da recepção.

### Catálogo de serviços

Um **catálogo de serviços** é o registro consultável das capacidades publicadas por uma organização, com as informações de que um consumidor precisa para usar uma API sem descobri-la por tentativa. Martin Fowler chamou de *humane registry* um catálogo escrito para leitores humanos, que reúne a documentação produzida pelas equipes com dados coletados automaticamente dos sistemas. A lista reúne as informações que o catálogo registra para cada capacidade publicada na organização.

- Nome orientado ao negócio e equipe responsável.
- Consumidores conhecidos e canal de suporte.
- Contrato publicado e versão em vigor.
- Dados sob responsabilidade da capacidade.
- Dependências de outros serviços.
- SLO declarado para a capacidade.

Na rede hospitalar, a entrada de Elegibilidade no catálogo informa que Exames é um consumidor conhecido e que a equipe de Elegibilidade responde pelos dados de vínculo e vigência do plano. O catálogo de serviços é diferente do registro de serviços descrito por Chris Richardson, chamado em inglês de *service registry*, como mostra a tabela.

| Conceito | Leitor principal | Conteúdo | Momento de atualização |
| --- | --- | --- | --- |
| Catálogo de serviços | Pessoas das equipes consumidoras | Nome, responsável, contrato, versão e SLO | A cada mudança de contrato ou de responsável |
| Registro de serviços | Programas clientes e balanceadores de carga | Endereço de rede de cada instância em execução | A cada instância iniciada ou encerrada |

### Ownership

**Propriedade**, chamada em inglês de *ownership*, é a atribuição de uma capacidade a uma equipe com autoridade e contexto para priorizar a correção e a evolução dessa capacidade até a sua retirada. Sam Newman distingue em *Building Microservices* a propriedade forte da propriedade coletiva. Na propriedade forte só a equipe dona altera o serviço, enquanto na propriedade coletiva várias equipes podem alterar o mesmo serviço. A propriedade também informa quem aprova uma mudança incompatível de contrato e quem responde pela qualidade do dado.

Na rede hospitalar, a equipe de Elegibilidade aprova qualquer mudança que remova um campo da resposta consultada por Exames e responde pela regra de vigência do plano. Num banco, a equipe de crédito tem o mesmo papel em relação ao contrato de análise de proposta usado pelos canais de atendimento. A propriedade define quem decide e quem responde pelo dado sem atribuir culpa automática à equipe quando uma falha acontece em produção.

### Versionamento

**Versionamento** é a prática de identificar cada versão publicada de um contrato e de controlar a passagem dos consumidores de uma versão para a seguinte. A distinção que orienta o versionamento separa as mudanças compatíveis das incompatíveis.

| Tipo de mudança | Efeito sobre os consumidores | Exemplo no contrato de Elegibilidade |
| --- | --- | --- |
| Compatível | Os consumidores existentes continuam funcionando sem alteração | Acrescentar um campo opcional à resposta |
| Incompatível | Algum consumidor existente deixa de funcionar | Remover um campo que Exames lê ou mudar o significado de um código de resposta |

Uma mudança incompatível exige uma versão nova, um plano de migração e um período de descontinuação, em que a versão antiga continua disponível com data de retirada anunciada. O cabeçalho HTTP `Sunset`, definido na RFC 8594, informa ao consumidor a data provável a partir da qual um recurso deixará de responder. O versionamento liga os dois momentos da governança, porque o contrato é decidido em tempo de projeto e os logs de tempo de execução mostram quais consumidores ainda usam a versão antiga antes da retirada.

### Mediação

**Mediação** é a aplicação de uma política comum entre o consumidor e a capacidade por um componente intermediário que não toma a decisão de domínio. Um *gateway* pode mediar a rota e a identidade técnica do consumidor, além do limite de chamadas e da propagação de contexto, enquanto um *broker* de mensagens media a entrega de eventos entre produtores e consumidores. Nenhum desses componentes decide se o plano de um beneficiário está vencido, porque essa regra pertence ao serviço Elegibilidade e ao seu modelo de domínio.

## Segurança na borda

A borda é o limite entre a rede interna da organização e os consumidores que chamam as suas APIs de fora dela. Na rede hospitalar, o sistema da recepção chama Elegibilidade através do Kong, que fica na borda e recebe a chamada antes do serviço.

### API gateway e agregação de respostas

Um ***API gateway*** é um serviço que recebe as chamadas dos clientes externos e as encaminha aos serviços internos, aplicando no percurso controles comuns a várias rotas. Chris Richardson descreve o padrão no site microservices.io, que o relaciona à composição de respostas de vários serviços. No livro *Microservices Patterns* o mesmo autor separa o roteamento das chamadas das funções de borda, chamadas em inglês de *edge functions*. As funções de borda incluem a autenticação e a limitação de taxa, além do cache e da coleta de métricas e de logs das chamadas.

A **agregação de respostas**, que Richardson chama de composição de API, é a montagem de uma única resposta a partir de chamadas a vários serviços internos. Numa loja virtual, a página de um produto pode reunir numa só chamada os dados do catálogo, a quantidade em estoque e as avaliações dos compradores. Na rede hospitalar, uma tela hipotética da recepção poderia reunir a cobertura informada por Elegibilidade e o próximo horário livre informado por Agendamento.

O Kong do laboratório faz só roteamento, sem agregação, porque encaminha a rota `/hospital/elegibilidades` ao serviço Elegibilidade depois de remover o prefixo `/hospital` do caminho.

### Backend for frontend

Um ***backend for frontend***, conhecido pela sigla BFF, é um *gateway* dedicado a um único tipo de cliente e mantido pela equipe que desenvolve esse cliente. Sam Newman descreveu o padrão em 2015 com base no uso que observou na REA e na SoundCloud, onde Phil Calçado deu ao padrão o nome *Backend For Frontend*. Chris Richardson registra o padrão no microservices.io como uma variação do *API gateway*. O BFF devolve a cada cliente apenas os campos e o formato de que ele precisa, sem obrigar os demais clientes a receber a mesma resposta.

Numa loja virtual, o aplicativo móvel e o site têm BFFs separados, porque o aplicativo do celular usa respostas menores do que as exibidas na página do navegador. Na rede hospitalar, um aplicativo hipotético do beneficiário teria um BFF próprio e distinto do *backend* usado pelo sistema da recepção, já que o beneficiário consulta só o próprio plano.

### Autenticação e autorização

**Autenticação** é a verificação da identidade de quem faz uma chamada, seja uma pessoa ou um sistema. **Autorização** é a decisão sobre o que essa identidade já verificada pode fazer com um recurso específico. As duas verificações usam informações diferentes, porque a autenticação depende de uma credencial e a autorização depende também das regras e do estado do recurso.

Na rede hospitalar, o *gateway* pode autenticar o sistema da recepção pela credencial que ele apresenta em cada chamada. A decisão de que só o médico solicitante pode ver o resultado de um exame depende dos dados do pedido, motivo pelo qual essa autorização fica no serviço Exames. A RFC 9110 define a semântica do HTTP e separa as recusas por falta de identidade das recusas por falta de permissão. A RFC 6585 acrescenta a essas duas a recusa por excesso de chamadas.

| Código | Significado | Definição | Exemplo no caso hospitalar |
| --- | --- | --- | --- |
| `401 Unauthorized` | A chamada não tem credencial válida | RFC 9110, com o cabeçalho `WWW-Authenticate` indicando como se autenticar | O sistema da recepção chama a rota sem *token* de acesso |
| `403 Forbidden` | A identidade foi reconhecida sem permissão para a operação | RFC 9110 | O *token* é válido sem o escopo de consulta de elegibilidade |
| `429 Too Many Requests` | A origem excedeu o limite de chamadas | RFC 6585, com o cabeçalho opcional `Retry-After` | A quarta chamada do mesmo IP dentro de um segundo é recusada pelo Kong |

O nome `Unauthorized` do código `401` descreve mal o seu uso, porque a RFC 9110 o reserva para a falta de autenticação válida e deixa a falta de permissão para o código `403`.

### API key

Uma ***API key*** é um identificador secreto atribuído a um sistema consumidor e enviado em cada chamada, em geral num cabeçalho HTTP. A chave identifica a aplicação que chama a API, sem informação sobre a pessoa que usa essa aplicação. Uma chave comum não carrega prazo de validade nem lista de permissões, de modo que o servidor precisa consultar um cadastro para saber a quem ela pertence e o que ela autoriza.

O Kong tem um *plugin* de autenticação por chave que recusa com `401` as chamadas sem chave válida. Na rede hospitalar, um laboratório parceiro hipotético poderia receber uma chave própria para consultar a rota de Elegibilidade, o que permitiria identificar e limitar as chamadas desse parceiro.

### OAuth 2.0 e token de acesso

O **OAuth 2.0** é o *framework* de autorização delegada definido pela RFC 6749, publicada em 2012 pela IETF. Ele permite que um cliente obtenha acesso limitado a um recurso sem receber a senha do proprietário desse recurso. A RFC 6749 define os quatro papéis apresentados na tabela, com um exemplo de cada papel no caso hospitalar.

| Papel | Definição na RFC 6749 | Exemplo no caso hospitalar |
| --- | --- | --- |
| Proprietário do recurso | Entidade capaz de conceder acesso ao recurso protegido | A rede hospitalar, dona dos dados de elegibilidade |
| Cliente | Aplicação que pede acesso em nome do proprietário | O sistema da recepção |
| Servidor de autorização | Servidor que emite os *tokens* de acesso ao cliente depois de autenticar o proprietário do recurso e obter a autorização dele | Um provedor de identidade da rede hospitalar |
| Servidor de recursos | Servidor que guarda o recurso e aceita *tokens* de acesso | O serviço Elegibilidade, protegido pelo *gateway* |

Um ***token* de acesso** é a credencial emitida pelo servidor de autorização que representa uma autorização concedida ao cliente, com escopo e prazo de validade. A RFC 6750 define o uso do *token* do tipo portador, chamado em inglês de *bearer token*, enviado no cabeçalho `Authorization: Bearer`. Quando dois sistemas conversam sem um usuário envolvido, o cliente usa a concessão por credenciais do cliente, chamada em inglês de *client credentials grant*.

O OAuth 2.0 trata de autorização. A identificação do usuário final exige a camada do OpenID Connect, que acrescenta ao OAuth um *token* de identidade com os dados de quem fez o login. A Figura 2 mostra a obtenção e o uso de um *token* de acesso pelo sistema da recepção.

```mermaid
sequenceDiagram
    participant R as Sistema da recepção
    participant A as Servidor de autorização
    participant G as Gateway
    participant E as Elegibilidade
    R->>A: Credenciais do cliente
    A-->>R: Token de acesso assinado com escopo e validade
    R->>G: GET com Authorization Bearer
    G->>G: Verifica assinatura, validade e escopo
    G->>E: Chamada encaminhada
    E->>E: Decide a cobertura pelas regras do plano
    E-->>G: Resposta de elegibilidade
    G-->>R: Resposta de elegibilidade
```

**Texto alternativo:** diagrama de sequência em que o sistema da recepção obtém um token de acesso e o usa numa chamada que o gateway verifica antes de encaminhar a Elegibilidade.

*Figura 2 — Obtenção e uso de um token de acesso. Fonte: curso.*

**Leitura textual:** o sistema da recepção apresenta as suas credenciais ao servidor de autorização e recebe um token de acesso assinado, com escopo e validade. Em seguida o sistema envia a chamada ao gateway com o token no cabeçalho de autorização. O gateway verifica a assinatura, a validade e o escopo antes de encaminhar a chamada a Elegibilidade, que decide a cobertura pelas regras do plano e devolve a resposta pelo mesmo percurso.

A tabela resume a diferença entre os dois tipos de credencial de sistema descritos nesta seção.

| Característica | API key | Token de acesso OAuth 2.0 |
| --- | --- | --- |
| Emissor | O próprio provedor da API, por cadastro | Um servidor de autorização |
| Prazo de validade | Indeterminado até a revogação | Curto e declarado no próprio *token* |
| Permissões | Consultadas num cadastro do provedor | Declaradas como escopo no próprio *token* |
| Verificação | Consulta ao cadastro de chaves | Verificação da assinatura ou consulta ao servidor de autorização |

### JWT e assinatura

Um **JWT**, sigla de *JSON Web Token*, é o formato compacto definido pela RFC 7519 de 2015 para transportar afirmações sobre um sujeito entre duas partes. Cada afirmação é chamada em inglês de *claim*. O padrão registra *claims* como `iss` para o emissor e `sub` para o sujeito, além de `aud` para o destinatário e `exp` para o fim da validade. Na forma mais comum, o JWT tem três partes codificadas em Base64URL e separadas por um caractere de período, que são o cabeçalho e o conjunto de *claims* seguidos da assinatura.

A **assinatura** é calculada pelo emissor sobre o cabeçalho e as *claims* conforme a RFC 7515. Ela permite ao destinatário verificar que o conteúdo não foi alterado e que veio do emissor esperado. Com algoritmos assimétricos como o RS256, o servidor de autorização assina com a sua chave privada e o *gateway* verifica com a chave pública, sem consultar o servidor a cada chamada. O conteúdo de um JWT assinado pode ser lido por qualquer pessoa que tenha o *token*, de modo que um *token* da rede hospitalar não deve carregar nome de paciente nem dado clínico.

Um JWT continua válido até o instante registrado em `exp`, mesmo que o acesso do cliente tenha sido revogado antes desse instante. Por isso os *tokens* de acesso costumam ter validade curta, medida em minutos, enquanto o cliente obtém um *token* novo junto ao servidor de autorização quando o anterior expira.

### Escopo

Um **escopo** é o rótulo que delimita o que um *token* de acesso permite ao cliente fazer. A seção 3.3 da RFC 6749 define o escopo como uma lista de cadeias de caracteres separadas por espaço, cujo significado é definido pelo servidor de autorização. Na rede hospitalar, um escopo hipotético `elegibilidade:consultar` permitiria ao sistema da recepção consultar a cobertura sem permitir a alteração de dados do plano.

O escopo delimita a operação permitida ao cliente, enquanto as regras do domínio sobre cada registro ficam no serviço dono do dado. O *gateway* pode recusar com `403` uma chamada sem o escopo `elegibilidade:consultar`, enquanto a decisão de que um médico só vê o resultado dos exames que ele mesmo pediu continua no serviço Exames.

### mTLS

O **TLS mútuo**, conhecido pela sigla mTLS, é a variante do protocolo TLS em que o cliente e o servidor apresentam certificados e verificam a identidade um do outro durante o estabelecimento da conexão. No TLS usado pelos navegadores, só o servidor apresenta certificado. A RFC 8705, de 2020, define o uso do mTLS para autenticar clientes no OAuth 2.0 e para vincular um *token* de acesso ao certificado do cliente que o recebeu.

O vínculo descrito na RFC 8705 faz com que um *token* copiado por terceiros seja recusado, porque o servidor de recursos confere se o certificado da conexão é o mesmo registrado no *token*. Na rede hospitalar, o mTLS entre Exames e Elegibilidade permitiria a Elegibilidade confirmar pelo certificado que a chamada interna veio do serviço Exames.

## Resiliência na borda

### Limitação de taxa

A **limitação de taxa**, chamada em inglês de *rate limiting*, é o controle do número de chamadas que uma origem pode fazer a uma API dentro de uma janela de tempo. Ela protege o serviço contra sobrecarga e uso abusivo, comunicando a recusa com o código `429 Too Many Requests` definido na RFC 6585. A limitação de taxa não decide se uma pessoa tem direito a um recurso, decisão que pertence à autorização.

Os algoritmos de limitação diferem na forma de contar as chamadas dentro do tempo.

| Algoritmo | Forma de contagem |
| --- | --- |
| Janela fixa | Conta as chamadas em intervalos fixos, como cada segundo do relógio, e zera a contagem no início do intervalo seguinte |
| Janela deslizante | Conta as chamadas no intervalo que termina no instante atual, o que suaviza o efeito da passagem de um intervalo para o seguinte |
| Balde de fichas, em inglês *token bucket* | Gera fichas a uma taxa constante e consome uma ficha por chamada, o que admite rajadas até o tamanho do balde |
| Balde furado, em inglês *leaky bucket* | Enfileira as chamadas e as libera a uma vazão constante |

No laboratório, o *plugin* `rate-limiting` do Kong aceita três chamadas por segundo de cada IP com a política `local`, que guarda a contagem na memória de cada instância do Kong. Com várias réplicas do *gateway*, a política `local` deixa de coordenar a contagem entre elas. Nesse caso o limite efetivo passa a ser o limite configurado multiplicado pelo número de réplicas.

### Disjuntor na borda

O **disjuntor** é chamado em inglês de *circuit breaker* e interrompe as chamadas a uma dependência quando as falhas recentes atingem um limite configurado. Michael Nygard descreveu o padrão no livro *Release It!*, publicado em 2007 e revisto na segunda edição de 2018. Martin Fowler detalhou o mesmo padrão no artigo *CircuitBreaker*, publicado em 2014 no seu site. O [Módulo 3](../modulo-3-servicos/padroes-e-decisoes.md#disjuntor) mostra o disjuntor implementado dentro do serviço Exames. O mesmo mecanismo também pode ser aplicado no *gateway* em frente a um serviço interno.

O disjuntor tem três estados. No estado **fechado** as chamadas seguem para a dependência e as falhas são contadas. No estado **aberto** as chamadas são recusadas de imediato, sem uso da rede, durante um tempo de abertura configurado. No estado **semiaberto**, chamado de meio-aberto no Módulo 3 e de *half-open* em inglês, uma chamada de teste é liberada para verificar se a dependência voltou.

```mermaid
flowchart TB
    F["Fechado: chamadas seguem para Elegibilidade"] -->|"limite de falhas atingido"| A["Aberto: chamadas recusadas sem uso da rede"]
    A -->|"fim do tempo de abertura"| S["Semiaberto: uma chamada de teste é liberada"]
    S -->|"chamada de teste responde"| F
    S -->|"chamada de teste falha"| A
```

**Texto alternativo:** fluxo vertical com os estados fechado, aberto e semiaberto do disjuntor e as condições de transição entre eles.

*Figura 3 — Estados do disjuntor aplicado na borda. Fonte: curso.*

**Leitura textual:** no estado fechado as chamadas seguem para Elegibilidade. Quando o limite de falhas é atingido, o disjuntor passa ao estado aberto e recusa as chamadas sem usar a rede. Ao fim do tempo de abertura o disjuntor passa ao estado semiaberto e libera uma chamada de teste, que o devolve ao estado fechado quando responde e ao estado aberto quando falha.

No material anterior do curso, a configuração do *gateway* Ocelot abria o disjuntor depois de três exceções e o mantinha aberto por 5.000 milissegundos. A documentação do Kong descreve as verificações passivas de saúde dos destinos de uma rota como uma forma de disjuntor, porque o Kong deixa de enviar tráfego ao destino que acumula falhas.

A **resposta alternativa** é chamada em inglês de *fallback* e é a resposta que o consumidor recebe quando o disjuntor está aberto ou a dependência não responde. A resposta alternativa precisa ser válida para o negócio. Na rede hospitalar, registrar o pedido como se o paciente tivesse cobertura permitiria a realização de um exame que o plano depois se recusaria a pagar. Por isso a resposta correta é o `503` com o código `dependencia_indisponivel` descrito no [Módulo 3](../modulo-3-servicos/conceitos.md#chamadas-sincronas-e-falhas-parciais).

### Cache no gateway

Um **cache no *gateway*** é o armazenamento temporário de respostas na borda, que permite responder a chamadas repetidas sem consultar o serviço interno. O **tempo de vida**, chamado em inglês de *time to live* e conhecido pela sigla TTL, é o intervalo durante o qual uma resposta guardada continua sendo entregue aos consumidores. A RFC 9111, que define o cache do HTTP, permite ao serviço declarar esse intervalo pela diretiva `max-age` do cabeçalho `Cache-Control`.

No material anterior do curso, a configuração do Ocelot guardava as respostas de uma rota de produtos por 60 segundos. Na rede hospitalar, guardar a resposta de Elegibilidade por um tempo de vida qualquer significa aceitar que um plano cancelado dentro desse intervalo continue aparecendo como vigente. A escolha desse intervalo é tratada na página [Padrões e decisões](padroes-e-decisoes.md).

### Balanceamento de carga

O **balanceamento de carga** é a distribuição das chamadas entre várias instâncias de um mesmo serviço. O balanceador de camada 4 decide pelo endereço IP e pela porta da conexão TCP ou UDP, sem ler o conteúdo da chamada. O balanceador de camada 7 lê a chamada HTTP e decide pelo caminho, pelos cabeçalhos ou pelo método, o que permite enviar rotas diferentes para grupos diferentes de instâncias. As camadas 4 e 7 são as camadas de transporte e de aplicação do modelo de referência OSI.

| Característica | Camada 4 | Camada 7 |
| --- | --- | --- |
| Informação usada na decisão | Endereço IP e porta | Caminho, cabeçalhos e método HTTP |
| Leitura do conteúdo | Não lê o conteúdo da chamada | Lê a chamada e pode alterá-la |
| Exemplo | Distribuição de conexões TCP entre réplicas de um banco de dados | Envio de `/hospital/elegibilidades` para as réplicas de Elegibilidade |

A **verificação de saúde** é chamada em inglês de *health check* e é o mecanismo pelo qual o balanceador deixa de enviar tráfego a uma instância com problema. Na verificação ativa, o balanceador chama periodicamente um endereço de saúde de cada instância. Na verificação passiva, o balanceador observa as respostas do tráfego real e retira a instância que acumula falhas. O Kong implementa as duas formas de verificação nos destinos de cada rota. O material anterior do curso usava no Ocelot a distribuição em rodízio, chamada em inglês de *round robin*, que envia cada chamada à instância seguinte da lista.

## Locais da política

### Aspecto transversal

Um **aspecto transversal** é chamado em inglês de *cross-cutting concern* e é uma necessidade que aparece em muitos módulos ou serviços sem pertencer à regra de negócio de nenhum deles. O termo vem da programação orientada a aspectos, proposta por Gregor Kiczales e colegas em 1997. Os aspectos transversais de um sistema de microsserviços incluem os logs e as métricas, o rastreamento distribuído e a autenticação, assim como a configuração e a verificação de saúde.

Na rede hospitalar, Exames e Elegibilidade precisam emitir logs estruturados com o *correlation ID* da chamada, embora nenhum dos dois serviços tenha regra de negócio sobre logs. Um aspecto transversal pode ser implementado no *gateway* ou no BFF, assim como no chassi de microsserviços e no *sidecar* descritos nas próximas seções.

### Chassi de microsserviços

Um **chassi de microsserviços** é chamado em inglês de *microservice chassis* e é um *framework* ou conjunto de bibliotecas que implementa os aspectos transversais dentro do processo de cada serviço. Chris Richardson descreve o padrão no microservices.io e cita como exemplos em Java o Spring Boot com o Spring Cloud e o Dropwizard, além do Go kit para a linguagem Go. O chassi fornece a configuração externalizada e os logs, além da verificação de saúde e das métricas com o rastreamento distribuído. Com o chassi, cada equipe escreve só a lógica de negócio do próprio serviço.

Na rede hospitalar, uma biblioteca comum usada por Exames e Elegibilidade poderia padronizar o formato dos logs e a propagação do contexto de *trace*. O chassi é escrito numa linguagem de programação específica, de modo que um serviço escrito em outra linguagem precisa de outro chassi. Cada correção de segurança no chassi exige a recompilação e a nova implantação de todos os serviços que o usam.

### Sidecar

Um ***sidecar*** é um processo ou contêiner auxiliar que roda ao lado de cada instância de serviço e implementa aspectos transversais fora do processo da aplicação. Chris Richardson registra o padrão no microservices.io. Brendan Burns e David Oppenheimer o descreveram em 2016 entre os padrões de projeto para sistemas distribuídos baseados em contêineres. O serviço e o *sidecar* compartilham a mesma máquina ou o mesmo *pod* do Kubernetes e se comunicam pela rede local.

O *sidecar* mais usado em produção é um *proxy* de rede, como o Envoy, que intercepta as conexões de entrada e de saída do serviço. Como o *proxy* roda fora do processo, ele funciona com serviços escritos em qualquer linguagem de programação. A atualização do *proxy* dispensa a recompilação e a nova implantação do serviço que ele acompanha.

### Service mesh

Uma ***service mesh*** é uma camada de infraestrutura que controla a comunicação entre os serviços por meio de *proxies* configurados por um plano de controle central, em geral na forma de *sidecars*. A documentação do Istio divide a malha num plano de dados formado pelos *proxies* Envoy e num plano de controle chamado istiod. O istiod distribui a configuração e os certificados aos *proxies* do plano de dados. O Istio oferece mTLS automático entre os serviços, roteamento de tráfego e coleta de telemetria sem alteração do código das aplicações.

A documentação do Istio descreve também um modo de operação sem *sidecar*, chamado *ambient*, em que um componente por nó assume a criptografia do tráfego. Na rede hospitalar, uma malha de serviços poderia estabelecer o mTLS entre Exames e Elegibilidade sem que nenhuma das duas equipes alterasse o código do seu serviço.

### Configuração externalizada e segredo

A **configuração externalizada** é a prática de fornecer ao serviço no momento da execução os valores que mudam entre ambientes, como os endereços de bancos e de outros serviços. O padrão aparece no microservices.io e corresponde ao terceiro fator da metodologia *The Twelve-Factor App*, que recomenda guardar a configuração em variáveis de ambiente. Com a configuração externalizada, a mesma imagem de contêiner roda em teste e em produção com valores diferentes.

Um **segredo** é um valor de configuração cuja divulgação compromete a segurança do sistema, como uma senha de banco, uma chave privada ou um *token* de acesso. Os segredos ficam num cofre com controle de acesso e registro de uso, como o HashiCorp Vault citado no material anterior do curso. Um segredo não deve aparecer em arquivos públicos nem em logs, porque esses dois locais são lidos por pessoas sem autorização de acesso ao segredo.

No laboratório do módulo, o serviço Elegibilidade recebe a variável de ambiente `DATABASE_URL`, que contém o endereço do banco e uma credencial local didática definida no arquivo do Docker Compose. A credencial do laboratório não é modelo de credencial de produção, porque fica gravada num arquivo versionado e visível para qualquer pessoa com acesso ao repositório.

### Comparação dos locais de aplicação da política

A tabela compara os locais onde um aspecto transversal pode ser implementado, com base em onde o componente roda e em quem o mantém.

| Local | Onde roda | Quem mantém | Exemplo no caso hospitalar |
| --- | --- | --- | --- |
| *API gateway* | Na borda, em processo próprio compartilhado por várias rotas | Equipe de plataforma | O Kong limita as chamadas e atribui o *correlation ID* |
| BFF | Na borda, em processo próprio dedicado a um tipo de cliente | Equipe do cliente atendido | O *backend* hipotético do aplicativo do beneficiário |
| Chassi de microsserviços | Dentro do processo de cada serviço, como biblioteca | Equipe de plataforma, com versão adotada por cada serviço | Uma biblioteca comum de logs usada por Exames e Elegibilidade |
| *Sidecar* | Em processo próprio ao lado de cada instância de serviço | Equipe de plataforma, por meio da *service mesh* | O *proxy* Envoy que estabelece mTLS entre Exames e Elegibilidade |

A Figura 4 mostra os quatro locais no percurso de uma chamada da recepção até Elegibilidade.

```mermaid
flowchart TB
    C["Cliente: sistema da recepção"] --> B["BFF: formato da resposta para um tipo de cliente"]
    B --> G["API gateway: autenticação, limite, correlação"]
    G --> SC["Sidecar: mTLS, telemetria de rede"]
    SC --> SV["Serviço Elegibilidade com chassi: logs, métricas, configuração"]
    SV --> D["Regra de domínio: cobertura do plano"]
```

**Texto alternativo:** fluxo vertical de uma chamada que passa pelo BFF, pelo API gateway e pelo sidecar antes de chegar ao serviço com chassi, onde fica a regra de domínio.

*Figura 4 — Locais de aplicação de aspectos transversais no percurso de uma chamada. Fonte: curso.*

**Leitura textual:** a chamada do sistema da recepção passa primeiro por um BFF, que ajusta o formato da resposta ao tipo de cliente. Depois a chamada passa pelo API gateway, que aplica autenticação, limite e correlação. Em seguida o sidecar ao lado da instância estabelece o mTLS e coleta a telemetria de rede, enquanto o chassi dentro do serviço Elegibilidade cuida de logs, métricas e configuração. A regra de domínio sobre a cobertura do plano fica no serviço, fora de todos os componentes transversais.

## Evidência em execução

![Uma requisição atravessa o gateway com política e recebe um identificador de correlação antes de chegar ao serviço, que produz logs estruturados, traces e uma medida de limite.](../assets/images/m04-governanca-observavel.png)

*Figura 5 — Política aplicada e evidência observável em execução. Fonte: curso.*

**Leitura textual da figura:** a requisição entra pelo gateway, onde uma política de rota ou de limite é aplicada. O gateway acrescenta um identificador de correlação antes de encaminhar a chamada ao serviço. A execução produz logs estruturados e traces relacionados, enquanto a métrica de limite mostra quantas requisições foram recusadas ou aceitas. Nenhum desses sinais deve conter nome de paciente ou outro dado clínico identificável da rede hospitalar.

### Rastreabilidade

**Rastreabilidade** é a capacidade de reconstituir uma operação a partir do contrato e da configuração, assim como do *correlation ID*, dos logs e do *trace* que ela produziu. A rastreabilidade preserva a distinção entre a prova observada e a hipótese de causa formulada pela equipe durante a investigação. Um *span* com duração registrada é uma prova observada, enquanto a suspeita de lentidão no banco é uma hipótese até ser confirmada. Na rede hospitalar, a investigação de uma consulta lenta a Elegibilidade começa pelo *correlation ID* devolvido à recepção e termina no *trace* consultado no Jaeger.

### Logs

Um **log** é o registro de um evento ocorrido num componente, com o instante em que ele aconteceu. Um log estruturado registra cada informação num campo nomeado, como o serviço e a operação, a severidade e o *correlation ID*. Os campos nomeados permitem filtrar as falhas sem depender da frase escrita pelo programador. Assim o log responde à pergunta sobre o que aconteceu num evento específico do serviço Elegibilidade.

Um log não deve registrar credenciais, documentos clínicos ou o corpo integral de uma chamada por conveniência da equipe. Na rede hospitalar, o log de Elegibilidade registra o resultado da consulta e o *correlation ID* sem registrar o nome do beneficiário.

### Métricas

Uma **métrica** é uma medida numérica agregada ao longo do tempo, como a contagem de respostas `429` ou a distribuição da duração das chamadas a uma rota. As métricas respondem a perguntas sobre frequência e distribuição, o que permite ver tendências e calcular os indicadores usados nos SLOs.

Cada métrica pode ter rótulos, que separam as medidas por categoria, como a rota ou o código de resposta. Um rótulo com valores ilimitados, como o identificador do paciente, multiplica o número de séries armazenadas e dificulta a consulta. Por isso os rótulos usam categorias estáveis, como o nome da rota ou o código de resposta HTTP.

### Traces e contexto de rastreamento

Um ***trace*** é o registro do percurso de uma operação pelos componentes de um sistema distribuído, com a duração de cada etapa. Cada etapa é chamada em inglês de *span*. Os *spans* de um mesmo *trace* se relacionam pelo contexto propagado entre os componentes que participam da operação. O *trace* responde à pergunta sobre por onde a operação passou e onde ela esperou.

A recomendação W3C Trace Context define o cabeçalho HTTP `traceparent`, que carrega o contexto de rastreamento de um componente para o seguinte. O valor do cabeçalho tem quatro campos separados por hífen, que são a versão e o identificador do *trace* com 32 dígitos hexadecimais, o identificador do *span* pai com 16 dígitos hexadecimais e os sinalizadores de amostragem. No laboratório, o Kong usa o formato W3C para extrair e injetar esse contexto, conforme o arquivo `kong.yml` da Oficina de ferramentas.

O *correlation ID* é um identificador de busca legível por pessoas, que liga a resposta recebida pelo consumidor aos logs dos componentes. Os dois identificadores são complementares, como mostra a tabela.

| Característica | *Correlation ID* | `traceparent` |
| --- | --- | --- |
| Definição | Convenção de cada organização, sem norma única | Recomendação W3C Trace Context |
| Cabeçalho no laboratório | `X-Correlation-ID`, gerado pelo Kong como UUID quando ausente | `traceparent`, extraído e injetado pelo Kong no formato W3C |
| Uso principal | Buscar nos logs a operação relatada pelo consumidor | Montar a árvore de *spans* no Jaeger |
| Devolvido ao consumidor | Sim, o Kong ecoa o cabeçalho na resposta | Não é devolvido na configuração do laboratório |

O identificador do paciente não deve ser usado como *correlation ID*, porque revela um dado pessoal e cria um valor diferente para cada paciente nas métricas e nos índices de log. Um UUID sem significado de negócio identifica a operação sem expor dado do paciente.

### SLO e orçamento de erro

Um **SLO**, sigla de *Service Level Objective*, é a meta de qualidade de um serviço expressa sobre um indicador medido numa janela de tempo. O livro *Site Reliability Engineering* publicado pelo Google em 2016 chama o indicador de SLI, sigla de *Service Level Indicator*. O mesmo livro distingue o SLO do SLA, que é o acordo contratual com consequências quando a meta não é cumprida. Um exemplo de SLO é a proporção de consultas a Elegibilidade concluídas abaixo de 300 milissegundos numa janela de 30 dias.

| Termo | Definição | Exemplo no caso hospitalar |
| --- | --- | --- |
| SLI | Indicador medido do serviço | Proporção de consultas a Elegibilidade concluídas abaixo de 300 milissegundos |
| SLO | Meta definida sobre o SLI numa janela de tempo | Uma proporção mínima desse indicador ao longo de 30 dias |
| SLA | Acordo com consequência contratual | Um contrato hipotético entre a rede hospitalar e uma operadora de plano de saúde |

O **orçamento de erro**, chamado em inglês de *error budget*, é a quantidade de falhas que o SLO admite na janela de tempo. Um SLO que exige sucesso em 99,9% das chamadas deixa como orçamento de erro 0,1% das chamadas da janela. O livro do Google usa o orçamento de erro para decidir entre publicar mudanças novas e priorizar a confiabilidade, já que a equipe interrompe as publicações arriscadas quando o orçamento da janela se esgota.

Um SLO mede o resultado que o consumidor percebe. Um indicador que mede só a saúde do processo pode continuar em `200` enquanto Exames recebe `503` em todas as consultas a Elegibilidade, como na falha parcial descrita no Módulo 3.
