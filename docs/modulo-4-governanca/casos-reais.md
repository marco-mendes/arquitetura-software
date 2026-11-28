# Knight Capital e a implantação incompleta de 2012

Em 1º de agosto de 2012, a bolsa de Nova York abriu às 9h30. Quarenta e cinco minutos depois, a Knight Capital Americas tinha comprado e vendido 397 milhões de ações que nenhum cliente havia pedido, acumulado uma posição não intencional de bilhões de dólares e perdido mais de **460 milhões** de dólares. A empresa respondia por cerca de 10% do volume negociado em ações listadas nos Estados Unidos e foi vendida meses depois.

A causa foi uma implantação manual em oito servidores na qual um técnico deixou de atualizar um deles. O incidente não envolveu ataque, falha de *hardware* nem algoritmo mal calibrado.

O relato a seguir vem da ordem administrativa que a SEC, a comissão de valores mobiliários dos Estados Unidos, publicou em 16 de outubro de 2013. Por ser um documento regulatório, a ordem traz o detalhe técnico apurado e as datas confirmadas, o que é raro entre as fontes públicas sobre incidentes de software.

## Funcionalidade Power Peg desativada em 2003 {#2003-o-codigo-que-parou-de-ser-usado-e-continuou-la}

A Knight operava um roteador automático de ordens chamado SMARS. O SMARS recebe as ordens grandes de clientes, que o documento da SEC chama de *parent orders*. Cada ordem grande é dividida em ordens filhas, chamadas de *child orders*, que são enviadas a diferentes centros de negociação conforme a liquidez disponível.

Dentro do SMARS existia uma funcionalidade chamada **Power Peg**, que a Knight deixou de usar em 2003 sem remover o código. A SEC registra o fato na frase *"Despite the lack of use, the Power Peg functionality remained present and callable at the time of the RLP deployment."* O código permaneceu presente e chamável por nove anos, de 2003 a 2012.

## Mudança da contagem acumulada em 2005 {#2005-a-bomba-e-armada}

O Power Peg tinha uma trava de segurança formada por uma função de quantidade acumulada, que contava quantas ações da ordem original já tinham sido negociadas pelas ordens filhas executadas. A função interrompia o envio de novas ordens filhas quando a ordem original estava completa.

Em 2005, a Knight moveu essa contagem para um trecho anterior do processamento do SMARS. A ordem da SEC registra o fato central do caso na frase *"Knight did not retest the Power Peg code after moving the cumulative quantity function to determine whether Power Peg would still function correctly if called."*

Depois da mudança de 2005, o código desativado ficou sem a trava de contagem. O teste não foi refeito porque a empresa não pretendia acionar o Power Peg de novo. A partir de então, o Power Peg acionado enviaria ordens filhas indefinidamente, sem reconhecer que a ordem original já tinha sido preenchida. Esse defeito latente permaneceu no código por sete anos, até a implantação de 2012.

## Reaproveitamento da *flag* em julho de 2012 {#julho-de-2012-a-flag-e-reaproveitada}

A bolsa de Nova York lançaria em 1º de agosto de 2012 o Retail Liquidity Program, chamado de RLP no documento da SEC. Para participar do programa, a Knight escreveu código novo no SMARS.

O código novo foi escrito para ocupar o lugar do código não usado do Power Peg e **reaproveitou a mesma *flag*** que antigamente ativava o Power Peg, isto é, o mesmo sinalizador de configuração. A intenção era apagar o Power Peg, de modo que a *flag* ligada passasse a acionar a funcionalidade nova.

A partir de 27 de julho o código foi implantado em etapas em alguns servidores por dia. A ordem da SEC descreve no trecho seguinte o que ocorreu durante essa implantação.

> *"During the deployment of the new code, however, one of Knight's technicians did not copy the new code to one of the eight SMARS computer servers. Knight did not have a second technician review this deployment and no one at Knight realized that the Power Peg code had not been removed from the eighth server, nor the new RLP code added."*

A ordem acrescenta que a Knight não tinha procedimento escrito que exigisse a revisão da implantação por um segundo técnico. Sete servidores receberam o código novo. O oitavo servidor manteve o código de 2003 sem a trava de contagem, com uma *flag* que passaria a ser ligada por ordens de clientes reais.

## Mensagens de erro a partir das 8h01 {#8h01-o-sistema-avisa-97-vezes}

Antes da abertura do mercado, ordens destinadas ao pré-mercado passaram pelo SMARS. A partir das 8h01, um sistema interno começou a gerar mensagens automáticas de erro chamadas *BNET rejects*, que citavam o SMARS e traziam a descrição **"Power Peg disabled"**. O sistema enviou **97 dessas mensagens** a um grupo de funcionários antes das 9h30.

A ordem da SEC explica a falta de reação às mensagens na frase *"Knight did not design these types of messages to be system alerts, and Knight personnel generally did not review them when they were received."* A ordem registra também que as mensagens chegavam em tempo real, que foram causadas pela falha de implantação e que ofereciam uma oportunidade de identificar e corrigir o problema antes da abertura.

Os 97 avisos traziam o nome do subsistema e o nome exato da funcionalidade defeituosa. Eles chegaram com noventa minutos de antecedência a um grupo de funcionários que em geral não lia esse tipo de mensagem.

## Abertura do mercado às 9h30 {#9h30-quarenta-e-cinco-minutos}

O mercado abriu às 9h30 e as ordens de clientes chegaram ao SMARS com a *flag* ligada. Os sete servidores corretos processaram as ordens normalmente, enquanto o oitavo servidor acionou o Power Peg.

Como a função de quantidade acumulada tinha sido movida em 2005, esse servidor passou a enviar ordens filhas em sequência rápida para cada ordem que entrava, sem considerar quantas execuções já tinham voltado. A informação de que as ordens já estavam preenchidas existia em outra parte do sistema e não chegava ao SMARS.

Nos números da SEC, **212** ordens de clientes geraram milhões de ordens filhas, que produziram **4 milhões de execuções em 154 ações** e mais de **397 milhões de ações** negociadas em aproximadamente **45 minutos**. A Knight terminou com posição comprada de cerca de 3,5 bilhões de dólares em 80 ações e posição vendida de cerca de 3,15 bilhões de dólares em 74 ações.

Em 75 daquelas ações, as execuções da Knight passaram de 20% do volume e moveram o preço em mais de 5%. Em 37 delas, o preço variou mais de 10% e a Knight respondeu por mais da metade do volume negociado.

## Reversão que ampliou o incidente {#o-erro-que-piorou-tudo}

A Knight não tinha procedimento de resposta a incidente. Nas palavras da SEC, *"Knight did not have supervisory procedures to guide its relevant personnel when significant issues developed."* A empresa deixou a equipe de tecnologia diagnosticar o problema com o sistema em produção, enquanto ele continuava a negociar no mercado.

Numa das tentativas de correção, a equipe **desinstalou o código novo dos sete servidores onde ele havia sido implantado corretamente**.

> *"This action worsened the problem, causing additional incoming parent orders to activate the Power Peg code that was present on those servers, similar to what had already occurred on the eighth server."*

A equipe partiu da hipótese de que o problema, surgido depois da implantação, seria resolvido pela reversão da implantação. A hipótese estava errada porque o defeito estava no código antigo que o novo deveria ter substituído, de modo que a reversão estendeu o defeito de um servidor para os oito.

## Controles existentes sem interrupção automática {#os-controles-que-existiam-e-nao-pararam-nada}

A ordem da SEC cataloga os controles que a Knight possuía. Havia controles de entrada de ordem errônea na interface do cliente, no sistema de gestão de ordens e no sistema de execução interna. Nenhum deles ficava no SMARS, que era o último elo antes do mercado. Também não havia comparação entre o que entrava no SMARS e o que saía dele, nem procedimento para interromper o SMARS diante de comportamento aberrante do próprio sistema.

Existia um limite de posição de 2 milhões de dólares numa conta interna, a chamada Conta 33, onde as posições foram se acumulando. O limite não acionava nenhum controle automático capaz de impedir novas ordens.

A principal ferramenta de monitoração de risco era o **PMON**, descrito pela SEC como sistema de monitoração pós-execução. O PMON mostrava as posições depois de feitas e não gerava alerta automático. A tela não exibia os limites, de modo que o operador precisava saber de cor o limite aplicável a cada conta. Em eventos de alto volume como o de 1º de agosto, o sistema ficava lento e produzia relatórios imprecisos.

Nos três casos, o controle existia como artefato e nenhum deles acionava automaticamente a interrupção do sistema.

## Conclusão da SEC e penalidade {#o-desfecho-formal}

A SEC concluiu que a Knight violou a Regra 15c3-5 do Exchange Act, chamada de regra de acesso ao mercado e em vigor desde julho de 2011. Entre as violações listadas, a citada a seguir trata da governança de tecnologia, que é o tema deste módulo.

> *"Knight did not have technology governance controls and supervisory procedures sufficient to ensure the orderly deployment of new code or to prevent the activation of code no longer intended for use in Knight's current operations but left on its servers that were accessing the market."*

A empresa foi censurada e pagou penalidade civil de 12 milhões de dólares, valor inferior a 3% dos 460 milhões perdidos em 45 minutos. A certificação anual do executivo-chefe para 2012 foi considerada defeituosa porque não atestava a conformidade exigida pela regra.

## Questões para discussão

As questões leem o caso com a lente do arquiteto e pedem a recuperação dos fatos, a explicação dos mecanismos e a comparação das escolhas descritas no próprio caso.

**1.** Reconstrua a cronologia do caso nos marcos de 2003 e 2005 e nos marcos de julho de 2012 e de 1º de agosto de 2012, com o fato ocorrido em cada marco.

**2.** Explique por que a mudança da função de quantidade acumulada em 2005 tornou o Power Peg um defeito latente e por que essa mudança pareceu inofensiva na época.

**3.** Explique a diferença entre notificação e alerta demonstrada pelas 97 mensagens que nomeavam o subsistema e o defeito e chegaram noventa minutos antes da abertura do mercado.

**4.** Explique o raciocínio que levou a equipe a reverter o código novo nos sete servidores corretos e identifique a suposição errada que fez essa reversão ampliar o incidente de um servidor para oito.

**5.** Compare os controles de entrada de ordem errônea, o limite de posição da Conta 33 e o PMON quanto ao que cada controle observava e ao que cada um era capaz de interromper.

## Fontes

- U.S. Securities and Exchange Commission, [In the Matter of Knight Capital Americas LLC, Release No. 34-70694, Administrative Proceeding File No. 3-15570](https://www.sec.gov/litigation/admin/2013/34-70694.pdf), 16 de outubro de 2013 — fonte primária da cronologia, das citações e dos números deste caso.
- SEC, [Rule 15c3-5: Risk Management Controls for Brokers or Dealers with Market Access](https://www.sec.gov/rules/final/2010/34-63241.pdf) — regra que a Knight violou, útil para ver como um regulador descreve controles de risco em sistemas automatizados.
- NYSE, [Release No. 34-67347](https://www.sec.gov/rules/sro/nyse/2012/34-67347.pdf) — aprovação do Retail Liquidity Program, o programa cuja data de início determinou o prazo da implantação.
