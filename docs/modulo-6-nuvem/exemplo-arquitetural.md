# Exemplo arquitetural: a plataforma hospitalar implantada na nuvem

Os módulos anteriores construíram em partes a plataforma da rede hospitalar fictícia do curso. O Módulo 2 expôs a [API de elegibilidade](../modulo-2-apis/exemplo-arquitetural.md), o Módulo 3 separou [Elegibilidade e Exames](../modulo-3-servicos/exemplo-arquitetural.md) com um banco por serviço, o Módulo 4 colocou um [gateway](../modulo-4-governanca/exemplo-arquitetural.md) com autenticação e limite na borda, e o Módulo 5 fez Faturamento e Notificação [reagirem ao resultado disponível](../modulo-5-eventos/exemplo-arquitetural.md). Este exemplo junta as partes numa implantação em nuvem. No caso, a recepção e os parceiros consultam a elegibilidade antes do atendimento, a operadora responde com demora e o laboratório entrega resultados que geram cobrança e aviso.

## Uma arquitetura de referência em nuvem

A figura abaixo é o modelo de referência usado na disciplina. Ele reúne as peças que uma plataforma em nuvem costuma ter, e a tabela seguinte mostra a peça correspondente na plataforma hospitalar.

![Plataforma de computação em nuvem com camada de acessibilidade, microgateways mobile e web, API do plano de controle, microsserviços de integração, banco de dados em nuvem, LMS virtualizado e serviços SaaS externos.](https://github.com/user-attachments/assets/00237923-6329-4b53-bdc2-03a135c8a47c)

*Figura 15 — Modelo de referência de uma plataforma em nuvem orientada a microsserviços. Fonte: curso.*

**Leitura textual da figura:** um cliente móvel e um cliente web entram na plataforma pela camada de acessibilidade, rotulada como Ingress Controller, firewall ou proxy. Dela saem dois microgateways, um por canal, cada um num conjunto de escala próprio, e a API do plano de controle fica à parte. Abaixo, microsserviços de integração e especializados usam um banco de dados em nuvem, e um LMS roda em máquina virtual. Fora da borda, videoconferência, cobrança e CRM aparecem como serviços de terceiros.

| Peça do modelo | O que faz | Peça na plataforma hospitalar | Onde foi estudada |
| --- | --- | --- | --- |
| Camada de acessibilidade | recebe o tráfego externo como Ingress Controller, firewall ou proxy | entrada do cluster e regras de rede da região | Módulo 4, segurança na borda |
| Microgateways por canal | autenticam, limitam e registram perto dos serviços, um por canal | gateway de API da recepção, do portal do paciente e do portal parceiro | Módulo 4 e ODAs 07 e 08 |
| API do plano de controle | carrega políticas, limites e regras de escala sem atender usuário | configuração versionada do gateway e manifestos do cluster | Módulo 4 e ODA 13 |
| Microsserviços de integração | ligam APIs internas a serviços externos | Elegibilidade diante da operadora e Resultados diante do laboratório | Módulo 3 e ODA 05 |
| Microsserviços especializados | atendem uma capacidade de negócio | Exames, Faturamento e Notificação | Módulos 3 e 5 |
| Banco de dados em nuvem | guarda dados num banco gerenciado e replicado | um PostgreSQL gerenciado por serviço e as tabelas das funções | Módulo 3 e ODA 11 |
| Carga legada em máquina virtual | convive com os microsserviços sem reescrita | sistema administrativo legado mantido em IaaS | [Os seis Rs](padroes-e-decisoes.md#os-seis-rs-da-modernizacao) |
| Serviços de terceiros | entregam capacidades compradas | sistemas da operadora e do laboratório | [Caso hospitalar](../referencia/caso-hospitalar.md) |

## A plataforma hospitalar na AWS {#a-plataforma-hospitalar-na-aws}

A figura traduz o modelo para serviços da AWS na ordem recomendada no [estudo de caso](estudo-de-caso.md#representar-a-arquitetura-de-referencia-na-aws): primeiro o atributo, depois o princípio e só então o serviço. A residência dos dados e a latência até as unidades do hospital pesam na escolha da região.

![Topologia da plataforma hospitalar na AWS com gateway, cluster Kubernetes em duas zonas, bancos PostgreSQL, S3, SNS, filas SQS, funções, DynamoDB e os sistemas externos da operadora e do laboratório.](../assets/images/m06-plataforma-hospitalar-aws.svg)

*Figura 28 — A plataforma hospitalar implantada na AWS. Fonte: curso.*

**Leitura textual da figura:** Três consumidores, o portal do paciente, o sistema da recepção e o portal parceiro, chegam ao gateway de API, que aplica autenticação, limite e correlação como no Módulo 4. Numa região da AWS escolhida pela residência dos dados, um cluster Kubernetes gerenciado em duas zonas executa Elegibilidade, Exames e Resultados como contêineres. Elegibilidade consulta a operadora do plano com prazo e disjuntor, como no Módulo 3, e cada serviço tem o próprio banco PostgreSQL gerenciado, com réplica em outra zona. O laboratório entrega o resultado a Resultados, que guarda o laudo no S3 e publica o fato num tópico do SNS. O tópico copia o fato para as filas de Faturamento e de Notificação, cada uma ligada à própria função, que grava numa tabela do DynamoDB, como nos Módulos 5 e na ODA 12. Parâmetros e segredos ficam no Parameter Store e no Secrets Manager, como na ODA 11. Cada cartão indica o módulo ou a ODA em que a peça foi estudada.

| Capacidade | Carga | [Modelo de execução](padroes-e-decisoes.md#modelo-de-execucao) | Serviços da AWS | Prática |
| --- | --- | --- | --- | --- |
| Elegibilidade | consultas síncronas contínuas, com pico na janela de segunda-feira | contêiner orquestrado, de 2 a 5 réplicas | EKS e RDS for PostgreSQL | ODA 13 |
| Exames | chamadas síncronas a Elegibilidade com prazo e disjuntor | contêiner orquestrado | EKS e RDS for PostgreSQL | ODA 05 |
| Resultados | recebe do laboratório e publica o fato | contêiner orquestrado | EKS, S3 e SNS | ODAs 11 e 12 |
| Faturamento e Notificação | trabalho curto disparado por evento, com ociosidade entre picos | função com fila própria e DLQ | Lambda, SQS e DynamoDB | ODA 12 |
| Configuração e segredos | lidos na partida de cada serviço | serviço gerenciado | Parameter Store e Secrets Manager | ODA 11 |

Duas escolhas da tabela merecem justificativa. Elegibilidade fica em contêineres porque recebe consultas o dia inteiro e precisa responder à recepção em tempo de atendimento, enquanto Faturamento e Notificação viram funções porque trabalham só quando um resultado chega. O tópico do SNS com filas do SQS substitui o broker do Módulo 5 porque o hospital precisa de uma cópia por consumidor e de DLQ, sem releitura do histórico. Se a releitura virar requisito, o Amazon MSK oferece o Kafka gerenciado do mesmo módulo.

## Decisão e fronteira

A fatia que as ODAs executam localmente é Elegibilidade no cluster. A capacidade HTTP é empacotada na imagem `hospital-api:1.0.0` e declarada em Kubernetes como `Deployment` no namespace `hospital`, uma fronteira organizacional que, sozinha, não constitui um mecanismo de segurança. O Deployment pede duas réplicas e seleciona `app: hospital-api`, e o mesmo rótulo aparece no template do Pod e no Service. Se seletor e rótulos divergirem, o Service existe sem endpoints. O Service do tipo NodePort expõe a porta `30080` no nó do kind, que a liga a `127.0.0.1:18080` sem expor as outras interfaces da máquina.

![O cliente local chega ao Service pela porta 30080 do nó do kind, e o Service seleciona dois Pods com verificações de prontidão e vitalidade, mantidos pelo Deployment.](../assets/images/m06-elegibilidade-no-cluster.svg)

*Figura 9 — Encaminhamento local até as réplicas da API de elegibilidade. Fonte: curso.*

**Leitura textual da figura:** O cliente usa apenas o endereço 127.0.0.1:18080 do computador. O kind liga essa porta à porta 30080 do nó, onde o Service hospital-api escuta e seleciona os Pods pelo rótulo app igual a hospital-api. Dois Pods atendem na porta 8000 e respondem às verificações /health/ready e /health/live. O Deployment mantém as duas réplicas, e o namespace hospital delimita os recursos da oficina.

## O que os manifests dizem

`configmap.yaml` declara `APP_ENV=local-kind`, configuração não secreta que na AWS viria do Parameter Store. `deployment.yaml` fixa a imagem local com `imagePullPolicy: IfNotPresent`, porque a oficina carrega a imagem no kind. Num registro de imagens, o equivalente seria a imagem publicada pela esteira e identificada por digest, como descreve a [entrega contínua de contêineres](conceitos.md#entrega-continua-de-conteineres). Cada Pod pede `100m` e `128Mi` e pode usar até `250m` e `256Mi`. O `hpa.yaml` declara de duas a cinco réplicas, e sem Metrics Server a métrica aparece como `<unknown>`. Readiness consulta `/health/ready` e liveness consulta `/health/live`, separação explicada em [Prontidão e vitalidade](conceitos.md#prontidao-e-vitalidade).

## Atualização controlada

![Resiliência na nuvem: um cluster local executa duas réplicas da API hospitalar, aplica readiness e liveness, atualiza gradualmente e pode fazer rollback.](../assets/images/m06-resiliencia-nuvem.png)

*Figura 7 — Estado desejado e recuperação da API de elegibilidade em cluster. Fonte: curso.*

**Leitura textual da figura:** à esquerda, os sistemas do hospital consomem a API por um balanceador de carga, que distribui requisições apenas para as réplicas prontas. Ao centro, o cluster local mantém a configuração em ConfigMaps e Secrets e duas réplicas da API na versão 1.0, cada uma com readiness, que verifica se está pronta para receber tráfego, e liveness, que verifica se está viva e reinicia quando necessário. Uma das réplicas aparece com readiness ainda não satisfeita e, por isso, fora do balanceamento. À direita, o percurso da atualização gradual mostra uma nova réplica na versão 2.0 sendo implantada e validada, a falha na atualização quando a nova versão não fica estável, e o rollback que restaura a versão 1.0 anterior com duas réplicas prontas.

A estratégia `RollingUpdate` usa `maxUnavailable: 0` e `maxSurge: 1`: o controlador cria no máximo uma instância adicional, espera que ela passe na readiness e só então remove uma antiga. Se a imagem estiver ausente, a nova réplica entra em `ImagePullBackOff`, a revisão não se completa e a versão existente continua atendendo. O laboratório da ODA 13 provoca essa falha com `hospital-api:imagem-propositalmente-ausente` e executa `kubectl rollout undo deployment/hospital-api -n hospital`. Numa mudança que inclua schema de banco, o rollback só é seguro se o schema for compatível com a versão anterior ou se houver plano de migração independente.

## Leitura pelas restrições do contexto hospitalar

O [caso hospitalar](../referencia/caso-hospitalar.md#restricoes-arquiteturais) lista seis restrições arquiteturais. A tabela mostra a decisão da topologia que atende cada uma e onde a turma viu a evidência, que a parte 7 do [projeto integrador](../projeto-integrador/index.md#documento-de-arquitetura) aplica à Loja Aurora.

| Restrição | Decisão na topologia | Evidência |
| --- | --- | --- |
| Privacidade | laudo em bucket privado entregue por link temporário e segredos fora do código | ODA 11 |
| Rastreabilidade | correlação no gateway e identificador do evento em todas as filas | Módulo 4 e ODA 12 |
| Interoperabilidade | contratos versionados entre hospital, operadora e laboratório | Módulos 2 e 5 |
| Disponibilidade | réplicas em duas zonas, readiness, rollout sem indisponibilidade e uma fila por consumidor | ODAs 12 e 13 |
| Consistência | escrita condicional, consumidor idempotente e DLQ para o evento inválido | ODAs 09, 11 e 12 |
| Evolução | imagem por digest, manifestos versionados e rollback pelo repositório | [Entrega contínua de contêineres](conceitos.md#entrega-continua-de-conteineres) |
