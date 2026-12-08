# Módulo 6 — Arquiteturas de nuvem

**Encontro:** 6 de 6

Computação em nuvem é uma maneira de obter capacidade computacional por serviço e de operar essa capacidade com fronteiras de responsabilidade, automação, medição e descarte. Um desenho com ícones de fornecedor ou a decisão automática de “migrar tudo” não respondem por nenhuma dessas fronteiras. Para a plataforma hospitalar, a pergunta prática é como manter a API de elegibilidade disponível durante uma atualização, absorver aumento de consultas sem desperdiçar recursos e saber voltar a um estado conhecido quando a implantação falha.

O resultado deste módulo é justificar escolhas de **IaaS**, **PaaS** e **SaaS** a partir de atributos de qualidade e conduzir uma implantação local em Kubernetes. Ao final, você terá uma API `hospital-api` com duas réplicas, probes de readiness e liveness, recursos declarados, atualização gradual e rollback observável. O laboratório usa Docker e kind localmente. Ele não pede cadastro, informação de pagamento, dados clínicos ou provedor remoto.

## Pergunta orientadora

Como transformar necessidade de elasticidade, resiliência e custo em decisões operacionais verificáveis, sem transferir responsabilidade para a palavra “nuvem”?

Uma resposta começa separando capacidade de produto. Um provedor pode tornar hardware, rede ou runtime disponíveis rapidamente, mas a organização ainda escolhe o que medir, quais dados podem sair de uma zona de confiança, quando uma instância está pronta e quanto custa manter uma capacidade ociosa. O Kubernetes não conhece prioridade clínica. Ele só reconcilia o estado que recebeu. Portanto, manifesto, imagem, endpoint de saúde, orçamento e procedimento de recuperação são partes da arquitetura.

## Percurso de aprendizagem

1. Em [Conceitos](conceitos.md), distinguimos modelos de serviço, responsabilidade compartilhada, região, zona, contêiner e orquestração.
2. Em [Padrões e decisões](padroes-e-decisoes.md), avaliamos stateless e stateful, doze fatores, elasticidade, resiliência, custo e lock-in, com o código e a saída das ODAs 11 e 12.
3. Em [Exemplo arquitetural](exemplo-arquitetural.md), lemos a implantação de elegibilidade e suas garantias reais.
4. Em [Estudo de caso](estudo-de-caso.md), comparamos alternativas para uma janela de agendamento hospitalar.
5. Em [Casos reais](casos-reais.md), acompanhamos o iFood sair de um guia impresso de cardápios em 1997 até absorver 22,2 milhões de pedidos num fim de semana de 2026.
6. Na [Oficina de ferramentas](oficina-de-ferramentas.md), criamos um cluster kind, carregamos uma imagem local, observamos rollout e fazemos rollback seguro.
7. Em [Exercícios](exercicios.md), usamos os seis níveis da Taxonomia de Bloom para defender decisões e evidências.
8. Em [Síntese e referências](sintese-e-referencias.md), consolidamos equivalências em Java e .NET e fontes públicas.

**Texto alternativo:** clientes chegam a um Service, que distribui somente para dois Pods prontos. O Deployment os mantém e o HPA pode mudar a quantidade quando houver métrica.

*Figura 5 — Estado declarado da API de elegibilidade no laboratório local. Fonte: curso.*

```mermaid
flowchart LR
    U[Portal ou integração] --> S[Service hospital-api]
    S --> P1[Pod pronto]
    S --> P2[Pod pronto]
    D[Deployment] --> P1
    D --> P2
    H[HPA] -. mede utilização .-> D
```

**Leitura textual da figura:** clientes chegam ao Service, que só encaminha tráfego aos Pods prontos. O Deployment mantém réplicas e conduz atualizações. O HPA pode ajustar a quantidade conforme uma métrica configurada, desde que o cluster forneça essa métrica.

## Prática guiada nas ODAs 11, 12 e 13

As ODAs da disciplina são atividades individuais de 25 minutos que executam programas curtos sobre o mesmo caso hospitalar deste módulo, guardados nas pastas `codigo/oda-11`, `codigo/oda-12` e `codigo/oda-13` do [repositório das ODAs](https://github.com/aulas-marco/odas-arquitetura-software). As ODAs 11 e 12 usam a biblioteca Moto para simular as APIs da AWS dentro do Python, sem conta, sem cartão e sem Docker. A ODA 13 percorre a oficina deste módulo com Docker e kind e mostra a saída registrada de uma execução real a quem não tiver o Docker instalado.

| ODA | Tema | Seções do módulo |
| --- | --- | --- |
| [ODA 11](https://aulas-marco.github.io/odas-arquitetura-software/oda-11/) | Armazenamento de objetos, estado fora da réplica e configuração e segredo fora do código com serviços gerenciados | [Serviços gerenciados e funções](conceitos.md#servicos-gerenciados-e-funcoes) e [Serviços gerenciados em código](padroes-e-decisoes.md#servicos-gerenciados-em-codigo) |
| [ODA 12](https://aulas-marco.github.io/odas-arquitetura-software/oda-12/) | Função acionada por um arquivo novo, fan-out por tópico e filas, nova tentativa e DLQ declaradas na fila | [Serviços gerenciados e funções](conceitos.md#servicos-gerenciados-e-funcoes) e [Funções disparadas por eventos em código](padroes-e-decisoes.md#funcoes-disparadas-por-eventos-em-codigo) |
| [ODA 13](https://aulas-marco.github.io/odas-arquitetura-software/oda-13/) | Imagem, cluster kind, Deployment com duas réplicas, reconciliação, atualização bloqueada e rollback | [Contêiner, imagem e orquestração](conceitos.md#conteiner-imagem-e-orquestracao), [Resiliência, rollout e rollback](padroes-e-decisoes.md#resiliencia-rollout-e-rollback) e [Oficina de ferramentas](oficina-de-ferramentas.md) |

## Limite deliberado

Não há promessa de alta disponibilidade apenas porque existem duas réplicas: um cluster local tem um único nó e não representa falha de zona. Também não há segredo, prontuário ou identificador real no repositório. O HPA é declarado para estudar o contrato entre demanda e capacidade. Um kind básico pode não ter Metrics Server e, nesse caso, mostrar métrica indisponível sem afetar o rollout. O exercício procura evidência e limites.
