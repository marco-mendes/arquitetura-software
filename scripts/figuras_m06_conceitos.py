"""Gera os SVGs da página Conceitos do Módulo 6 no estilo da Figura 11.

Uso: python scripts/figuras_m06_conceitos.py (grava em docs/assets/images)
"""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parents[1] / "docs" / "assets" / "images"
TXT = "#16243A"; SUB = "#425466"
CORES = {"violeta": ("#7B86E8", "#5E6AD8"), "azul": ("#3B82F6", "#2563EB"), "azulesc": ("#2F5BE0", "#1D3FBF"),
         "ciano": ("#22A7C9", "#1689AA"), "verde": ("#21A38F", "#168272"), "roxo": ("#9B6BDD", "#7E4FC7")}
FUNDO_CARD = {"violeta": "#EEF0FD", "azul": "#EAF2FE", "azulesc": "#E9EEFC", "ciano": "#E7F5F9", "verde": "#E6F5F2", "roxo": "#F2ECFB"}

def defs():
    g = []
    for nome, (a, b) in CORES.items():
        g.append(f'<linearGradient id="g-{nome}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>')
    return ('<defs>' + "".join(g) + (
            '<filter id="sombra" x="-10%" y="-10%" width="120%" height="140%"><feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#16243A" flood-opacity="0.12"/></filter>'
            '<marker id="seta" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#5B6B82"/></marker>') +
            ('<style>.t{fill:%s;font:700 19px Arial,sans-serif}.s{fill:%s;font:400 14px Arial,sans-serif}.m{fill:%s;font:400 14px \'Courier New\',monospace}.r{fill:#5B6B82;font:italic 400 14px Arial,sans-serif}.lab{font:700 16px Arial,sans-serif}</style></defs>' % (TXT, SUB, TXT)))

W = 'fill="none" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"'
def icone(tipo, x, y):
    c = f'transform="translate({x},{y})"'
    p = {
        "documento": f'<path {W} d="M20 12h18l10 10v30H20z M38 12v10h10 M26 32h16 M26 40h16"/>',
        "bucket": f'<path {W} d="M14 20h36l-5 30H19z"/><ellipse cx="32" cy="20" rx="18" ry="5" {W}/>',
        "fila": f'<rect x="10" y="24" width="12" height="16" rx="3" {W}/><rect x="26" y="24" width="12" height="16" rx="3" {W}/><rect x="42" y="24" width="12" height="16" rx="3" {W}/>',
        "lambda": '<text x="32" y="45" text-anchor="middle" style="fill:#FFFFFF;font:700 34px Arial,sans-serif">λ</text>',
        "banco": f'<ellipse cx="32" cy="18" rx="16" ry="6" {W}/><path {W} d="M16 18v28c0 3.3 7.2 6 16 6s16-2.7 16-6V18 M16 32c0 3.3 7.2 6 16 6s16-2.7 16-6"/>',
        "servidor": f'<rect x="14" y="14" width="36" height="36" rx="4" {W}/><path {W} d="M14 26h36 M14 38h36 M20 20h10 M20 32h10 M20 44h10"/><circle cx="43" cy="20" r="1.8" fill="#FFF"/><circle cx="43" cy="32" r="1.8" fill="#FFF"/><circle cx="43" cy="44" r="1.8" fill="#FFF"/>',
        "cubo": f'<path {W} d="M32 12l18 10v20L32 52 14 42V22z M14 22l18 10 18-10 M32 32v20"/>',
        "monitor": f'<rect x="12" y="14" width="40" height="28" rx="4" {W}/><path {W} d="M26 50h12 M32 42v8"/>',
        "ciclo": f'<path {W} d="M46 26a15 15 0 0 0-27-4 M18 38a15 15 0 0 0 27 4 M19 14v8h8 M45 50v-8h-8"/>',
        "mais": f'<path {W} d="M32 18v28 M18 32h28"/>',
        "menos": f'<path {W} d="M18 32h28"/>',
        "ramo": f'<circle cx="22" cy="16" r="5" {W}/><circle cx="22" cy="48" r="5" {W}/><circle cx="44" cy="24" r="5" {W}/><path {W} d="M22 21v22 M44 29c0 10-22 6-22 14"/>',
        "globo": f'<circle cx="32" cy="32" r="18" {W}/><path {W} d="M14 32h36 M32 14c-8 10-8 26 0 36 M32 14c8 10 8 26 0 36"/>',
    }[tipo]
    return f'<g {c}>{p}</g>'

def card(x, y, w, h, cor, icon, titulo, linhas=(), mono=False):
    s = [f'<g filter="url(#sombra)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{FUNDO_CARD[cor]}" stroke="#D9DEEA"/></g>',
         f'<rect x="{x}" y="{y}" width="84" height="{h}" rx="14" fill="url(#g-{cor})"/>',
         f'<rect x="{x+70}" y="{y}" width="14" height="{h}" fill="url(#g-{cor})"/>',
         icone(icon, x + 10, y + h / 2 - 32)]
    tx = x + 84 + (w - 84) / 2
    n = 1 + len(linhas)
    y0 = y + h / 2 - (n - 1) * 11 + 6
    s.append(f'<text class="t" x="{tx}" y="{y0}" text-anchor="middle">{escape(titulo)}</text>')
    for i, l in enumerate(linhas):
        s.append(f'<text class="{"m" if mono else "s"}" x="{tx}" y="{y0 + 24 * (i + 1)}" text-anchor="middle">{escape(l)}</text>')
    return "".join(s)

def seta(x1, y1, x2, y2, rotulo=None, rx=None, ry=None, anchor="middle", tracejada=False):
    d = ' stroke-dasharray="7 5"' if tracejada else ""
    s = f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#5B6B82" stroke-width="2.5"{d} marker-end="url(#seta)"/>'
    if rotulo:
        s += f'<text class="r" x="{rx if rx is not None else (x1+x2)/2}" y="{ry if ry is not None else (y1+y2)/2 - 10}" text-anchor="{anchor}">{escape(rotulo)}</text>'
    return s

def chave_h(x1, x2, y, cor, rotulo, abaixo=True):
    """Chave horizontal com bico no meio, como as da Figura 11."""
    m = (x1 + x2) / 2; k = 12 if abaixo else -12
    d = f"M{x1},{y} q0,{k} 12,{k} L{m-12},{y+k} q12,0 12,{k} q0,{-k} 12,{-k} L{x2-12},{y+k} q12,0 12,{-k}"
    ty = y + 2 * k + (20 if abaixo else -10)
    return (f'<path d="{d}" fill="none" stroke="{cor}" stroke-width="3" stroke-linecap="round"/>'
            f'<text class="lab" x="{m}" y="{ty}" text-anchor="middle" fill="{cor}">{escape(rotulo)}</text>')

def svg(nome, w, h, titulo, desc, corpo):
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">'
         f'<title id="title">{escape(titulo)}</title><desc id="desc">{escape(desc)}</desc>{defs()}'
         f'<rect width="{w}" height="{h}" fill="#F7F8FB"/>{corpo}</svg>\n')
    (OUT / nome).write_text(s, encoding="utf-8")

# Figura 21: laudo aciona função
cw, ch, gap, y = 250, 104, 70, 90
xs = [40 + i * (cw + gap) for i in range(5)]
c = "".join([
    card(xs[0], y, cw, ch, "violeta", "documento", "Resultados", ["envia o laudo E-101"]),
    card(xs[1], y, cw, ch, "roxo", "bucket", "Bucket S3", ["hospital-laudos"], mono=True),
    card(xs[2], y, cw, ch, "ciano", "fila", "Fila SQS", ["laudos-recebidos"], mono=True),
    card(xs[3], y, cw, ch, "azul", "lambda", "Função", ["registrar_laudo"], mono=True),
    card(xs[4], y, cw, ch, "verde", "banco", "DynamoDB", ["controle-laudos"], mono=True),
])
rot = ["envia o objeto", "aviso de objeto criado", "gatilho do serviço", "grava o laudo"]
for i in range(4):
    c += seta(xs[i] + cw + 4, y + ch / 2, xs[i + 1] - 6, y + ch / 2)
    c += f'<text class="r" x="{xs[i] + cw + gap / 2}" y="{y - 14}" text-anchor="middle">{escape(rot[i])}</text>'
c += chave_h(xs[1], xs[4] + cw, y + ch + 18, "#1E9C8A", "Operado pelo provedor: disco, réplica, atualização e capacidade")
c += chave_h(xs[3], xs[3] + cw, y - 44, "#2D6CDF", "Código da equipe", abaixo=False)
c += chave_h(xs[0], xs[0] + cw, y - 44, "#5E6AD8", "Serviço da equipe", abaixo=False)
svg("m06-funcao-disparada-por-laudo.svg", xs[4] + cw + 40, 300,
    "Um laudo enviado aciona uma função sem chamada direta",
    "Cinco cartões da esquerda para a direita. Resultados envia o laudo E-101 ao bucket S3 hospital-laudos, que publica um aviso de objeto criado na fila SQS laudos-recebidos. O gatilho do serviço de funções entrega o aviso à função registrar_laudo, que grava o laudo na tabela DynamoDB controle-laudos. Uma chave sob bucket, fila, função e tabela indica que o provedor opera disco, réplica, atualização e capacidade. Chaves acima marcam Resultados como serviço da equipe e a função como código da equipe.",
    c)

# Figura 6: região e zonas
W6, H6 = 1100, 640
c = '<rect x="40" y="30" width="1020" height="580" rx="22" fill="#FFFFFF" stroke="#8E5BD3" stroke-width="2.5" stroke-dasharray="10 6"/>'
c += icone("globo", 52, 38).replace('stroke="#FFFFFF"', 'stroke="#7E4FC7"')
c += '<text class="lab" x="124" y="78" fill="#7E4FC7">Região escolhida: latência, residência de dados e contrato</text>'
for zx, nome in ((80, "Zona A"), (580, "Zona B")):
    c += f'<rect x="{zx}" y="110" width="440" height="250" rx="18" fill="#EEF5FE" stroke="#2D6CDF" stroke-width="2"/>'
    c += f'<text class="lab" x="{zx + 24}" y="142" fill="#2D6CDF">{nome}: domínio de falha isolado</text>'
    c += card(zx + 30, 166, 380, 74, "ciano", "servidor", "Nó", ["máquina própria da zona"])
    c += card(zx + 30, 262, 380, 74, "azul", "cubo", "Réplica da API", ["hospital-api"], mono=True)
    c += seta(zx + 220, 240, zx + 220, 260)
c += card(300, 440, 500, 96, "verde", "banco", "Dados", ["replicação e restauração com política própria"])
c += seta(300, 361, 420, 436, tracejada=True) + seta(800, 361, 680, 436, tracejada=True)
c += '<text class="s" x="550" y="580" text-anchor="middle">Duas réplicas em zonas diferentes não tornam os dados resilientes: o banco tem testes próprios.</text>'
svg("m06-regiao-zonas-dados.svg", W6, H6,
    "Réplicas entre domínios de falha e dados com política independente",
    "Uma região, marcada por borda tracejada, é escolhida por latência, residência de dados e contrato. Dentro dela há duas zonas, A e B, cada uma um domínio de falha isolado com um nó próprio e uma réplica da API hospital-api. As duas réplicas se ligam, por linhas tracejadas, a um cartão de dados com replicação e restauração de política própria. A nota final lembra que duas réplicas em zonas diferentes não tornam os dados resilientes.",
    c)

# Figura 17: reconciliação
c = card(40, 60, 360, 110, "violeta", "documento", "Estado desejado", ["declarado em arquivo", "replicas: 3"])
c += card(820, 60, 360, 110, "ciano", "monitor", "Estado atual", ["observado no cluster", "2 Pods em execução"])
c += card(400, 250, 360, 110, "azulesc", "ciclo", "Controlador", ["compara os dois estados", "a cada ciclo"])
c += card(820, 256, 360, 96, "verde", "mais", "Cria réplica", ["quando falta"])
c += card(820, 430, 360, 96, "roxo", "menos", "Remove réplica", ["quando sobra"])
c += seta(220, 172, 470, 246, "lê", 330, 222, "end")
c += seta(900, 172, 700, 246, "lê", 820, 222, "start")
c += seta(762, 304, 814, 304)
c += '<path d="M762 340 C 790 340, 790 478, 814 478" fill="none" stroke="#5B6B82" stroke-width="2.5" marker-end="url(#seta)"/>'
c += seta(1000, 254, 1000, 176)
c += '<path d="M1182 478 C 1270 478, 1270 115, 1188 115" fill="none" stroke="#5B6B82" stroke-width="2.5" marker-end="url(#seta)"/>'
c += '<text class="r" x="1262" y="300">altera o</text><text class="r" x="1262" y="318">estado</text><text class="r" x="1262" y="336">atual</text>'
c += '<text class="r" x="1012" y="220">altera o estado atual</text>'
c += '<text class="s" x="40" y="440">Nenhuma seta volta ao estado desejado:</text><text class="s" x="40" y="462">o controlador nunca altera a intenção declarada.</text>'
svg("m06-reconciliacao.svg", 1330, 570,
    "O laço de reconciliação que sustenta a orquestração",
    "O estado desejado, declarado em arquivo com replicas igual a 3, e o estado atual, observado no cluster com 2 Pods em execução, são lidos por um controlador que compara os dois a cada ciclo. Quando falta réplica, o controlador cria uma. Quando sobra, remove uma. As duas ações alteram o estado atual, que volta a ser lido no ciclo seguinte. Nenhuma seta volta ao estado desejado, porque o controlador nunca altera a intenção declarada.",
    c)
print("ok")

# Figura 22: entrega contínua de contêineres
cw, ch = 290, 112
top, bot = 100, 360
xs = [40, 376, 712, 1048]
c = card(xs[0], top, cw, ch, "violeta", "ramo", "Commit", ["código e Dockerfile"])
c += card(xs[1], top, cw, ch, "azul", "ciclo", "Esteira de CI", ["testes e compilação", "da imagem"])
c += card(xs[2], top, cw, ch, "roxo", "servidor", "Registro de imagens", ["hospital-api@sha256:…"], mono=True)
c += card(xs[3], top, cw, ch, "violeta", "documento", "Repositório", ["deployment.yaml", "com o novo digest"])
c += card(xs[3], bot, cw, ch, "azulesc", "ciclo", "Sincronização", ["agente compara", "e aplica"])
c += card(xs[2], bot, cw, ch, "ciano", "cubo", "Cluster", ["rollout gradual", "com readiness"])
c += card(xs[1], bot, cw, ch, "verde", "monitor", "Verificação", ["rollout status e SLO"])
for i in range(3):
    c += seta(xs[i] + cw + 4, top + ch / 2, xs[i + 1] - 6, top + ch / 2)
c += seta(xs[3] + cw / 2, top + ch + 4, xs[3] + cw / 2, bot - 6, "atualiza o manifesto", xs[3] + cw / 2 + 12, (top + ch + bot) / 2 + 5, "start")
c += seta(xs[3] - 4, bot + ch / 2, xs[2] + cw + 6, bot + ch / 2)
c += seta(xs[2] - 4, bot + ch / 2, xs[1] + cw + 6, bot + ch / 2)
c += f'<text class="r" x="{xs[2] + cw / 2 + 168}" y="{top + ch + 30}" text-anchor="middle">a esteira publica a imagem</text>'
c += f'<text class="r" x="{xs[2] + cw / 2 + 168}" y="{top + ch + 48}" text-anchor="middle">uma vez, identificada por digest</text>'
c += (f'<path d="M{xs[1] + cw / 2},{bot + ch + 4} L{xs[1] + cw / 2},{bot + ch + 50} L{xs[3] + cw + 24},{bot + ch + 50} '
      f'L{xs[3] + cw + 24},{top + ch / 2} L{xs[3] + cw + 8},{top + ch / 2}" fill="none" stroke="#B3261E" stroke-width="2.5" stroke-dasharray="8 6" marker-end="url(#seta)"/>')
c += f'<text class="r" x="{(xs[1] + xs[3] + cw) / 2 + 60}" y="{bot + ch + 72}" text-anchor="middle" style="fill:#B3261E">rollback: reverter o commit do manifesto para o digest anterior</text>'
c += chave_h(xs[0], xs[2] + cw, top - 18, "#2D6CDF", "Integração contínua: cada mudança vira um artefato testado", abaixo=False)
c += '<text class="lab" x="60" y="395" fill="#1E9C8A">Entrega contínua:</text><text class="s" x="60" y="420">o estado desejado vive no</text><text class="s" x="60" y="442">repositório e o cluster</text><text class="s" x="60" y="464">persegue esse estado</text>'
svg("m06-entrega-continua-conteineres.svg", 1400, 580,
    "Entrega contínua de contêineres do commit ao cluster",
    "Na fileira de cima, um commit com código e Dockerfile dispara a esteira de CI, que testa e compila a imagem e a publica uma vez no registro de imagens, identificada por digest. O repositório de manifestos recebe o deployment.yaml com o novo digest. Na fileira de baixo, da direita para a esquerda, o agente de sincronização compara e aplica o manifesto, o cluster faz o rollout gradual com readiness e a verificação confere o rollout e o SLO. Uma seta vermelha tracejada volta da verificação ao repositório: o rollback reverte o commit do manifesto para o digest anterior. Uma chave sobre as três primeiras etapas marca a integração contínua, e uma nota à esquerda explica que na entrega contínua o estado desejado vive no repositório e o cluster persegue esse estado.",
    c)
