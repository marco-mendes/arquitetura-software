# Contexto de comércio eletrônico

Este contexto descreve a Loja Aurora, uma varejista fictícia que vende pela internet. Ele é a base de todas as entregas do projeto integrador. Quando um detalhe de negócio não estiver definido aqui, registre a suposição adotada no README da entrega e siga em frente.

## Situação atual

A Loja Aurora vende utilidades domésticas e pequenos eletrônicos pela internet há oito anos. O site, o aplicativo móvel e um marketplace parceiro usam a mesma aplicação web com um único banco de dados relacional implantada em duas máquinas virtuais alugadas. O catálogo tem 40 mil itens e a loja recebe em média 3 mil pedidos por dia. No último dia de Black Friday a loja recebeu 28 mil pedidos com um pico de 120 pedidos por minuto.

A diretoria aprovou a reconstrução do backend em etapas e sem interromper as vendas, depois dos seis incidentes do último ano listados abaixo. A equipe de tecnologia tem três times de cinco pessoas e nenhum time dedicado a infraestrutura.

- Na Black Friday, a página de produto ficou lenta porque a busca, o carrinho e o fechamento de pedido disputam o mesmo banco de dados.
- Clientes que clicaram duas vezes em "Finalizar compra" receberam dois pedidos e duas autorizações de pagamento.
- O site exibiu como disponíveis itens que já estavam vendidos, o que levou ao cancelamento de 312 pedidos por falta de produto.
- O fechamento de pedido parou durante os 40 minutos em que a transportadora ficou fora do ar, porque a cotação de frete é chamada durante a compra.
- A versão antiga do aplicativo móvel deixou de exibir pedidos quando um campo da resposta mudou de nome.
- A equipe levou dois dias para descobrir em qual sistema um pedido havia falhado, porque os registros de cada sistema não têm um identificador comum.

## Atores e sistemas externos

| Ator ou sistema | Papel no caso |
| --- | --- |
| Cliente | Navega no catálogo, monta o carrinho, fecha o pedido e acompanha a entrega pelo site ou pelo aplicativo |
| Atendimento | Consulta pedidos, cancela, solicita devolução e responde ao cliente |
| Operação logística | Separa e embala os pedidos no centro de distribuição, usando coletores de código de barras ligados à rede |
| Financeiro | Concilia pagamentos, estornos e notas fiscais |
| Marketplace parceiro | Publica os produtos da Loja Aurora e envia pedidos feitos no site dele |
| Provedor de pagamento | Sistema externo que autoriza, captura e estorna pagamentos e avisa mudanças de situação por *webhook* |
| Transportadora | Sistema externo que cota o frete, recebe a solicitação de coleta e informa o rastreio |
| Emissor de nota fiscal | Sistema externo que emite a nota fiscal eletrônica de cada pedido faturado |
| Equipe de plataforma | Opera a infraestrutura, observa falhas e evolui serviços e contratos |

## Capacidades em escopo

- **Catálogo:** manter produtos, preços, imagens e a busca da vitrine.
- **Carrinho:** guardar os itens escolhidos pelo cliente até o fechamento do pedido.
- **Pedidos:** criar, consultar, cancelar e acompanhar a situação de um pedido.
- **Pagamentos:** solicitar autorização, captura e estorno ao provedor de pagamento.
- **Estoque:** controlar a quantidade disponível, reservar itens de um pedido e liberar a reserva.
- **Entrega:** cotar frete, solicitar coleta e receber o rastreio da transportadora.
- **Nota fiscal:** solicitar a emissão da nota fiscal do pedido faturado.
- **Notificações:** avisar o cliente por e-mail e pelo aplicativo sobre mudanças no pedido.

Ficam fora do escopo a recomendação personalizada de produtos, as campanhas de marketing, a contabilidade e a construção de um sistema próprio de pagamento ou de antifraude.

## Jornada de referência

1. O cliente busca um produto no catálogo e o adiciona ao carrinho.
2. No fechamento, a plataforma cota o frete com a transportadora.
3. A plataforma reserva os itens no estoque e pede a autorização do pagamento ao provedor.
4. Com o pagamento autorizado, o pedido é confirmado e o cliente é avisado.
5. A operação logística separa os itens, a plataforma solicita a nota fiscal e a coleta.
6. A transportadora informa o rastreio e a plataforma avisa o cliente a cada mudança.
7. Se o pagamento for recusado ou o cliente cancelar, a reserva de estoque é liberada e o pagamento autorizado é estornado.

A jornada descreve o que acontece com o pedido e deixa a arquitetura em aberto. Respostas lentas, sistemas externos fora do ar, mensagens repetidas e dados divergentes entre sistemas fazem parte do problema que a arquitetura precisa tratar.

## Restrições arquiteturais

- **Disponibilidade no pico:** a vitrine e o fechamento de pedido precisam atender a 120 pedidos por minuto na Black Friday. A falha de um sistema externo não pode derrubar capacidades que não dependem dele.
- **Consistência do estoque:** um item vendido não pode aparecer como disponível por mais de alguns segundos. A plataforma também não pode confirmar dois pedidos para a última unidade.
- **Efeito único:** repetir uma requisição ou receber a mesma mensagem duas vezes não pode gerar dois pedidos, duas autorizações de pagamento nem duas notas fiscais.
- **Interoperabilidade:** os contratos preservam o significado quando o provedor de pagamento, a transportadora e o marketplace usam modelos diferentes dos da Loja Aurora.
- **Privacidade:** os dados pessoais do cliente seguem a LGPD. Os dados do meio de pagamento ficam somente no provedor de pagamento.
- **Rastreabilidade:** cada pedido pode ser acompanhado de ponta a ponta por um identificador de correlação.
- **Evolução:** contratos mudam sem quebrar versões antigas do aplicativo móvel nem o marketplace parceiro.
- **Custo e equipe:** a solução precisa ser operada por três times sem equipe dedicada de infraestrutura, com custo mensal previsível fora dos picos.

Transforme essas restrições em cenários mensuráveis com a página de [atributos de qualidade](../referencia/atributos-de-qualidade.md) e registre as decisões com o [template de ADR](../referencia/template-adr.md).
