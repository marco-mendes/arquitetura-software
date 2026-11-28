# Estudo de caso

O estudo de caso usa a plataforma da rede hospitalar fictícia do módulo, que atende pacientes de planos de saúde. Quando um médico pede um exame, a recepção consulta o serviço Elegibilidade, que decide se o beneficiário pode usar o plano naquele momento. O beneficiário é o paciente coberto por um plano de saúde. Os consumidores externos de Elegibilidade são o portal parceiro de uma empresa com contrato com o hospital e o sistema de atendimento presencial usado pela recepção nas unidades.

O estudo descreve uma fase em que a plataforma cresceu de uma API única para oito serviços. Para padronizar as integrações, a organização criou uma equipe de *gateway* que exigia a abertura de uma solicitação para qualquer rota, cabeçalho ou mudança de limite. O catálogo de serviços era uma planilha sem responsável declarado. A equipe de *gateway* passou a copiar para *scripts* executados no *gateway* regras de negócio como “exame de alto risco precisa de autorização”. Nos incidentes, cada serviço registrava um identificador diferente e o painel de operação mostrava apenas a latência média. O resultado foi uma fila de solicitações, regras duplicadas entre o *gateway* e os serviços e investigações de incidente demoradas.

## Diagnóstico das responsabilidades

O roteamento, o TLS e a proteção de volume são candidatos a uma política comum aplicada no *gateway*, assim como a autenticação técnica e a correlação descritas em [Segurança na borda](conceitos.md#seguranca-na-borda). O problema do caso está na confusão entre a centralização da plataforma e a centralização do conhecimento de domínio. A regra do exame de alto risco depende do estado da autorização, das exceções clínicas e da evolução do vocabulário, de modo que pertence a uma capacidade de domínio. Quando essa regra fica no *gateway*, a equipe responsável pelo domínio precisa negociar a alteração de um código que não controla, enquanto o *gateway* passa a interpretar informações que não deveria conhecer.

O primeiro diagnóstico separou as decisões de acordo com o responsável por cada uma delas. Cada serviço ganhou uma entrada no [catálogo](conceitos.md#catalogo-de-servicos) com proprietário, contrato e consumidores. A entrada registra também a classificação de dados, as dependências e um objetivo de nível de serviço (SLO) candidato. A plataforma publicou um modelo declarativo de configuração do *gateway* com rota, autenticação técnica e correlação, além do limite de tráfego e da exportação de telemetria em OTLP. Toda alteração desse modelo passa por revisão em *pull request* antes de chegar ao ambiente de produção.

A capacidade Autorização, que obtém da operadora a permissão para procedimentos com aprovação prévia, recebeu uma política de domínio explícita com testes no próprio repositório. As aprovações necessárias foram mantidas e a autoridade de cada uma passou a constar da lista seguinte.

- A plataforma aprova a compatibilidade e a segurança da borda.
- O responsável pelo serviço aprova a semântica do recurso.
- Os consumidores recebem aviso de toda mudança incompatível do contrato.

Com essa divisão, as decisões de domínio voltaram às equipes responsáveis pelos serviços, que passaram a alterá-las sem abrir solicitação à equipe de *gateway*.

## Sinais adotados depois do diagnóstico {#da-presuncao-a-evidencia}

O incidente mais recorrente era registrado com a descrição “a API está lenta”. O novo painel separou a duração no *gateway*, a duração no serviço e as respostas por classe de código HTTP. Os logs estruturados passaram a registrar o campo `correlation.id`, o serviço e a operação, sem registrar dados do prontuário. Os *traces* registram o percurso de cada chamada entre componentes e passaram a conter o *gateway*, a Autorização e o adaptador externo. O SLO de Autorização foi definido como a proporção de decisões válidas concluídas com sucesso numa janela, com o indicador e o orçamento de erro visíveis no painel. Com a distribuição dos tempos no painel, a média deixou de ocultar a cauda de latência, formada por poucas chamadas muito lentas que bloqueavam o atendimento.

```mermaid
flowchart TB
    subgraph Antes
      A[Gateway central] --> B[Regras clínicas copiadas]
      B --> C[Serviços sem ownership visível]
    end
    subgraph Depois
      P[Políticas comuns declaradas] --> G[Gateway]
      O[Owner do domínio] --> S[Regra clínica no serviço]
      G --> T[Telemetria correlacionada]
      S --> T
    end
```

**Texto alternativo:** comparação entre um gateway que copia regras clínicas e um desenho com política de borda, responsável pelo domínio e telemetria correlacionada.

*Figura 1 — Gateway centralizado antes do diagnóstico e governança com fronteiras depois dele. Fonte: curso.*

**Leitura textual:** antes do diagnóstico, o gateway central guardava cópias das regras clínicas e os serviços não tinham responsável visível. Depois do diagnóstico, as políticas comuns ficam no gateway e a regra clínica fica no serviço do responsável pelo domínio, com a telemetria dos dois correlacionada.

## Decisões avaliadas

A equipe comparou as chaves de contagem do limite de tráfego descritas na tabela.

| Chave do limite | Vantagem | Custo |
| --- | --- | --- |
| Endereço IP | Configuração simples, usada na oficina do módulo | Agrupa numa única cota muitos usuários atrás do mesmo *proxy* |
| Usuário autenticado | Distribuição mais justa da cota entre pessoas | Exige autenticação confiável de cada usuário |
| Aplicação cliente | Cota separada para o portal parceiro e para o atendimento presencial | Exige credencial por aplicação e rotação dessa credencial |

A política inicial adotou uma chave de API por aplicação nas rotas autenticadas e o endereço IP nas entradas anônimas, com as consequências de cada escolha registradas na decisão. A [ODA 08](https://aulas-marco.github.io/odas-arquitetura-software/oda-08/) implementa a chave por aplicação com o *plugin* `key-auth` do Kong e o limite por consumidor, enquanto a oficina usa o limite por endereço IP. A seção [Limite por endereço de origem e limite por consumidor](padroes-e-decisoes.md#limite-por-origem-e-por-consumidor) mostra as duas configurações com a saída de cada uma. A equipe também separou o limite de proteção da cota contratual, que depende do produto contratado e do ciclo de cobrança e por isso não é representada por uma configuração de chamadas por segundo.

Para o [versionamento](conceitos.md#versionamento), o catálogo passou a marcar a versão ativa de cada contrato e a fase de retirada da versão anterior. Uma mudança que remove um campo deixou de ser liberada apenas porque o *gateway* conseguia rotear a chamada. Antes da retirada, a equipe observava o uso da versão anterior, comunicava a data aos consumidores e mantinha uma janela de convivência entre as versões. A telemetria fornece a evidência usada na conversa com os consumidores, enquanto a decisão de remover a versão continua com as equipes responsáveis pelo serviço.

## Aprendizados transferíveis

A governança leve acelera as entregas quando transforma ambiguidades em padrões fáceis de usar, como um modelo de serviço, uma rota declarativa e um teste de *trace* que reduzem trabalho repetido. Ela se torna pesada quando exige aprovação para detalhes sem risco ou quando substitui o responsável pelo domínio. A revisão periódica de cada política registrada no catálogo de serviços responde às perguntas da lista seguinte.

- A política ainda protege contra um risco real?
- Quem é prejudicado por uma recusa indevida?
- O sinal mede a experiência que importa ao consumidor?
- Os logs contêm dados pessoais?
- Quem pode alterar a política e como a mudança é revertida?

O laboratório do módulo demonstra uma cadeia curta em que a decisão, a configuração e a evidência podem ser lidas juntas, o que basta para discutir uma mudança local. Gestão corporativa de identidades, alta disponibilidade do Collector, retenção legal e limite distribuído entre réplicas ficam fora do laboratório.

O [incremento 4 do projeto integrador](../projeto-integrador/incrementos.md#incremento-4-governanca-e-operacao-consistente) pede um registro de decisão arquitetural com as políticas mínimas da borda e a estratégia de evolução de contratos discutidas neste estudo. O mesmo registro inclui a correlação propagada entre a plataforma, a operadora e o laboratório e declara o responsável, a exceção e o prazo de revisão de cada política.
