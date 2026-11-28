# Conceitos

Os exemplos desta página usam a plataforma de uma rede hospitalar fictícia, onde a recepção confirma a cobertura do plano de saúde antes de abrir a ficha do paciente. O médico precisa da mesma confirmação antes de pedir um exame durante a consulta.

O serviço **Elegibilidade** decide se o beneficiário, que é a pessoa coberta pelo plano, pode usá-lo naquele momento com base nos vínculos e na vigência guardados no próprio banco. O portal parceiro de uma empresa conveniada consulta a cobertura dos próprios funcionários, enquanto o atendimento presencial é o sistema que a recepção usa para abrir a ficha. O serviço **Exames** consulta Elegibilidade internamente antes de gravar o pedido de exame feito pelo médico.

Os verbetes definem cada conceito pelo papel do componente, como *gateway* ou coletor de telemetria, sem depender de um produto específico. As ODAs [07](https://aulas-marco.github.io/odas-arquitetura-software/oda-07/) e [08](https://aulas-marco.github.io/odas-arquitetura-software/oda-08/) aplicam os mesmos conceitos com ferramentas concretas.

![Na parte superior, a empresa conveniada usa o portal parceiro, a recepção usa o atendimento presencial e o médico pede exames pelo serviço Exames. O portal parceiro e o atendimento presencial consultam Elegibilidade de fora da plataforma. Exames faz uma consulta interna antes de gravar o pedido. Elegibilidade decide a cobertura com base nos vínculos e na vigência guardados no próprio banco. Na parte inferior, a página Conceitos leva à ODA 07 e à ODA 08.](../assets/images/m04-caso-rede-hospitalar.svg)

*Figura 1 — Caso da rede hospitalar usado nos exemplos da página. Fonte: curso.*

**Leitura textual da figura:** três pessoas precisam confirmar a cobertura do plano antes de agir. A empresa conveniada consulta a cobertura dos próprios funcionários pelo portal parceiro. A recepção usa o atendimento presencial para abrir a ficha do paciente. O médico pede exames durante a consulta pelo serviço Exames, que consulta Elegibilidade internamente antes de gravar o pedido. Elegibilidade decide se o beneficiário pode usar o plano naquele momento com base nos vínculos e na vigência guardados no próprio banco. A faixa inferior mostra que a página Conceitos define cada componente pelo papel, que a ODA 07 aplica esses papéis em programas Python e que a ODA 08 os aplica com ferramentas concretas.

## Governança e política

### Governança

**Governança** é o conjunto de decisões e responsabilidades que torna explícitas e verificáveis as escolhas repetidas a cada serviço novo, como quem publica uma API e qual tráfego ela suporta. Sam Newman trata a governança na segunda edição de *Building Microservices* como responsabilidade do arquiteto exercida em colaboração com as equipes. Na rede hospitalar, a regra de que toda chamada externa a Elegibilidade passa pelo *gateway* com limite de chamadas é uma decisão de governança com responsável declarado.

![Decisão registrada com regra, responsável e condição de revisão. O *gateway* aplica a decisão às chamadas do portal parceiro e do atendimento presencial dentro do limite da rota.](../assets/images/m04-governanca-decisao-gateway.svg)

*Figura 2 — Decisão de governança aplicada no gateway. Fonte: curso.*

**Leitura textual da figura:** a decisão registrada reúne a regra de que toda chamada externa a Elegibilidade passa pelo *gateway* com limite, o responsável declarado e a condição que obriga a revisão. O *gateway* aplica essa decisão às chamadas do portal parceiro e do atendimento presencial e encaminha a Elegibilidade as chamadas que respeitam o limite da rota.

### Governança em tempo de projeto e em tempo de execução

O tempo de projeto é chamado em inglês de *design-time* e reúne as decisões tomadas antes da entrega, como o contrato OpenAPI e o registro de decisão arquitetural conhecido pela sigla ADR. O tempo de execução é chamado em inglês de *runtime* e reúne os controles aplicados enquanto o sistema atende chamadas reais, junto com os sinais que eles emitem. Na rede hospitalar, uma resposta `429` reproduzível e o *trace* da chamada na ferramenta de rastreamento mostram se o *gateway* aplica o limite decidido no projeto.

![As decisões do tempo de projeto seguem como configuração versionada até o gateway no tempo de execução, de onde a evidência volta para revisar a decisão.](../assets/images/m04-governanca-projeto-execucao.svg)

*Figura 3 — Tempo de projeto e tempo de execução. Fonte: curso.*

**Leitura textual da figura:** o contrato OpenAPI, o registro de decisão com o limite de três chamadas por segundo e o catálogo com dono e SLO chegam ao *gateway* como configuração versionada. A resposta `429` repetível e o *trace* da chamada voltam ao tempo de projeto como evidência para revisar a política.

### Política verificável {#politica-como-hipotese-executavel}

Uma **política verificável** é uma regra de governança escrita de modo que o seu cumprimento possa ser conferido por configuração, por teste ou por telemetria. O texto declara a intenção e o responsável, o local de aplicação e a evidência esperada, além da condição que obriga a revisão. Na rede hospitalar, o limite de três chamadas por segundo de cada IP é aplicado pelo *gateway* e conferido por um teste que espera `429` na quarta chamada do mesmo segundo.

![Política de três chamadas por segundo configurada no *gateway*, teste de carga que recebe 429 na quarta chamada e métrica de recusas que orienta a revisão do limite.](../assets/images/m04-politica-verificavel-limite.svg)

*Figura 4 — Política verificável do limite de chamadas. Fonte: curso.*

**Leitura textual da figura:** a política de três chamadas por segundo por IP é configurada no *gateway* e o teste de carga envia quatro chamadas no mesmo segundo. O *gateway* encaminha as três primeiras a Elegibilidade e devolve `429` ao teste na quarta chamada. Em seguida registra a recusa na métrica, que orienta a revisão do limite e devolve a questão à política. O painel superior lista o que o texto de uma política verificável declara. São a intenção com o responsável e o local de aplicação, além da evidência esperada e da condição de revisão.

### Catálogo de serviços

Um **catálogo de serviços** é o registro consultável das capacidades publicadas por uma organização, com a equipe responsável, o contrato em vigor e o SLO de cada capacidade. Martin Fowler chamou de *humane registry* o catálogo escrito para leitura por pessoas. O catálogo é diferente do registro de serviços descrito por Chris Richardson, chamado em inglês de *service registry*, que guarda o endereço de cada instância. Na rede hospitalar, o catálogo informa à equipe do portal parceiro o contrato de Elegibilidade, enquanto o registro informa ao *gateway* os endereços das instâncias a e b.

![Catálogo de serviços consultado pela equipe do portal parceiro e registro de serviços consultado pelo *gateway*, ambos relacionados às instâncias a e b de Elegibilidade.](../assets/images/m04-catalogo-registro-servicos.svg)

*Figura 5 — Catálogo de serviços e registro de serviços. Fonte: curso.*

**Leitura textual da figura:** a equipe do portal parceiro consulta o catálogo escrito para pessoas. Nele encontra o dono, o contrato em vigor e o SLO de Elegibilidade. O *gateway* consulta a cada chamada o registro de serviços, lido por software, que guarda o endereço das instâncias a e b.

### Ownership

**Propriedade**, chamada em inglês de *ownership*, é a atribuição de uma capacidade a uma equipe com autoridade para priorizar a correção e a evolução dessa capacidade até a sua retirada. Sam Newman distingue em *Building Microservices* a propriedade forte, em que só a equipe dona altera o serviço, da propriedade coletiva entre várias equipes. Na rede hospitalar, a equipe de Elegibilidade aprova qualquer mudança que remova um campo lido pelo portal parceiro e responde pela regra de vigência do plano.

![Contrato da rota, Elegibilidade e dados de vínculos e vigência dentro da fronteira da equipe dona, com o pedido de mudança incompatível dependendo da aprovação dela.](../assets/images/m04-ownership-equipe-dona.svg)

*Figura 6 — Propriedade de Elegibilidade pela equipe dona. Fonte: curso.*

**Leitura textual da figura:** a equipe de Elegibilidade é dona do contrato da rota, do serviço e dos dados de vínculos e vigência. O portal parceiro, fora da fronteira, apenas chama o contrato. Um pedido de mudança incompatível, como a remoção de um campo lido pelo portal, só segue com a aprovação da equipe. Essa equipe prioriza a correção e a evolução e responde pela regra de vigência do plano.

### Versionamento

**Versionamento** é a prática de identificar cada versão publicada de um contrato e de controlar a passagem dos consumidores de uma versão para a seguinte. Acrescentar um campo opcional é uma mudança compatível, enquanto remover um campo lido por um consumidor exige versão nova e período de descontinuação com data anunciada. O cabeçalho HTTP `Sunset`, definido na RFC 8594, informa ao consumidor a data provável de retirada do recurso. Num versionamento hipotético de Elegibilidade na rede hospitalar, os logs mostram quais consumidores ainda chamam a versão antiga.

![Portal parceiro chamando a versão 2 de Elegibilidade e atendimento presencial chamando a versão 1, que responde com o cabeçalho Sunset até a data de retirada, com as três fases da migração na parte inferior.](../assets/images/m04-versionamento-v1-v2-sunset.svg)

*Figura 7 — Duas versões do contrato em convivência. Fonte: curso.*

**Leitura textual da figura:** o portal parceiro já migrou e chama pelo *gateway* a rota da versão 2 de Elegibilidade, enquanto o atendimento presencial ainda usa a rota da versão 1. A versão 1 responde com o cabeçalho `Sunset`, que informa a data de retirada. A versão 1 termina na data anunciada. A migração tem três fases, que são publicar a versão 2 com a data anunciada, migrar os consumidores conferindo nos logs quem ainda chama a versão 1 e retirar a versão 1 na data anunciada.

### Mediação

**Mediação** é a aplicação de uma política comum entre o consumidor e a capacidade por um componente intermediário que não toma a decisão de domínio. Na rede hospitalar, o *gateway* aplica a rota e a identificação às chamadas dos dois consumidores externos, enquanto a decisão sobre a vigência do plano pertence a Elegibilidade.

![O gateway aplica rota, identidade, limite e contexto às chamadas dos dois consumidores. Elegibilidade decide a vigência do plano pelos dados de vínculo.](../assets/images/m04-mediacao-gateway-servico.svg)

*Figura 8 — Mediação no gateway e decisão no serviço. Fonte: curso.*

**Leitura textual da figura:** o portal parceiro e o atendimento presencial chamam o *gateway*. Ele aplica a política comum de rota, identidade, limite de três chamadas por segundo e contexto com o *correlation ID*. O *gateway* não toma a decisão de domínio. A chamada mediada segue para Elegibilidade, que decide a vigência do plano consultando os dados de vínculo.

## Segurança na borda

A borda é o limite entre a rede interna da organização e os consumidores externos, onde o *gateway* recebe as chamadas antes de Elegibilidade.

### API gateway e agregação de respostas

Um ***API gateway*** é um serviço que recebe as chamadas dos clientes externos, encaminha cada uma ao serviço interno correspondente e aplica controles comuns a várias rotas. A **agregação de respostas**, que Richardson chama de composição de API, monta uma única resposta a partir de vários serviços internos. Na rede hospitalar, uma tela hipotética do atendimento presencial reuniria a cobertura de Elegibilidade e o horário livre de Agendamento.

![O atendimento presencial envia uma chamada ao API gateway, que consulta Elegibilidade e Agendamento em paralelo, monta uma resposta agregada com a cobertura e o horário livre e a devolve.](../assets/images/m04-agregacao-respostas-gateway.svg)

*Figura 9 — Agregação de respostas no API gateway. Fonte: curso.*

**Leitura textual da figura:** o atendimento presencial envia uma única chamada GET ao *API gateway* (passo 1). O *gateway* consulta ao mesmo tempo Elegibilidade e Agendamento (passo 2). Cada serviço devolve a sua parte, que são a cobertura e o horário livre (passo 3). Depois o *gateway* monta uma resposta única e a devolve ao atendimento presencial (passo 4).

### Backend for frontend

Um ***backend for frontend***, conhecido pela sigla BFF, é um *gateway* dedicado a um único tipo de cliente e mantido pela equipe que desenvolve esse cliente. Sam Newman descreveu o padrão em 2015 com base no uso que observou na REA e na SoundCloud, onde Phil Calçado deu ao padrão o nome *Backend For Frontend*. Na rede hospitalar, o portal parceiro e o atendimento presencial teriam BFFs separados, cada qual com os campos de que o seu cliente precisa.

![Cada BFF, mantido pela equipe do cliente, atende um canal. O portal parceiro e o atendimento presencial chamam o próprio BFF, que consulta Elegibilidade e devolve a resposta no formato do canal.](../assets/images/m04-backend-for-frontend.svg)

*Figura 10 — Um BFF para cada tipo de cliente. Fonte: curso.*

**Leitura textual da figura:** o portal parceiro chama o BFF do portal, mantido pela equipe do portal (passo 1). O atendimento presencial chama o BFF do atendimento, mantido pela equipe do atendimento (passo 1). Cada BFF consulta Elegibilidade, que é mantida pela equipe do domínio (passo 2). Cada BFF escolhe os campos de que o seu canal precisa (passo 2). Em seguida, devolve ao cliente uma resposta no formato do canal (passo 3).

### Autenticação e autorização

**Autenticação** é a verificação da identidade de quem faz uma chamada, que pode ser uma pessoa ou um sistema consumidor. **Autorização** é a decisão sobre o que essa identidade pode fazer com um recurso, conforme as regras e o estado desse recurso. Na rede hospitalar, o *gateway* autentica o portal parceiro pela credencial, enquanto a restrição do portal aos beneficiários da própria carteira fica em Elegibilidade.

| Código | Significado e definição | Exemplo no caso hospitalar |
| --- | --- | --- |
| `401 Unauthorized` | Falta credencial válida, conforme a RFC 9110 | O portal parceiro chama a rota sem credencial |
| `403 Forbidden` | Identidade reconhecida sem permissão, conforme a RFC 9110 | O *token* é válido sem o escopo de consulta de elegibilidade |
| `429 Too Many Requests` | Limite de chamadas excedido, conforme a RFC 6585 | A quarta chamada no mesmo segundo é recusada pelo *gateway* |

![O gateway verifica credencial, escopo e limite antes de Elegibilidade, que recusa com 403 o beneficiário fora da carteira do portal.](../assets/images/m04-cadeia-verificacoes-borda.svg)

*Figura 11 — Cadeia de verificações na borda e no serviço. Fonte: curso.*

**Leitura textual da figura:** o *gateway* recusa com `401` a chamada sem credencial válida, com `403` o *token* sem o escopo da rota e com `429` a chamada acima de três por segundo. A chamada aprovada chega a Elegibilidade, que recusa com `403` o beneficiário fora da carteira ou devolve `200` com a cobertura.

### API key

Uma ***API key*** é um identificador secreto atribuído a um sistema consumidor e enviado em cada chamada, em geral num cabeçalho HTTP. A chave identifica a aplicação e não carrega validade nem permissões, de modo que o servidor consulta um cadastro para saber a quem ela pertence. Na rede hospitalar, o *gateway* identifica o portal parceiro e o atendimento presencial por chaves próprias e recusa com `401` a chamada sem chave.

![O gateway identifica o portal parceiro pela chave enviada na chamada, consultando o cadastro de consumidores. Ele recusa com 401 a chamada sem chave.](../assets/images/m04-api-key.svg)

*Figura 12 — Identificação do consumidor por API key. Fonte: curso.*

**Leitura textual da figura:** na chamada com chave, o portal parceiro envia GET com a chave no cabeçalho (passo 1). O *gateway* pergunta ao cadastro de consumidores a quem a chave pertence (passo 2) e o cadastro responde que é o portal parceiro (passo 3). O *gateway* encaminha a chamada a Elegibilidade (passo 4). Elegibilidade responde 200 e o *gateway* devolve 200 com a cobertura ao portal (passo 5). Na chamada sem chave, o *gateway* recusa com 401 Unauthorized.

### OAuth 2.0 e token de acesso

O **OAuth 2.0** é o *framework* de autorização delegada definido pela RFC 6749, que permite a um cliente obter acesso limitado a um recurso sem receber a senha do proprietário. Um ***token* de acesso** é a credencial com escopo e validade emitida pelo servidor de autorização e enviada no cabeçalho `Authorization: Bearer`, conforme a RFC 6750. Na rede hospitalar, o atendimento presencial é o cliente e o provedor de identidade é o servidor de autorização, enquanto Elegibilidade é o servidor de recursos protegido pelo *gateway*. No fluxo de credenciais do cliente da seção 4.4 da RFC, a rede hospitalar é a proprietária do recurso.

![O atendimento presencial obtém um token de acesso no provedor de identidade e o envia ao gateway que protege Elegibilidade.](../assets/images/m04-oauth-papeis.svg)

*Figura 13 — Papéis do OAuth 2.0 no uso de um token de acesso. Fonte: curso.*

**Leitura textual da figura:** o cliente apresenta `client_id` e segredo ao servidor de autorização e recebe um *token* com escopo e validade. O cliente envia o *token* no cabeçalho `Authorization: Bearer` ao *gateway*, que verifica assinatura, validade e escopo antes de encaminhar a chamada a Elegibilidade.

### JWT e assinatura

Um **JWT** é o *JSON Web Token* definido pela RFC 7519, formato compacto que transporta afirmações sobre um sujeito chamadas em inglês de *claims*, como `iss` para o emissor e `exp` para o fim da validade. A **assinatura** definida pela RFC 7515 permite ao *gateway* conferir com a chave pública do emissor que o conteúdo não foi alterado. Qualquer pessoa com o *token* lê o conteúdo, por isso um *token* da rede hospitalar não carrega dado clínico e tem validade medida em minutos.

![Um JWT aparece dividido em cabeçalho, carga e assinatura, com a verificação da assinatura pelo gateway com a chave pública.](../assets/images/m04-jwt-estrutura.svg)

*Figura 14 — Estrutura de um JWT e verificação da assinatura. Fonte: curso.*

**Leitura textual da figura:** o cabeçalho declara o algoritmo `RS256` e a carga traz o emissor, o sujeito e o escopo com a validade em `exp`. O provedor de identidade assina com a chave privada e publica a chave pública que o *gateway* usa na verificação.

### Escopo

Um **escopo** é o rótulo que delimita o que um *token* de acesso permite ao cliente fazer. A seção 3.3 da RFC 6749 define o escopo como uma lista de cadeias separadas por espaço, com significado definido pelo servidor de autorização. Na rede hospitalar, o *gateway* pode recusar com `403` um *token* sem o escopo hipotético `elegibilidade:consultar`, enquanto as regras sobre cada beneficiário continuam em Elegibilidade.

![O gateway encaminha a chamada do portal parceiro, cujo token traz o escopo elegibilidade:consultar. Ele recusa com 403 o token do atendimento presencial que não traz esse escopo.](../assets/images/m04-escopo-token.svg)

*Figura 15 — Escopo verificado no gateway. Fonte: curso.*

**Leitura textual da figura:** o *gateway* compara o escopo do *token* com o escopo exigido pela rota, que é `elegibilidade:consultar`. O *token* do portal parceiro traz o escopo e a chamada segue a Elegibilidade, que responde 200 com a cobertura. O *token* do atendimento presencial é válido porém não traz o escopo, de modo que o *gateway* devolve 403 Forbidden sem chamar o serviço. As regras sobre cada beneficiário continuam em Elegibilidade.

### mTLS

O **TLS mútuo**, conhecido pela sigla mTLS, é a variante do TLS em que cliente e servidor verificam os certificados um do outro ao abrir a conexão. A RFC 8705 define o uso do mTLS para autenticar clientes no OAuth 2.0 e para vincular o *token* ao certificado do cliente. Na rede hospitalar, o mTLS permitiria a Elegibilidade confirmar pelo certificado que a chamada interna veio do serviço Exames.

![A autoridade certificadora emite um certificado para Exames e outro para Elegibilidade. Cada serviço verifica o certificado do outro ao abrir a conexão.](../assets/images/m04-mtls-certificados.svg)

*Figura 16 — Verificação mútua de certificados. Fonte: curso.*

**Leitura textual da figura:** a autoridade certificadora emite um certificado para cada serviço antes de qualquer chamada (passo 1). Ao abrir a conexão, Exames e Elegibilidade apresentam o seu certificado um ao outro (passo 2) e cada um verifica o certificado do outro (passo 3). A chamada interna de Exames a Elegibilidade só segue depois dessa verificação mútua dos passos 2 e 3.

## Resiliência na borda

A [ODA 08](https://aulas-marco.github.io/odas-arquitetura-software/oda-08/) mostra as políticas de resiliência na borda aplicadas por um *gateway* concreto, o Kong.

### Limitação de taxa

A **limitação de taxa** é chamada em inglês de *rate limiting* e controla o número de chamadas que uma origem pode fazer numa janela de tempo, com recusa pelo código `429 Too Many Requests` da RFC 6585. Na rede hospitalar, o *gateway* aceita três chamadas por segundo de cada IP e guarda a contagem na memória de cada réplica, de modo que duas réplicas aceitam juntas até seis chamadas por segundo do mesmo IP.

![O gateway aceita três chamadas do portal parceiro no mesmo segundo, recusa a quarta com 429 e Retry-After e volta a aceitar chamadas na janela seguinte.](../assets/images/m04-limitacao-taxa.svg)

*Figura 17 — Limite de três chamadas por segundo no gateway. Fonte: curso.*

**Leitura textual da figura:** as três primeiras chamadas do portal parceiro na janela de um segundo chegam a Elegibilidade com resposta 200. A quarta recebe do *gateway* o status 429 com o cabeçalho `Retry-After` e a chamada feita na janela seguinte é aceita, porque o contador volta a zero. Como cada réplica guarda a contagem na própria memória, duas réplicas aceitam juntas até seis chamadas por segundo do mesmo IP.

### Disjuntor na borda

O **disjuntor** é chamado em inglês de *circuit breaker* e interrompe as chamadas a uma dependência quando as falhas recentes atingem um limite. Michael Nygard descreveu o padrão no livro *Release It!* de 2007 e Martin Fowler o detalhou no artigo *CircuitBreaker* de 2014. Na rede hospitalar, a resposta alternativa chamada em inglês de *fallback* é o `503` com o código `dependencia_indisponivel` descrito no [Módulo 3](../modulo-3-servicos/conceitos.md#chamadas-sincronas-e-falhas-parciais).

![O disjuntor passa de fechado a aberto quando as falhas atingem o limite e volta ao fechado pelo semiaberto quando a chamada de teste responde.](../assets/images/m04-estados-disjuntor.svg)

*Figura 18 — Estados do disjuntor aplicado no gateway. Fonte: curso.*

**Leitura textual da figura:** no estado fechado, as chamadas seguem a Elegibilidade e as falhas recentes são contadas. No estado aberto, o *gateway* recusa cada chamada com `503 dependencia_indisponivel` sem usar a rede. No estado semiaberto, uma chamada de teste devolve o disjuntor ao estado fechado quando responde e ao estado aberto quando falha.

### Cache no gateway

Um **cache no *gateway*** guarda respostas na borda para responder a chamadas repetidas sem chamar o serviço interno. O **tempo de vida** é conhecido pela sigla TTL de *time to live* e define por quanto tempo a resposta guardada é entregue, conforme a diretiva `max-age` do cabeçalho `Cache-Control` da RFC 9111. Na rede hospitalar, guardar a resposta de Elegibilidade aceita que um plano cancelado dentro do TTL apareça como vigente, escolha tratada em [Padrões e decisões](padroes-e-decisoes.md).

![Na primeira consulta o cache do gateway está vazio e Elegibilidade é consultada. Na segunda, dentro do TTL, o gateway responde a partir do cache sem chamar o serviço.](../assets/images/m04-cache-gateway.svg)

*Figura 19 — Resposta servida pelo cache do gateway. Fonte: curso.*

**Leitura textual da figura:** na primeira consulta do beneficiário X o cache está vazio. O *gateway* consulta Elegibilidade nos passos 1 a 3, guarda a resposta com o `max-age` recebido e a devolve ao atendimento presencial (passo 4). Na segunda consulta, dentro do tempo de vida, o *gateway* responde 200 a partir do cache e não chama o serviço nos passos 5 e 6. Dentro do tempo de vida, um plano cancelado ainda aparece como vigente. Depois do fim do `max-age` a resposta expira e a consulta seguinte volta a ser uma falta no cache.

### Balanceamento de carga

O **balanceamento de carga** distribui as chamadas entre várias instâncias de um mesmo serviço. O balanceador de camada 4 decide pelo IP e pela porta, enquanto o de camada 7 decide pelo conteúdo da chamada HTTP. A **verificação de saúde**, chamada em inglês de *health check*, retira do balanceamento a instância com problema. Na rede hospitalar, o balanceador do *gateway* distribui a rota de Elegibilidade entre as instâncias a e b e retira b depois de três falhas, como mostra [Padrões e decisões](padroes-e-decisoes.md).

![O balanceador do gateway envia as chamadas à instância a e retirou a instância b depois de três respostas 500.](../assets/images/m04-balanceamento-verificacao-saude.svg)

*Figura 20 — Balanceamento com verificação de saúde ativa e passiva. Fonte: curso.*

**Leitura textual da figura:** a verificação passiva retirou a instância b depois de três respostas `500` a chamadas reais, de modo que só a instância a recebe tráfego. A verificação ativa sonda o endereço de saúde das duas instâncias e detecta a falha mesmo sem tráfego real.

## Locais da política

### Aspecto transversal

Um **aspecto transversal** é chamado em inglês de *cross-cutting concern* e é uma necessidade presente em muitos serviços sem pertencer à regra de negócio de nenhum deles, como logs e rastreamento. O termo vem da programação orientada a aspectos proposta por Gregor Kiczales e colegas em 1997. Na rede hospitalar, Exames e Elegibilidade emitem logs com o *correlation ID* da chamada, embora nenhum dos dois tenha regra de negócio sobre logs.

![Exames consulta Elegibilidade. Duas faixas horizontais, de log com correlation ID e de span de trace, cruzam os dois serviços e levam à saída de logs e ao coletor de telemetria. Há um exemplo de registro de log e de span.](../assets/images/m04-aspecto-transversal.svg)

*Figura 21 — Logs e spans como aspecto transversal. Fonte: curso.*

**Leitura textual da figura:** Exames e Elegibilidade têm regras de negócio próprias, a do pedido e a da cobertura. As duas faixas que cruzam os serviços mostram o que eles têm em comum. O log com *correlation ID* segue para a saída de logs e o *span* de *trace* segue para o coletor de telemetria. Os dois quadros inferiores mostram que os registros têm os mesmos campos nos dois serviços, com variação apenas no valor de `service`, no nome do *span* e na duração.

### Chassi de microsserviços

Um **chassi de microsserviços** é chamado em inglês de *microservice chassis* e é um *framework* ou conjunto de bibliotecas que implementa os aspectos transversais dentro do processo de cada serviço. Chris Richardson descreve o padrão no microservices.io como a base que poupa a equipe de reescrever esses aspectos a cada serviço novo. Na rede hospitalar, uma biblioteca comum a Exames e Elegibilidade poderia padronizar o formato dos logs e a propagação do contexto de *trace*.

![A biblioteca do chassi é incluída no processo de Exames na versão 2.1 e no processo de Elegibilidade na versão 2.0, cada processo com a própria regra de negócio. Os dois processos enviam spans ao coletor de telemetria.](../assets/images/m04-chassi-microsservicos.svg)

*Figura 22 — Chassi dentro do processo de cada serviço, em duas versões. Fonte: curso.*

**Leitura textual da figura:** os processos de Exames e de Elegibilidade contêm a própria regra de negócio e uma cópia do chassi. O chassi traz logs com *correlation ID*, propagação do *trace* e configuração externalizada. A cópia de cada serviço envia os *spans* ao coletor de telemetria. A vantagem é implementar esses aspectos uma só vez e reaproveitá-los em cada serviço novo. O custo é que trocar de versão exige recompilar e reimplantar cada serviço, de modo que as versões 2.1 e 2.0 do exemplo podem coexistir.

### Sidecar

Um ***sidecar*** é um processo ou contêiner auxiliar que roda ao lado de cada instância de serviço e implementa aspectos transversais fora do processo da aplicação. Chris Richardson registra o padrão no microservices.io, que Brendan Burns e David Oppenheimer descreveram em 2016 entre os padrões para sistemas baseados em contêineres. Na rede hospitalar, um *proxy* implantado na mesma unidade de implantação que Elegibilidade receberia as conexões vindas de Exames.

![Exames abre uma conexão de rede com o proxy sidecar, que roda na unidade de implantação de Elegibilidade, entrega a chamada ao serviço pela rede local e envia telemetria ao coletor.](../assets/images/m04-sidecar-unidade.svg)

*Figura 23 — Sidecar na mesma unidade de implantação da instância. Fonte: curso.*

**Leitura textual da figura:** a conexão de Exames chega ao *proxy sidecar* na unidade de implantação de Elegibilidade. Esse *proxy* entrega a chamada ao serviço pela rede local e envia telemetria ao coletor de telemetria. O *proxy* assume o mTLS, o limite de chamadas, o log de acesso e o *trace*. Não compartilha o processo, o código nem a linguagem de programação. Ele compartilha com a instância a rede local, o ciclo de vida e os recursos da unidade.

### Service mesh

Uma ***service mesh*** é uma camada de infraestrutura que controla a comunicação entre serviços por *proxies* configurados por um plano de controle central, em geral na forma de *sidecars*. A documentação do Istio, implementação de *service mesh* que usa o Envoy como *proxy*, divide a malha num plano de dados formado pelos *proxies* e num plano de controle que distribui configuração e certificados. Na rede hospitalar, a malha estabeleceria o mTLS entre Exames e Elegibilidade sem alteração no código dos dois serviços.

![O plano de controle envia configuração, certificados e regras de tráfego aos proxies das unidades de Exames e de Elegibilidade, que formam o plano de dados e conversam por mTLS.](../assets/images/m04-service-mesh-planos.svg)

*Figura 24 — Plano de controle e plano de dados da malha. Fonte: curso.*

**Leitura textual da figura:** o plano de controle distribui configuração, certificados e regras de tráfego aos *proxies* das duas unidades e não recebe as chamadas. No plano de dados, a chamada de Exames passa pelo *proxy* da própria unidade, chega por mTLS ao *proxy* da unidade de Elegibilidade e segue ao serviço. O código dos dois serviços permanece o mesmo, porque o mTLS passa a ser responsabilidade dos *proxies*.

### Configuração externalizada e segredo

A **configuração externalizada** fornece ao serviço na execução os valores que mudam entre ambientes, de modo que a mesma imagem de contêiner roda em teste e em produção. Um **segredo** é um valor de configuração cuja divulgação compromete a segurança, como uma senha de banco guardada num cofre de segredos com controle de acesso. No laboratório do módulo, Elegibilidade recebe a variável `DATABASE_URL` com uma credencial didática gravada no arquivo de composição dos contêineres, que não serve de modelo para produção.

![Uma única imagem de Elegibilidade alimenta dois ambientes. O ambiente de teste recebe DATABASE_URL de um arquivo do ambiente. O ambiente de produção recebe a credencial do banco do cofre de segredos.](../assets/images/m04-configuracao-externalizada.svg)

*Figura 25 — Mesma imagem com a configuração de cada ambiente. Fonte: curso.*

**Leitura textual da figura:** a mesma imagem de Elegibilidade, sem valores de ambiente gravados, recebe `DATABASE_URL` do arquivo do ambiente em teste e a credencial do banco do cofre de segredos em produção. Cada instância acessa o banco do próprio ambiente. No laboratório do módulo, a credencial didática fica gravada no arquivo de composição dos contêineres, prática restrita ao ensino que não deve ser copiada para produção.

### Comparação dos locais de aplicação da política

A Figura 26 compara os locais de um aspecto transversal pelo lugar onde o componente roda e pela equipe que o mantém.

![Colunas lado a lado mostram onde a política é aplicada no gateway, no BFF, no chassi e no sidecar com malha de serviços.](../assets/images/m04-locais-politica.svg)

*Figura 26 — Locais de aplicação da política lado a lado. Fonte: curso.*

**Leitura textual da figura:** o *gateway* roda na borda em processo compartilhado pelas rotas, enquanto o BFF roda na borda em processo dedicado ao portal parceiro e é mantido pela equipe desse cliente. O chassi roda dentro do processo de cada serviço e o *sidecar* roda em processo próprio ao lado de cada instância, ambos mantidos pela equipe de plataforma como o *gateway*.

## Evidência em execução

A ODA 08 coleta os sinais de execução com o OpenTelemetry Collector e os consulta no Jaeger.

![Uma requisição atravessa o gateway com política e recebe um identificador de correlação antes de chegar ao serviço, que produz logs estruturados, traces e uma medida de limite.](../assets/images/m04-governanca-observavel.png)

*Figura 27 — Política aplicada e evidência observável em execução. Fonte: curso.*

**Leitura textual da figura:** a requisição entra pelo gateway, onde uma política de rota ou de limite é aplicada. O gateway acrescenta um identificador de correlação antes de encaminhar a chamada ao serviço. A execução produz logs estruturados e traces relacionados, enquanto a métrica de limite mostra quantas requisições foram recusadas ou aceitas. Nenhum desses sinais deve conter nome de paciente ou outro dado clínico identificável da rede hospitalar.

### Rastreabilidade

**Rastreabilidade** é a capacidade de reconstituir uma operação a partir do contrato e da configuração em vigor, junto com o *correlation ID* e os logs e *traces* que ela produziu. Na rede hospitalar, a investigação de uma consulta lenta começa pelo `X-Correlation-ID` devolvido ao atendimento presencial e termina no *trace* consultado na ferramenta de rastreamento.

![Os cabeçalhos X-Correlation-ID e traceparent ligam o log de Elegibilidade ao trace da chamada, enquanto a métrica conta respostas por rota e status.](../assets/images/m04-evidencia-correlacao-trace.svg)

*Figura 28 — Logs, trace e métrica ligados pelo correlation ID e pelo traceparent. Fonte: curso.*

**Leitura textual da figura:** o log de Elegibilidade grava o `X-Correlation-ID` no campo `correlation_id` e o *trace* identificado pelo `traceparent` carrega o mesmo valor como atributo. A métrica não tem identificador de operação e mostra se a lentidão é geral na rota.

### Logs

Um **log** estruturado é o registro de um evento com o instante e cada informação num campo nomeado, o que permite filtrar falhas sem depender da frase escrita pelo programador. Na rede hospitalar, Elegibilidade grava ao fim de cada chamada um registro JSON com o serviço e o modelo da rota, além do código de resposta e do `correlation_id`.

![Elegibilidade recebe o cabeçalho X-Correlation-ID do gateway e grava na saída do contêiner um registro JSON com seis campos, cada um anotado com seu papel.](../assets/images/m04-log-estruturado-anatomia.svg)

*Figura 29 — Anatomia de um log estruturado de Elegibilidade. Fonte: curso.*

**Leitura textual da figura:** Nos valores ilustrativos do exemplo, Elegibilidade recebe do *gateway* o cabeçalho `X-Correlation-ID` e grava na saída do contêiner um registro JSON ao fim de cada chamada. O registro traz o instante e o serviço, o modelo da rota e o código de resposta, a duração e o `correlation_id`. Como cada informação ocupa um campo nomeado, é possível filtrar por `status_code`, agregar por rota e seguir uma chamada pelo `correlation_id` sem depender da frase escrita pelo programador.

### Métricas

Uma **métrica** é uma medida numérica agregada ao longo do tempo, como a contagem de respostas `429` ou a distribuição da duração das chamadas. Um rótulo de métrica com valores ilimitados, como o identificador do paciente, multiplica as séries armazenadas e expõe dado pessoal. Na rede hospitalar, a contagem de recusas `429` mostra se o limite do *gateway* recusa tráfego legítimo do atendimento presencial.

![Cada resposta do gateway incrementa um contador separado por rota e status, com 1.248 respostas 200 e 37 respostas 429. O identificador do paciente aparece como rótulo evitado.](../assets/images/m04-metrica-rotulos-estaveis.svg)

*Figura 30 — Métrica com rótulos estáveis. Fonte: curso.*

**Leitura textual da figura:** cada resposta do *gateway* incrementa um contador separado pelos rótulos de rota e de status. As séries ilustrativas do exemplo somam 1.248 respostas `200` e 37 respostas `429` em 5 minutos, o que dá cerca de 2,9% de recusas. A métrica indica se o limite recusa tráfego legítimo. A identificação da chamada recusada cabe aos logs e aos *traces*. O identificador do paciente é o rótulo evitado porque teria valores ilimitados, criaria uma série por paciente e exporia dado pessoal.

### Traces e contexto de rastreamento

Um ***trace*** é o registro do percurso de uma operação pelos componentes de um sistema distribuído, com a duração de cada etapa, chamada em inglês de *span*. A recomendação W3C Trace Context define o cabeçalho `traceparent`, que leva os identificadores do *trace* e do *span* pai de um componente para o seguinte. Na rede hospitalar, o *gateway* extrai e injeta esse contexto no formato W3C, enquanto o *correlation ID* serve de identificador de busca legível por pessoas.

| Característica | *Correlation ID* | `traceparent` |
| --- | --- | --- |
| Definição | Convenção de cada organização, sem norma única | Recomendação W3C Trace Context |
| Cabeçalho no exemplo | `X-Correlation-ID`, gerado pelo *gateway* como UUID quando ausente | `traceparent`, extraído e injetado pelo *gateway* no formato W3C |
| Uso principal | Buscar nos logs a operação relatada pelo consumidor | Montar a árvore de *spans* na ferramenta de rastreamento |
| Devolvido ao consumidor | Sim, o *gateway* ecoa o cabeçalho na resposta | Não é devolvido na configuração do exemplo |

![O cabeçalho traceparent é dividido em versão, trace ID, ID do span pai e flags. Uma linha do tempo mostra o span pai do gateway contendo o span filho de Elegibilidade até a ferramenta de rastreamento.](../assets/images/m04-traceparent-spans.svg)

*Figura 31 — Campos do traceparent e spans pai e filho no trace. Fonte: curso.*

**Leitura textual da figura:** o `traceparent` reúne a versão, o *trace ID* e o ID do *span* pai, além das *flags*. O *gateway* o propaga a Elegibilidade. Na linha do tempo do exemplo ilustrativo, o *span* pai do *gateway* dura cerca de 195 ms. Ele contém o *span* filho de Elegibilidade, de 182 ms, que guarda o ID do *span* pai. Os dois *spans* chegam à ferramenta de rastreamento pelo coletor de telemetria. A ferramenta os monta num único *trace* pelo *trace ID* e pelo *span* pai.

### SLO e orçamento de erro

Um **SLO** é o *Service Level Objective* que define a meta de qualidade sobre um indicador medido numa janela de tempo. O livro *Site Reliability Engineering* publicado pelo Google em 2016 chama esse indicador de SLI e distingue o SLO do SLA, que é o acordo contratual com consequência quando a meta não é cumprida. O **orçamento de erro** é chamado em inglês de *error budget* e corresponde às falhas que o SLO admite, de modo que a meta de 999 sucessos em cada mil chamadas deixa uma falha por mil como orçamento. Na rede hospitalar, um SLI possível é a proporção de consultas a Elegibilidade concluídas abaixo de 300 milissegundos em 30 dias.

![O SLI de consultas abaixo de 300 ms alimenta o SLO de 99,9% em 30 dias e o orçamento de erro, mostrado numa barra de consumo.](../assets/images/m04-slo-orcamento-erro.svg)

*Figura 32 — Do SLI ao orçamento de erro de Elegibilidade. Fonte: curso.*

**Leitura textual da figura:** no exemplo ilustrativo, 1.200.000 consultas em 30 dias com SLO de 99,9% deixam um orçamento de 1.200 consultas lentas ou com falha. Até o dia 18 foram consumidas 780 dessas consultas e restam 420. Com o orçamento esgotado, a equipe prioriza correções de confiabilidade até a janela voltar a ter margem.
