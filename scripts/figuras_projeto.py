"""Figuras do projeto integrador em SVG, no estilo das figuras do Módulo 6.

Uso: python scripts/figuras_projeto.py  (grava os SVGs em docs/assets/images)
"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from figuras_svg import Figura  # noqa: E402

DESTINO = Path(__file__).resolve().parents[1] / "docs" / "assets" / "images"
FIGURAS: dict[str, Figura] = {}


def figura(nome, *args):
    f = Figura(*args)
    FIGURAS[nome] = f
    return f


# Conteúdo do repositório
f = figura("pi-conteudo-do-repositorio", 900, 720, "Conteúdo do repositório do trabalho final",
           "À esquerda, o documento de arquitetura na pasta docs tem sete partes em sequência, do contexto e qualidade até nuvem e "
           "implantação, cada uma ligada a um módulo da disciplina. À direita, a pasta adr guarda seis registros de decisão, um para "
           "cada parte de 2 a 7, e a pasta poc guarda três provas de conceito: a API de Pedidos, o fechamento de pedido e a implantação.")
f.fronteira(20, 20, 470, 680, "azul", "docs/  documento de arquitetura", fundo="#F2F6FE")
partes = [("1 · Contexto e qualidade", "Módulo 1"), ("2 · Estilo e estrutura", "Módulo 1"),
          ("3 · APIs e integrações", "Módulo 2"), ("4 · Serviços e dados", "Módulo 3"),
          ("5 · Governança", "Módulo 4"), ("6 · Eventos", "Módulo 5"), ("7 · Nuvem e implantação", "Módulo 6")]
for i, (titulo, modulo) in enumerate(partes):
    f.cartao(45, 62 + i * 90, 420, 76, "azul", "documento", titulo, [modulo])
f.fronteira(530, 20, 350, 190, "roxo", "adr/  registros de decisão", fundo="#F8F4FD")
f.cartao(555, 70, 300, 110, "roxo", "documento", "ADR-001 a 006", ["um por parte, de 2 a 7", "cita o caso real do módulo"])
f.fronteira(530, 240, 350, 460, "verde", "poc/  provas de conceito", fundo="#F1FAF8")
pocs = [("POC 1", "API de Pedidos"), ("POC 2", "fechamento de pedido"), ("POC 3", "implantação")]
for i, (titulo, linha) in enumerate(pocs):
    f.cartao(555, 290 + i * 135, 300, 110, "verde", "codigo", titulo, [linha, "código e evidencia.md"])

# Contexto da Loja Aurora
f = figura("pi-contexto-loja-aurora", 900, 560, "Contexto da Loja Aurora",
           "No centro está o backend da Loja Aurora, que será redesenhado no trabalho. À esquerda, quatro pessoas e canais usam o backend: "
           "o cliente pelo site e pelo aplicativo, o atendimento, a operação logística com coletores no centro de distribuição e o "
           "marketplace parceiro. À direita, o backend depende de três sistemas externos: o provedor de pagamento, a transportadora, "
           "que cota frete e informa rastreio, e o emissor de nota fiscal.")
f.fronteira(10, 10, 280, 540, "violeta", "Pessoas e canais")
f.fronteira(610, 10, 280, 540, "cinza", "Sistemas externos")
for i, (titulo, linha, icone) in enumerate([("Cliente", "site e aplicativo", "monitor"), ("Atendimento", "pedidos e devoluções", "monitor"),
                                             ("Logística", "coletores no CD", "cubo"), ("Marketplace", "parceiro de vendas", "topico")]):
    f.cartao(25, 55 + i * 122, 250, 96, "violeta", icone, titulo, [linha])
for i, (titulo, linha, icone) in enumerate([("Pagamento", "provedor externo", "nuvem"), ("Transportadora", "frete e rastreio", "nuvem"),
                                             ("Nota fiscal", "emissor externo", "documento")]):
    f.cartao(625, 85 + i * 150, 250, 96, "cinza", icone, titulo, [linha])
f.cartao(330, 220, 240, 120, "azulesc", "servidor", "Loja Aurora", ["backend que você", "vai redesenhar"])
for i in range(4):
    f.seta(279, 103 + i * 122, 326, 255 + i * 18)
for i in range(3):
    f.seta(574, 262 + i * 18, 621, 133 + i * 150)

# Fechamento de pedido e as três POCs
f = figura("pi-fechamento-de-pedido-e-pocs", 900, 870, "Fechamento de pedido e as três provas de conceito",
           "De cima para baixo, o cliente envia o pedido ao gateway, que repassa à API de Pedidos. Gateway e API formam a POC 1. "
           "A API inicia a SAGA do pedido, que reserva o estoque à esquerda e pede a autorização do pagamento à direita. Com o pagamento "
           "autorizado, a SAGA publica o evento PedidoConfirmado no tópico, lido pelos consumidores de nota fiscal e de notificações. "
           "SAGA, tópico e consumidores formam a POC 2. Uma moldura externa marca a POC 3, que implanta a solução em contêiner ou função.")
f.fronteira(10, 140, 880, 715, "cinza", "POC 3 · implantação", fundo="#FAFBFC")
f.fronteira(290, 150, 320, 255, "azul", "POC 1", fundo="#F2F6FE")
f.fronteira(25, 420, 850, 420, "verde", "POC 2", fundo="#F1FAF8")
f.cartao(330, 20, 240, 90, "violeta", "monitor", "Cliente", ["site ou aplicativo"])
f.cartao(330, 180, 240, 84, "azul", "chave", "Gateway", ["credencial e limite"])
f.cartao(330, 296, 240, 84, "azul", "servidor", "Pedidos", ["API em camadas"])
f.cartao(335, 465, 230, 90, "verde", "ciclo", "SAGA", ["do pedido"])
f.cartao(45, 465, 230, 90, "verde", "banco", "Estoque", ["reserva e libera"])
f.cartao(625, 465, 230, 90, "cinza", "nuvem", "Pagamento", ["autoriza e estorna"])
f.cartao(310, 600, 280, 90, "verde", "topico", "Tópico", ["PedidoConfirmado"])
f.cartao(100, 735, 260, 90, "verde", "documento", "Nota fiscal", ["consumidor idempotente"])
f.cartao(540, 735, 260, 90, "verde", "monitor", "Notificações", ["consumidor"])
f.seta(450, 114, 450, 176)
f.seta(450, 268, 450, 292)
f.seta(450, 384, 450, 461)
f.seta(331, 510, 279, 510)
f.seta(569, 510, 621, 510)
f.seta(450, 559, 450, 596)
f.seta(400, 694, 240, 731)
f.seta(500, 694, 660, 731)

# Passos no GitHub
f = figura("pi-passos-no-github", 900, 360, "Passos no GitHub do repositório vazio ao envio",
           "Na primeira linha, da esquerda para a direita: criar o repositório público, gravar a estrutura inicial no primeiro commit e "
           "gravar um commit para cada artefato. Na segunda linha: concluir as POCs com código e evidência, criar a tag entrega-final "
           "e enviar o endereço do repositório no ambiente virtual.")
passos = [("Repositório", ["público no GitHub"], "nuvem"), ("Estrutura", ["primeiro commit"], "documento"),
          ("Artefatos", ["um commit cada"], "documento"), ("POCs", ["código e evidência"], "codigo"),
          ("Tag final", ["entrega-final"], "chave"), ("Envio", ["link no ambiente virtual"], "monitor")]
for i, (titulo, linhas, icone) in enumerate(passos):
    x = 20 + (i % 3) * 300
    y = 30 if i < 3 else 220
    f.cartao(x, y, 260, 100, "azul" if i < 3 else "verde", icone, titulo, linhas)
f.seta(284, 80, 316, 80)
f.seta(584, 80, 616, 80)
f.caminho("M750 134 L750 175 L150 175 L150 216")
f.seta(284, 270, 316, 270)
f.seta(584, 270, 616, 270)

if __name__ == "__main__":
    for nome, fig in FIGURAS.items():
        (DESTINO / f"{nome}.svg").write_text(fig.svg(), encoding="utf-8")
    print(f"{len(FIGURAS)} figuras gravadas em {DESTINO}")
