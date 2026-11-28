# Governança de Serviços

**Encontro:** 4 de 6

Governança de serviços é o conjunto de decisões, responsabilidades e **políticas verificáveis** que permite repetir uma decisão arquitetural em vários serviços e revisá-la quando o contexto muda. Uma política verificável declara a intenção, o responsável e o local de aplicação, além da evidência que comprova o seu efeito e da condição que leva à sua revisão. No laboratório do módulo, a política da rota pública determina que cada chamada receba um identificador de correlação e que o *gateway* aceite no máximo três chamadas por segundo de cada endereço IP. O *gateway* é o componente que recebe as chamadas externas antes do serviço. Cada chamada deixa no Jaeger um *trace*, que é o registro consultável do percurso da chamada entre os componentes. Cada parte dessa política pode ser conferida pela configuração, por uma chamada HTTP ou por uma consulta de telemetria.

O caso condutor do módulo é a plataforma de uma rede hospitalar fictícia que atende pacientes de planos de saúde. Quando um médico pede um exame, a recepção consulta o serviço Elegibilidade, que decide se o beneficiário pode usar o plano naquele momento. Nos planos de saúde, o paciente coberto pelo plano é chamado de beneficiário. Neste módulo, Elegibilidade passa a receber chamadas de dois consumidores externos ao serviço. O portal parceiro é o sistema de uma empresa com contrato com o hospital, enquanto o atendimento presencial é o sistema que a recepção usa nas unidades do hospital.

O [Kong](https://developer.konghq.com/gateway/) publica a rota `/hospital/elegibilidades`, atribui o identificador de correlação quando o consumidor não o envia e limita a taxa de chamadas. O [OpenTelemetry](https://opentelemetry.io/docs/) transporta o contexto de rastreamento até o OpenTelemetry Collector, que o encaminha ao [Jaeger](https://www.jaegertracing.io/docs/) para consulta posterior. Na [Oficina de ferramentas](oficina-de-ferramentas.md), o limite conta as chamadas por endereço IP de origem, porque a rota da oficina não exige credencial do consumidor. Na ODA 08, o Kong identifica cada consumidor por uma chave de API com o *plugin* `key-auth` e conta as chamadas por consumidor, de modo que o portal parceiro e o atendimento presencial recebem cotas separadas.

## Pergunta orientadora

Como fazer uma decisão arquitetural permanecer compreensível, observável e revisável quando mais de uma equipe a utiliza?

Ao final do módulo, você será capaz de distinguir a governança em tempo de projeto da governança em tempo de execução e de manter o catálogo de serviços com responsável e versão de contrato. Também será capaz de escolher entre os [locais de aplicação de uma política](conceitos.md#locais-da-politica), que incluem o *gateway* e o chassi de microsserviços, além do processo auxiliar chamado *sidecar* e do próprio serviço. Os logs, as métricas e os *traces* serão relacionados às perguntas operacionais que cada sinal responde e ao objetivo de nível de serviço (SLO) da capacidade. Na oficina, você executará o Kong em modo DB-less, que lê a configuração de um arquivo versionado sem banco de configuração nem estado criado manualmente num console.

## Percurso de aprendizagem

1. [Conceitos](conceitos.md) define política, catálogo e versionamento, além dos mecanismos de segurança e de resiliência na borda e dos sinais de operação.
2. [Padrões e decisões](padroes-e-decisoes.md) separa os controles do *gateway* das regras do serviço e compara os locais da política com o código das ODAs 07 e 08.
3. Em [Exemplo arquitetural](exemplo-arquitetural.md), acompanhamos uma consulta de elegibilidade pelo *gateway*, pelo serviço e pela telemetria.
4. Em [Estudo de caso](estudo-de-caso.md), analisamos uma equipe de *gateway* que concentrou regras de domínio e atrasou as mudanças dos serviços.
5. Em [Casos reais](casos-reais.md), acompanhamos a perda de 460 milhões de dólares da Knight Capital em 45 minutos, causada por uma implantação incompleta em um de oito servidores.
6. Na [Oficina de ferramentas](oficina-de-ferramentas.md), executamos localmente o Kong, o OpenTelemetry Collector e o Jaeger.
7. Em [Exercícios](exercicios.md), aplicamos os seis níveis da Taxonomia de Bloom a decisões de governança verificáveis.
8. Em [Síntese e referências](sintese-e-referencias.md), consolidamos as heurísticas, a lista de verificação e as fontes do módulo.

```mermaid
flowchart TB
    A[Decisão e ownership] --> B[Política declarada]
    B --> C[Aplicação no gateway ou serviço]
    C --> D[Evidência: logs métricas traces]
    D --> E[Revisão por SLO e risco]
    E --> A
```

**Texto alternativo:** ciclo de governança que transforma uma decisão com responsável em política, aplicação e evidência para revisão.

*Figura 1 — Ciclo de uma política governável. Fonte: curso.*

**Leitura textual:** uma decisão com responsável declarado é escrita como política e aplicada no *gateway* ou no serviço. Os logs, as métricas e os *traces* produzidos pela aplicação permitem revisar a decisão de acordo com o SLO e o risco da capacidade.

## Prática guiada nas ODAs 07 e 08

As ODAs da disciplina são atividades individuais de 25 minutos que executam programas curtos sobre o mesmo caso hospitalar deste módulo, guardados nas pastas `codigo/oda-07` e `codigo/oda-08` do [repositório das ODAs](https://github.com/aulas-marco/odas-arquitetura-software). A ODA 07 usa apenas a biblioteca padrão do Python, enquanto a ODA 08 sobe Kong, OpenTelemetry Collector e Jaeger com Docker e mostra a saída registrada de uma execução real a quem não tiver o Docker instalado. A tabela relaciona cada ODA às seções deste módulo que apresentam o mesmo código com a saída correspondente.

| ODA | Tema | Seções do módulo |
| --- | --- | --- |
| [ODA 07](https://aulas-marco.github.io/odas-arquitetura-software/oda-07/) | Autenticação com chave de API e JWT, escopo, limite por consumidor e a mesma política aplicada no gateway, num chassi e num *sidecar* | [Segurança na borda](conceitos.md#seguranca-na-borda), [Locais da política](conceitos.md#locais-da-politica), [Segurança na borda](padroes-e-decisoes.md#seguranca-na-borda) e [Local da política](padroes-e-decisoes.md#local-da-politica) |
| [ODA 08](https://aulas-marco.github.io/odas-arquitetura-software/oda-08/) | Kong com chave de API, limite, correlação e verificação de saúde passiva, e o trace consultado no Jaeger | [Resiliência na borda](conceitos.md#resiliencia-na-borda), [Evidência em execução](conceitos.md#evidencia-em-execucao), [Resiliência na borda](padroes-e-decisoes.md#resiliencia-na-borda) e [Correlação e rastreamento distribuído](padroes-e-decisoes.md#correlacao-rastreabilidade-e-rastreamento-distribuido) |

A preparação opcional do Docker para a ODA 08 está no [roteiro do Módulo 0 das ODAs](https://aulas-marco.github.io/odas-arquitetura-software/modulo-0/docker/), que inclui o download das imagens antes da aula.

## Limite entre o gateway e o domínio {#limite-deliberado}

O *gateway* é a entrada técnica do serviço e cuida do roteamento, da autenticação dos consumidores e do limite de tráfego, além da propagação do contexto de rastreamento. A decisão sobre a elegibilidade do beneficiário, as exceções clínicas e a responsabilidade pela capacidade ficam fora do *gateway*. Uma regra de domínio escrita no *gateway* fica difícil de testar junto do vocabulário que a define e tende a ser alterada por quem não responde pela capacidade. A seção [Gateway como borda técnica](padroes-e-decisoes.md#gateway-como-borda-tecnica) mostra a separação entre as verificações do Kong e a regra do plano vencido, que permanece escrita só no serviço Elegibilidade.
