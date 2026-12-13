# Projeto integrador

## Enunciado

A Loja Aurora vende pela internet e quer substituir a aplicação única que hoje atende o site, o aplicativo e um marketplace parceiro. Você é a pessoa responsável pela nova arquitetura do backend e vai entregá-la em um repositório público do GitHub.

O repositório reúne um documento de arquitetura em sete partes, os ADRs das decisões principais e três provas de conceito (POC) que executam as decisões de maior risco. O trabalho é individual. As POCs podem ser escritas em Python ou JavaScript, em C# ou Java, em PHP ou em outra linguagem de sua preferência.

![Pasta docs com as sete partes do documento, pasta adr com seis registros de decisão e pasta poc com três provas de conceito.](../assets/images/pi-conteudo-do-repositorio.svg)

*Figura 1 — Conteúdo do repositório do trabalho final. Fonte: curso.*

**Leitura textual da figura:** À esquerda, o documento de arquitetura na pasta `docs/` tem sete partes em sequência, da parte de contexto e qualidade até a parte de nuvem e implantação. Cada parte está ligada a um módulo da disciplina. À direita, a pasta `adr/` guarda seis registros de decisão, um para cada parte de 2 a 7. A pasta `poc/` guarda as três provas de conceito, que são a API de Pedidos, o fechamento de pedido e a implantação.

## Loja Aurora

A Loja Aurora vende utilidades domésticas e pequenos eletrônicos há oito anos. O catálogo tem 40 mil itens e a loja recebe em média 3 mil pedidos por dia. No último dia de Black Friday a loja recebeu 28 mil pedidos, com um pico de 120 pedidos por minuto. A equipe de tecnologia tem três times de cinco pessoas e nenhum time dedicado a infraestrutura.

![O backend da Loja Aurora no centro, quatro pessoas e canais à esquerda e três sistemas externos à direita.](../assets/images/pi-contexto-loja-aurora.svg)

*Figura 2 — Contexto da Loja Aurora. Fonte: curso.*

**Leitura textual da figura:** No centro está o backend da Loja Aurora que será redesenhado no trabalho. À esquerda estão as pessoas e os canais que usam o backend, que são o cliente e o atendimento, a operação logística e o marketplace parceiro. À direita estão o provedor de pagamento, a transportadora e o emissor de nota fiscal, que são os sistemas externos dos quais o backend depende.

As capacidades em escopo são catálogo · carrinho · pedidos · pagamentos · estoque · entrega · nota fiscal · notificações. Recomendação de produtos, marketing e contabilidade ficam fora do trabalho.

A diretoria aprovou a nova arquitetura depois dos seis incidentes do último ano listados na tabela abaixo. Cada incidente aponta o atributo de qualidade que a arquitetura precisa proteger.

| Incidente do último ano | Atributo afetado |
| --- | --- |
| A página de produto ficou lenta na Black Friday porque busca, carrinho e pedido disputam o mesmo banco | Desempenho e disponibilidade no pico |
| Um clique duplo em "Finalizar compra" gerou dois pedidos e duas autorizações de pagamento | Efeito único |
| O site exibiu itens já vendidos e 312 pedidos foram cancelados por falta de produto | Consistência do estoque |
| A compra parou durante os 40 minutos em que a transportadora ficou fora do ar | Disponibilidade diante de falha externa |
| A versão antiga do aplicativo deixou de exibir pedidos quando um campo mudou de nome | Evolução de contrato |
| A equipe levou dois dias para achar em qual sistema um pedido falhou | Rastreabilidade |

Os dados pessoais do cliente seguem a LGPD. Os dados do meio de pagamento ficam somente no provedor de pagamento.

## Documento de arquitetura

O documento de arquitetura fica na pasta `docs/` do repositório com um arquivo Markdown para cada uma das sete partes. Cada parte de 2 a 7 termina com um ADR no [template de ADR](../referencia/template-adr.md). O ADR usa o caso real do módulo como argumento a favor ou contra a decisão.

| Parte | O que decidir e registrar | Módulo | ADR e caso real |
| --- | --- | --- | --- |
| 1 · Contexto e qualidade | Diagrama de contexto · quatro [cenários de qualidade](../referencia/atributos-de-qualidade.md) com medida para pico, estoque, contrato e modificabilidade | [1](../modulo-1-visao-geral/index.md) | Sem ADR |
| 2 · Estilo e estrutura | Estilo inicial entre camadas, microkernel e monólito modular · diagrama de módulos · importação do catálogo do fornecedor como *pipes and filters* | [1](../modulo-1-visao-geral/index.md) | `ADR-001` · Prime Video |
| 3 · APIs e integrações | Tipos de API por consumidor, incluindo os coletores do centro de distribuição · estilo entre REST, gRPC, GraphQL e WebSocket · `openapi.yaml` da API de Pedidos · mapa de erros · evolução do contrato · adaptadores de pagamento e transportadora · plataforma de APIs | [2](../modulo-2-apis/index.md) | `ADR-002` · API do Twitter |
| 4 · Serviços e dados | *Bounded contexts* e diagrama de contêineres · dono de cada dado e persistência · SAGA do fechamento de pedido · prazo, nova tentativa e disjuntor · CAP, CQRS e *event sourcing* · migração com estrangulador e chassi | [3](../modulo-3-servicos/index.md) | `ADR-003` · Netflix |
| 5 · Governança | Políticas de identidade e de limite de tráfego · mTLS e segredo fora do código · local de cada política · *gateway* e *backend for frontend* · catálogo e versionamento de serviços · *logs* e métricas · *traces* e SLO | [4](../modulo-4-governanca/index.md) | `ADR-004` · Knight Capital |
| 6 · Eventos | Eventos do pedido · contrato de `PedidoConfirmado.v1` · *broker* e fila, tópico ou *log* · partição e grupos de consumidores · *outbox*, *inbox* e idempotência · DLQ · tecnologia de mensageria | [5](../modulo-5-eventos/index.md) | `ADR-005` · LinkedIn |
| 7 · Nuvem e implantação | Modelo de execução por serviço · regiões e zonas · doze fatores · capacidade para 120 pedidos por minuto · esteira de entrega e infraestrutura como código · *rollout* e *rollback* · custo, *lock-in* e os seis Rs | [6](../modulo-6-nuvem/index.md) | `ADR-006` · iFood |

Quando uma parte posterior mudar uma decisão anterior, crie um ADR novo que substitui o antigo. O ADR antigo continua no repositório com o estado "substituída".

## Provas de conceito

As três POCs implementam o caminho de um pedido, do clique do cliente até a nota fiscal. A Figura 3 mostra a parte do caminho que cada POC cobre.

![Fluxo vertical do pedido do cliente até a nota fiscal com as molduras das POCs 1 a 3.](../assets/images/pi-fechamento-de-pedido-e-pocs.svg)

*Figura 3 — Fechamento de pedido e as três provas de conceito. Fonte: curso.*

**Leitura textual da figura:** De cima para baixo, o cliente envia o pedido ao *gateway* e o *gateway* repassa o pedido à API de Pedidos. Esses dois elementos formam a POC 1. A API inicia a SAGA do pedido, que reserva o estoque e pede a autorização do pagamento. Com o pagamento autorizado, a SAGA publica o evento `PedidoConfirmado` no tópico lido pelos consumidores de nota fiscal e de notificações. SAGA, tópico e consumidores formam a POC 2. Uma moldura externa marca a POC 3, que implanta a solução em contêiner ou em função.

| POC | O que implementar | O que `evidencia.md` mostra | Referência |
| --- | --- | --- | --- |
| 1 · API de Pedidos | API em camadas que cumpre o `openapi.yaml`, com a regra de pedido na camada de domínio, atrás de um *gateway* | Contrato validado · mesmo pedido para a mesma `Idempotency-Key` · respostas `401`, `403`, `429` e `200` · correlação no *log* | ODAs [01](https://aulas-marco.github.io/odas-arquitetura-software/oda-01/), [03](https://aulas-marco.github.io/odas-arquitetura-software/oda-03/) e [07](https://aulas-marco.github.io/odas-arquitetura-software/oda-07/) |
| 2 · Fechamento de pedido | SAGA orquestrada com estoque e pagamento simulados e consumidor idempotente de `PedidoConfirmado.v1` | Pagamento recusado com estoque liberado · disjuntor aberto · compensação em `requer_intervencao` · mensagem repetida com uma só nota fiscal · mensagem inválida na DLQ | ODAs [05](https://aulas-marco.github.io/odas-arquitetura-software/oda-05/), [06](https://aulas-marco.github.io/odas-arquitetura-software/oda-06/) e [09](https://aulas-marco.github.io/odas-arquitetura-software/oda-09/) |
| 3 · Implantação | Opção A com contêiner de duas réplicas e verificações de prontidão e vitalidade · opção B com função acionada por evento simulada pelo Moto | Opção A com Pod recriado e `rollout undo` · opção B com miniatura gerada e mensagem na DLQ | ODAs [11](https://aulas-marco.github.io/odas-arquitetura-software/oda-11/), [12](https://aulas-marco.github.io/odas-arquitetura-software/oda-12/) e [13](https://aulas-marco.github.io/odas-arquitetura-software/oda-13/) |

Cada POC tem um `README.md` com os comandos de execução e um `evidencia.md` com a saída do programa copiada do terminal. Código das ODAs pode ser reaproveitado quando for adaptado à Loja Aurora e a origem for citada no README.

## Repositório no GitHub

![Seis passos em duas linhas do repositório vazio até o envio do link.](../assets/images/pi-passos-no-github.svg)

*Figura 4 — Passos no GitHub do repositório vazio ao envio. Fonte: curso.*

**Leitura textual da figura:** Na primeira linha, os passos são criar o repositório público, gravar a estrutura inicial no primeiro commit e gravar um commit para cada artefato. Na segunda linha, os passos são concluir as POCs com código e evidência, criar a tag `entrega-final` e enviar o endereço do repositório no ambiente virtual.

O [Módulo 0 das ODAs](https://aulas-marco.github.io/odas-arquitetura-software/modulo-0/) instala o Git e o VS Code. Os comandos abaixo rodam no Git Bash do Windows e no terminal do macOS e do Linux. O comando `gh` é o [GitHub CLI](https://cli.github.com/), que faz o login e cria o repositório.

```bash
# 1. Configuração do Git e login no GitHub, uma vez por computador
git config --global user.name "Seu Nome"
git config --global user.email "email-da-conta-do-github@exemplo.com"
gh auth login

# 2. Repositório público copiado para o computador
gh repo create loja-aurora-arquitetura --public --clone
cd loja-aurora-arquitetura

# 3. Estrutura inicial no primeiro commit
mkdir docs adr poc
echo "# Loja Aurora - arquitetura do backend" > README.md
touch docs/.gitkeep adr/.gitkeep poc/.gitkeep
git add .
git commit -m "chore: estrutura inicial"
git push -u origin main

# 4. Um commit por artefato, repetido para cada arquivo
git add docs/1-contexto-e-qualidade.md
git commit -m "docs: contexto e cenários de qualidade"
git push

# 5. Tag final no último commit
git tag -a entrega-final -m "Trabalho final"
git push origin entrega-final
```

A estrutura final do repositório segue o modelo abaixo.

```text
loja-aurora-arquitetura/
├── README.md                     índice com link para cada parte, ADR e POC
├── docs/
│   ├── 1-contexto-e-qualidade.md
│   ├── 2-estilo-e-estrutura.md
│   ├── 3-apis-e-integracoes.md
│   ├── openapi.yaml
│   ├── 4-servicos-e-dados.md
│   ├── 5-governanca.md
│   ├── 6-eventos.md
│   ├── pedido-confirmado.yaml
│   └── 7-nuvem-e-implantacao.md
├── adr/
│   ├── ADR-001-estilo-inicial.md
│   └── ADR-002 até ADR-006
└── poc/
    ├── 1-api-de-pedidos/         README.md, código e evidencia.md
    ├── 2-fechamento-de-pedido/   README.md, código e evidencia.md
    └── 3-implantacao/            README.md, código e evidencia.md
```

As mensagens de commit usam o prefixo `docs:` para documento e ADR, `feat:` para código e contratos e `test:` para testes e evidências. Cada parte do documento, cada ADR e cada POC tem pelo menos um commit próprio. O histórico precisa mostrar o trabalho distribuído ao longo das semanas, com a tag `entrega-final` no último commit.

## Avaliação

| Critério | Peso |
| --- | ---: |
| Contexto, estilo e estrutura | 10% |
| APIs e integrações | 15% |
| Serviços e dados | 15% |
| Governança | 10% |
| Eventos | 15% |
| Nuvem e implantação | 10% |
| Provas de conceito | 15% |
| Repositório e histórico de commits | 10% |

Cada parte do documento é julgada pela ligação entre a restrição da Loja Aurora, a alternativa escolhida, a consequência e a evidência. Um ADR completo compara alternativas reais pelas mesmas forças e define o gatilho de revisão. Uma POC completa executa com os comandos do README e produz a saída registrada em `evidencia.md`.

## Cobertura da disciplina

A tabela mostra onde cada assunto dos seis módulos aparece no trabalho.

| Módulo | Assuntos aplicados | Onde aparecem |
| --- | --- | --- |
| [1 · Estilos](../modulo-1-visao-geral/index.md) | Estilos arquiteturais · camadas lógicas e físicas · *pipes and filters* · microkernel · monólito modular · cenários de qualidade · ADR · [Prime Video](../modulo-1-visao-geral/casos-reais.md) | Partes 1 e 2 · POC 1 · `ADR-001` |
| [2 · APIs](../modulo-2-apis/index.md) | Semântica do HTTP · recursos e erros · restrições REST · gRPC, GraphQL e WebSocket · tipos de API web, móvel, nuvem, integração, multicanal e IoT · contrato verificável e evolução · adaptador · idempotência · plataforma de APIs · [Twitter](../modulo-2-apis/casos-reais.md) | Parte 3 · POC 1 · `ADR-002` |
| [3 · Serviços](../modulo-3-servicos/index.md) | Capacidade e *bounded context* · coesão e acoplamento · banco por serviço · persistência poliglota · falha parcial · prazo, nova tentativa e disjuntor · CAP · SAGA · CQRS · *event sourcing* · estrangulador e chassi · [Netflix](../modulo-3-servicos/casos-reais.md) | Parte 4 · POC 2 · `ADR-003` |
| [4 · Governança](../modulo-4-governanca/index.md) | Governança em projeto e execução · política verificável · catálogo, *ownership* e versionamento · chave de API, OAuth 2.0, JWT e escopo · mTLS · limite de tráfego · *gateway*, BFF, chassi, *sidecar* e *service mesh* · balanceamento e *cache* · correlação, *logs*, *traces* e SLO · [Knight Capital](../modulo-4-governanca/casos-reais.md) | Parte 5 · POC 1 · `ADR-004` |
| [5 · Eventos](../modulo-5-eventos/index.md) | Evento, comando e mensagem · contrato do evento · *broker* e *mediator* · fila, tópico e *log* · partição, grupo e atraso · entrega pelo menos uma vez · idempotência · ordem por chave · evolução de esquema · DLQ · *outbox* e *inbox* · RabbitMQ, Kafka e serviços gerenciados · [LinkedIn](../modulo-5-eventos/casos-reais.md) | Parte 6 · POC 2 · `ADR-005` |
| [6 · Nuvem](../modulo-6-nuvem/index.md) | Modelos de serviço · serviços gerenciados e funções · região e zona · imagem, contêiner e orquestração · prontidão e vitalidade · doze fatores · elasticidade · *rollout* e *rollback* · entrega contínua · infraestrutura como código · Swarm e Kubernetes · custo e *lock-in* · seis Rs · [iFood](../modulo-6-nuvem/casos-reais.md) | Parte 7 · POC 3 · `ADR-006` |

## Envio

Confira se o repositório abre em uma janela anônima do navegador e se a tag `entrega-final` aparece na lista de tags do GitHub. Envie o endereço `https://github.com/SEU-USUARIO/loja-aurora-arquitetura` na atividade da disciplina no ambiente virtual.
