# Estudo de caso: a janela de agendamento e o pico previsível

## Situação

Toda segunda-feira, às 7h, a recepção das unidades e o portal parceiro consultam a elegibilidade dos pacientes agendados para a semana, pelo mesmo gateway do [Módulo 4](../modulo-4-governanca/exemplo-arquitetural.md). Elegibilidade depende da operadora do plano, que já respondia com demora no [Módulo 3](../modulo-3-servicos/padroes-e-decisoes.md#chamadas-sincronas-orcamento-de-falha). O volume normal é baixo, mas a janela de vinte minutos produz picos. Na última ocorrência, a recepção recebeu respostas lentas, e a equipe concluiu que “precisa de nuvem”, frase que ainda não distingue fatos de hipóteses. Os sinais disponíveis são a latência p95 da API, a taxa de respostas 5xx, o uso de CPU e memória dos Pods, o tempo de resposta da operadora e a idade das requisições pendentes. Não há dado clínico no exercício.

O primeiro diagnóstico separa camadas, e cada combinação de sinais aponta para uma ação diferente.

![Três hipóteses para a lentidão da janela de segunda-feira, cada uma com o sinal que a indica e a ação correspondente.](../assets/images/m06-diagnostico-pico.svg)

*Figura 29 — Diagnóstico da lentidão na janela de agendamento. Fonte: curso.*

**Leitura textual da figura:** Na segunda-feira às 7h, o pico de consultas de elegibilidade produz respostas lentas. Três sinais levam a três hipóteses. CPU dos Pods baixa com o tempo de resposta da operadora em alta aponta para a dependência externa, e a ação é proteger a chamada com prazo, disjuntor e fila. CPU dos Pods no limite com a operadora folgada aponta para falta de réplicas, e a ação é escalar horizontalmente com o HPA. Sessão perdida ao trocar de réplica aponta para estado na memória, e a ação é levar o estado para fora da réplica antes de escalar.

Se a CPU dos Pods fica baixa enquanto o tempo da operadora sobe, aumentar Pods não resolve, e a resposta é o orçamento de falha do Módulo 3, com prazo, disjuntor e, quando o contrato permite, a resposta com protocolo na situação `recebida` que a API já devolvia no [Módulo 2](../modulo-2-apis/exemplo-arquitetural.md). Se os Pods atingem o pedido de CPU e a operadora tem folga, a [escala horizontal](padroes-e-decisoes.md#elasticidade-e-escalabilidade) ajuda. Se a sessão se perde ao trocar de réplica, o estado precisa sair da réplica antes de escalar, como pede o [fator 6](padroes-e-decisoes.md#estado-fora-da-replica), e a carga sintética confirma a hipótese antes da mudança.

## Alternativas

| Alternativa | Quando faz sentido | Benefício | Risco ou custo |
| --- | --- | --- | --- |
| VMs em IaaS com autoscaling | equipe opera SO e rede | controle de runtime e rede | patches, imagens de VM e operação própria |
| runtime PaaS para API stateless | contrato de deploy atende à plataforma | reduz trabalho de host e escala | limites de runtime e integração específicos |
| Kubernetes gerenciado | múltiplas cargas exigem políticas comuns | declarações portáveis e controles de rollout | curva operacional, custo de cluster e add-ons |
| SaaS de agenda integrado | processo não é diferencial e contrato é suficiente | entrega funcional rápida | residência, integração, exportação e lock-in |
| funções com filas para a parte assíncrona | a consulta pode responder com protocolo e concluir depois | custo próximo de zero fora da janela | tempo máximo de execução e partida a frio |

Não há vencedora genérica. Para uma capacidade simples com poucos serviços, PaaS pode diminuir risco mais que operar Kubernetes. Para várias cargas que já precisam de isolamento, observabilidade e deploy consistentes, um cluster pode justificar sua operação. A plataforma hospitalar usa kind no ensino para tornar Deployment e rollback visíveis. Esse uso didático não recomenda Kubernetes em produção.

## Contextos de mercado como fonte de perguntas

**AWS** é um vocabulário concreto para discutir ofertas. Uma máquina virtual como o EC2 se aproxima do IaaS, um banco gerenciado desloca mais responsabilidade para o provedor e um produto de agenda configurado pode ser SaaS. Os nomes não respondem por residência de dados, custo de saída ou continuidade, e a decisão do hospital começa pelos atributos e pelo contrato.

Dois casos públicos ajudam a calibrar os resultados e os limites de uma escolha de nuvem. Ambos têm resultado numérico publicado por quem vendeu ou implantou a solução.

O **iFood**, caso real deste módulo contado em [Casos reais](casos-reais.md), adotou Kubernetes gerenciado e publicou redução de 40% no custo, com cerca de 2.000 microsserviços.

O **Taco Bell** seguiu por outro caminho e reescreveu o comércio eletrônico sobre serviços *serverless* da AWS, com Lambda, API Gateway, EventBridge, DynamoDB e S3. A consultoria que conduziu o trabalho publicou **redução de 90% no custo de infraestrutura** e **de 90% na complexidade do código**, para mais de 42 milhões de clientes por semana. O gatilho foi o salto de pedidos pelo aplicativo na pandemia, e a razão declarada para escolher *serverless* foi a escalabilidade.

O contraste está no que cada empresa deixou de operar. O iFood ficou com a operação do cluster e manteve o controle do runtime. O Taco Bell deixou de ter runtime para operar e passou a depender do modelo de funções do provedor.

Nenhum dos dois relatos prova que o hospital deve adotar AWS, *serverless* ou Kubernetes. Os números foram publicados por quem vendeu ou implantou a solução, e uma redução de 90% em infraestrutura nada diz sobre o custo total, que inclui licença, plantão e reescrita.

Fontes destes dois casos: [Taco Bell, estudo de caso da Caylent](https://caylent.com/case-study/taco-bell) e o [vídeo sobre a jornada serverless do Taco Bell](https://www.youtube.com/watch?v=sezX7CSbXTg), além das fontes do iFood listadas em [Casos reais](casos-reais.md).

Para cada hipótese de provedor, a equipe declara o que fica sob sua responsabilidade, como exportará os dados, que sinal confirmará o benefício e quando revisará a decisão.

## Representar a arquitetura de referência na AWS

Traduzir o modelo de referência do módulo para um provedor concreto é um exercício útil, desde que a tradução venha depois do princípio. O portfólio abaixo reúne os serviços básicos da AWS por categoria e serve como vocabulário para essa tradução. A tabela de referência original vem da ByteByteGo.

| Computação | Para que serve |
| --- | --- |
| Amazon EC2 | servidores virtuais na nuvem |
| AWS Lambda | funções *serverless* para cargas orientadas a eventos |
| Amazon ECS | orquestração gerenciada de contêineres |
| Amazon EKS | gerenciamento de clusters Kubernetes |
| AWS Fargate | computação *serverless* para contêineres |

| Armazenamento | Para que serve |
| --- | --- |
| Amazon S3 | armazenamento de objetos escalável |
| Amazon EBS | armazenamento em bloco para instâncias EC2 |
| Amazon FSx | armazenamento de arquivos gerenciado |
| AWS Backup | automação centralizada de cópias de segurança |
| Amazon Glacier | armazenamento frio para arquivamento |

| Banco de dados | Para que serve |
| --- | --- |
| Amazon RDS | banco relacional gerenciado |
| Amazon DynamoDB | banco NoSQL de baixa latência |
| Amazon Aurora | banco nativo de nuvem de alto desempenho |
| Amazon Redshift | *data warehousing* escalável |
| Amazon ElastiCache | cache em memória com Redis ou Memcached |
| Amazon DocumentDB | banco de documentos compatível com MongoDB |
| Amazon Keyspaces | serviço gerenciado compatível com Cassandra |

| Rede e segurança | Para que serve |
| --- | --- |
| Amazon VPC | rede isolada na nuvem |
| AWS CloudFront | rede de entrega de conteúdo |
| AWS Route 53 | serviço de nomes de domínio escalável |
| AWS WAF | proteção contra ataques a aplicações web |
| AWS Shield | proteção contra negação de serviço distribuída |

| IA e aprendizado de máquina | Para que serve |
| --- | --- |
| Amazon SageMaker | criar, treinar e implantar modelos |
| AWS Rekognition | análise de imagem e vídeo |
| AWS Textract | extração de texto de documentos digitalizados |
| Amazon Comprehend | processamento de linguagem natural |

| Monitoramento e DevOps | Para que serve |
| --- | --- |
| Amazon CloudWatch | métricas, logs e alertas |
| AWS X-Ray | rastreamento distribuído de aplicações |
| AWS CodePipeline | automação de esteira de CI e entrega |
| AWS CloudFormation | infraestrutura como código |

Um desenho pronto ajuda a calibrar o nível de detalhe esperado.

![Diagrama isométrico de uma arquitetura AWS com Route 53, CloudFront, S3 para recursos estáticos, balanceadores em duas zonas de disponibilidade, instâncias EC2 sob auto scaling e um par RDS primário e réplica com replicação entre zonas.](https://github.com/user-attachments/assets/7f2fb3aa-d983-4b7b-aff4-dcd7dcd39c56)

*Figura 16 — Nível de detalhe esperado num diagrama de arquitetura de nuvem. Fonte: Cloudcraft.*

**Leitura textual da figura:** um usuário chega por duas vias, o Amazon Route 53 para resolução de nome e o CloudFront como rede de entrega de conteúdo, que busca recursos estáticos no S3. Do CloudFront o tráfego segue para um balanceador Elastic Load Balancing e daí para instâncias EC2 distribuídas em duas zonas de disponibilidade, marcadas como AZ A e AZ B. Faixas alaranjadas atravessam os grupos de instâncias indicando auto scaling. Um segundo balanceador aparece adiante, encaminhando para outra camada de instâncias. À direita, um banco RDS primário replica para uma réplica RDS em outra zona, com a ligação rotulada como replicação entre zonas. Um cadeado à esquerda representa o controle de segurança na borda.

A [Figura 28 do exemplo arquitetural](exemplo-arquitetural.md#a-plataforma-hospitalar-na-aws) mostra uma tradução possível para a plataforma hospitalar. A tradução responsável mantém a ordem. O atributo vem primeiro, depois o princípio, e só então o serviço. “Reduzir operação de runtime” pode chegar a Fargate ou a um runtime gerenciado. “Manter controle de rede e sistema” pode chegar a EC2 dentro de uma VPC. “Comprar capacidade não diferenciadora” pode chegar a um SaaS de agenda. O caminho inverso, que parte do serviço e depois procura a justificativa, produz o desenho bonito que ninguém consegue defender numa revisão.

## Proposta inicial verificável

A proposta para a janela de segunda-feira segue a topologia da Figura 28. Elegibilidade continua sem estado, com o estado durável no banco do serviço, e a equipe define um SLO de latência e disponibilidade para os vinte minutos da janela, por exemplo p95 abaixo de um segundo. O Deployment começa com duas réplicas em zonas distintas e pedidos de CPU medidos, e o HPA de duas a cinco réplicas entra só depois de verificada a métrica. A chamada à operadora mantém prazo e disjuntor. Quando a operadora não responde a tempo, a API devolve o protocolo na situação `recebida` e conclui a consulta por fila, em vez de manter a conexão até falhar.

O orçamento inclui tempo de cluster, banco, logs, traces, transferência e trabalho de plantão. Uma etiqueta relaciona recursos ao produto e ambiente. Uma política reduz ambiente de teste fora do horário. Para lock-in, a equipe documenta o serviço específico escolhido, formato de exportação, identidade usada, custo de saída e teste periódico de restauração. Basta registrar o que seria difícil mudar e o motivo da dificuldade, sem criar uma camada de abstração que esconda todos os serviços.

## Incidente de atualização

Na sexta-feira, a versão nova da API aponta para uma tag que não existe no registro de imagens, o mesmo incidente que a [ODA 13](https://aulas-marco.github.io/odas-arquitetura-software/oda-13/) reproduz e a [Figura 25](padroes-e-decisoes.md#resiliencia-rollout-e-rollback) resume. O rollout não completa porque as novas réplicas não iniciam. As antigas continuam atendendo graças a `maxUnavailable: 0`, mas o rollout fica bloqueado. O operador confirma revisão, eventos e status dos Pods. Depois executa rollback para a revisão anterior, confirma duas réplicas prontas e abre investigação sobre o pipeline de publicação. Não apaga Pods manualmente nem altera produção para “testar”.

O caso mostra que resiliência começa por reduzir alcance da mudança e aumentar observabilidade. A melhoria posterior pode ser publicar por digest, validar existência da imagem antes do rollout e exigir evidência de health endpoints. O rollback contém o incidente, e o aprendizado consiste em corrigir a barreira que permitiu a publicação da tag inválida.
