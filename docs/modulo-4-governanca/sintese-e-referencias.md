# Síntese e referências

A síntese usa o caso do módulo, a plataforma de uma rede hospitalar fictícia que atende pacientes de planos de saúde. Quando um médico pede um exame, a recepção consulta o serviço Elegibilidade, que decide se o beneficiário pode usar o plano naquele momento. O beneficiário é o paciente coberto por um plano de saúde. Os consumidores externos de Elegibilidade são o portal parceiro de uma empresa com contrato com o hospital e o sistema de atendimento presencial usado pela recepção nas unidades.

A governança de serviços torna as decisões arquiteturais explícitas e verificáveis, de modo que possam ser repetidas em vários serviços e revistas quando o contexto muda. Em tempo de projeto, a governança registra no catálogo o responsável, o contrato e a versão de cada serviço. Em tempo de execução, ela aplica políticas de borda e produz logs, métricas e *traces* que medem o serviço em relação ao seu objetivo de nível de serviço (SLO). O ciclo se completa quando a evidência leva à revisão da política, porque uma configuração sem teste pode divergir do que foi declarado e um painel sem responsável deixa de ser consultado.

Na [segurança na borda](conceitos.md#seguranca-na-borda), o *gateway* autentica o consumidor por chave de API ou por *token* JWT e confere o escopo exigido pela rota, enquanto a autorização da ação concreta permanece no serviço. Na [resiliência na borda](conceitos.md#resiliencia-na-borda), o *gateway* limita a taxa de chamadas e retira de circulação a instância que acumula falhas, como faz a verificação de saúde passiva da ODA 08 depois de três respostas `500`. O [local da política](padroes-e-decisoes.md#local-da-politica) pode ser o *gateway* ou o BFF na borda, o chassi dentro do processo do serviço ou o *sidecar* ao lado de cada instância. A regra de domínio permanece no serviço em todos esses arranjos, porque nenhum componente transversal conhece as regras do plano de saúde.

## Heurísticas para decisão

A análise começa pelo recurso e pelo consumidor e identifica quem responde pelo contrato, pelo dado, pelo risco e pelo SLO de cada capacidade.

- O roteamento, a correlação, a proteção de volume e a telemetria pertencem em geral ao *gateway*.
- A validação semântica, a autorização contextual e as transições de estado pertencem ao serviço.
- O limite por endereço IP atende à entrada anônima, enquanto o limite por consumidor exige que a autenticação aconteça antes da contagem.
- Um limite com `policy: local` vale para uma instância do Kong e diverge quando o *gateway* executa em várias réplicas sem balanceador com *hash* consistente.
- Uma regra que precisa valer em serviços escritos em linguagens diferentes exige o *sidecar* ou o *gateway*, porque o chassi de microsserviços depende da linguagem de programação de cada serviço.

Uma política verificável declara a chave, a janela e a consequência, como o limite de três chamadas por segundo por origem com resposta `429` e revisão quando consumidores legítimos forem afetados.

Os logs registram eventos com campos seguros e sem dados do prontuário, enquanto os *traces* mostram o caminho causal de uma chamada entre os componentes. O *correlation ID* apoia a busca humana entre logs e respostas, enquanto o cabeçalho `traceparent` do W3C Trace Context preserva a árvore técnica de *spans* usada pelo Jaeger.

## Lista de verificação da revisão {#checklist-de-revisao}

- O catálogo registra o responsável, os consumidores e o contrato do serviço, com o dado tratado e as dependências?
- A estratégia de versão prevê a retirada compatível da versão anterior?
- A política de borda está declarada em arquivo revisado e tem condição de mudança?
- A autenticação, o escopo exigido pela rota e o código de recusa estão definidos para cada consumidor?
- O limite declara a chave de contagem, a janela e o comportamento com várias réplicas do *gateway*?
- A verificação de saúde e o comportamento diante de uma instância em falha estão declarados?
- O local de cada aspecto transversal foi escolhido entre *gateway*, BFF, chassi e *sidecar*?
- A regra de domínio está testada no serviço e ausente do *gateway*?
- A correlação, os logs seguros, as métricas e os *traces* têm propósito definido?
- O SLO tem indicador, janela, responsável e condição de revisão?
- Um teste automatizado confere o comportamento prometido pela política?
- O ambiente local é removido ao final sem estado criado manualmente?

O laboratório usa o Kong em modo DB-less com arquivos montados somente para leitura e mantém o banco fora da rede do Kong. Um ambiente de produção exige ainda gestão de identidades e de segredos, retenção de dados, tolerância a falhas e auditoria proporcionais ao risco.

## Referências fundamentais e oficiais {#referencias-publicas}

- Chris Richardson (2018), [*Microservices Patterns*](https://www.manning.com/books/microservices-patterns). O capítulo 8 trata dos padrões de API externa e sustenta a separação entre *gateway* e serviço.
- Chris Richardson, [Pattern: API Gateway / Backends for Frontends](https://microservices.io/patterns/apigateway.html) no microservices.io. Define o *gateway* e o BFF usados em [Segurança na borda](conceitos.md#seguranca-na-borda).
- Chris Richardson, [Microservice chassis](https://microservices.io/patterns/microservice-chassis.html) e [Sidecar](https://microservices.io/patterns/deployment/sidecar.html) no microservices.io. Descrevem dois dos locais da política comparados no módulo.
- Chris Richardson, [Service mesh](https://microservices.io/patterns/deployment/service-mesh.html) e [Externalized configuration](https://microservices.io/patterns/externalized-configuration.html) no microservices.io. Tratam da malha de serviços e da configuração fornecida no momento da execução.
- Chris Richardson, [Service registry](https://microservices.io/patterns/service-registry.html) no microservices.io. Descreve o registro de instâncias consultado pelos clientes. O módulo distingue esse registro do catálogo de serviços.
- Sam Newman (2021), [*Building Microservices*](https://samnewman.io/books/building_microservices_2nd_edition/) na 2ª edição da O'Reilly. Apoia a governança como atribuição do arquiteto e a distinção entre propriedade forte e propriedade coletiva de serviços.
- Sam Newman (2015), [Pattern: Backends For Frontends](https://samnewman.io/patterns/architectural/bff/). Registra a origem do BFF no uso observado na SoundCloud.
- Michael T. Nygard (2018), [*Release It!*](https://pragprog.com/titles/mnee2/release-it-second-edition/) na 2ª edição da Pragmatic Bookshelf. Descreve o disjuntor e os padrões de estabilidade aplicados na resiliência na borda.
- Martin Fowler (2014), [CircuitBreaker](https://martinfowler.com/bliki/CircuitBreaker.html). Detalha os estados fechado, aberto e meio-aberto do disjuntor.
- Martin Fowler (2008), [HumaneRegistry](https://martinfowler.com/bliki/HumaneRegistry.html). Fundamenta o catálogo de serviços escrito para leitores humanos.
- IETF (2012), [RFC 6749](https://www.rfc-editor.org/rfc/rfc6749) e [RFC 6750](https://www.rfc-editor.org/rfc/rfc6750). Definem os papéis do OAuth 2.0 e o uso do *token* do tipo portador.
- IETF (2015), [RFC 7515](https://www.rfc-editor.org/rfc/rfc7515) e [RFC 7518](https://www.rfc-editor.org/rfc/rfc7518) com a [RFC 7519](https://www.rfc-editor.org/rfc/rfc7519). Definem a assinatura e os algoritmos do JWT e o próprio formato do JWT.
- IETF (2021), [RFC 9068](https://www.rfc-editor.org/rfc/rfc9068). Define o perfil JWT para *tokens* de acesso do OAuth 2.0 usado na verificação de escopo.
- IETF (2020), [RFC 8705](https://www.rfc-editor.org/rfc/rfc8705). Define a autenticação de clientes por mTLS e a vinculação do *token* ao certificado.
- IETF (2012), [RFC 6585](https://www.rfc-editor.org/rfc/rfc6585). Define o código `429` e o uso do cabeçalho `Retry-After` na limitação de taxa.
- IETF (2022), [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110) e [RFC 9111](https://www.rfc-editor.org/rfc/rfc9111). Definem a semântica dos códigos `401` e `403` e o *cache* do HTTP.
- IETF (2019), [RFC 8594](https://www.rfc-editor.org/rfc/rfc8594). Define o cabeçalho `Sunset` usado para anunciar a retirada de uma versão.
- OpenID Foundation (2014), [OpenID Connect Core 1.0](https://openid.net/specs/openid-connect-core-1_0.html). Acrescenta ao OAuth o *token* de identidade com os dados de quem se autenticou.
- W3C (2021), [Trace Context](https://www.w3.org/TR/trace-context/). Padroniza o cabeçalho `traceparent` que propaga o contexto entre o *gateway* e o serviço.
- Betsy Beyer e coautores (2016), *Site Reliability Engineering*, capítulos [Embracing Risk](https://sre.google/sre-book/embracing-risk/) e [Service Level Objectives](https://sre.google/sre-book/service-level-objectives/). Fundamentam o SLO e o orçamento de erro.
- Betsy Beyer e coautores (2016), capítulo [Handling Overload](https://sre.google/sre-book/handling-overload/) do mesmo livro. Descreve as cotas por cliente que sustentam o limite por consumidor.
- Istio, [Architecture](https://istio.io/latest/docs/ops/deployment/architecture/) e [Ambient mode overview](https://istio.io/latest/docs/ambient/overview/). Descrevem os planos de dados e de controle e o modo sem *sidecar*.
- Kong, [Key Auth](https://developer.konghq.com/plugins/key-auth/) e [Rate Limiting](https://developer.konghq.com/plugins/rate-limiting/). Documentam a identificação do consumidor e a contagem com `limit_by` e `policy`.
- Kong, [Correlation ID](https://developer.konghq.com/plugins/correlation-id/) e [Health Checks and Circuit Breakers](https://developer.konghq.com/gateway/traffic-control/health-checks-circuit-breakers/). Documentam o cabeçalho de correlação e a verificação de saúde passiva.
- Kong, [DB-less mode](https://developer.konghq.com/gateway/db-less-mode/) e [OpenTelemetry](https://developer.konghq.com/plugins/opentelemetry/). Documentam a configuração declarativa e a exportação de *traces* usadas na oficina.
- Gregor Kiczales e coautores (1997), [Aspect-Oriented Programming](https://doi.org/10.1007/BFb0053381) no ECOOP 1997. Origem do termo aspecto transversal.
- Brendan Burns e David Oppenheimer (2016), [Design Patterns for Container-based Distributed Systems](https://www.usenix.org/conference/hotcloud16/workshop-program/presentation/burns) no HotCloud 2016. Descrevem o *sidecar* entre os padrões de contêineres.
- Adam Wiggins (2017), fator III de [*The Twelve-Factor App*](https://12factor.net/config) na versão atualizada em 2017. Recomenda guardar a configuração em variáveis de ambiente.
- OpenTelemetry, [documentação](https://opentelemetry.io/docs/) e [configuração do Collector](https://opentelemetry.io/docs/collector/configuration/). Descrevem a instrumentação e a esteira de telemetria do laboratório.
- Jaeger, [documentação](https://www.jaegertracing.io/docs/). Descreve a consulta de *traces* usada como evidência na oficina.
- OWASP, [Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html). Orienta a exclusão de dados sensíveis dos logs.

## Continuidade {#proximo-passo}

O Módulo 5 trata de eventos, que trazem decisões de governança sobre o *schema* de cada evento, a idempotência do consumo e o responsável por cada tópico. Cada uma dessas políticas também precisa de responsável declarado e de evidência que demonstre o seu efeito depois de cada mudança no sistema.
