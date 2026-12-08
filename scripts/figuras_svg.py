"""Desenho de figuras de arquitetura em SVG para as ODAs.

O estilo segue as figuras do material oficial: cartões claros com ícone colorido à esquerda,
texto azul-escuro, chaves e fronteiras tracejadas para agrupar. Cada figura é um roteiro
Python em scripts/figuras_m06.py ou odas/<oda>/figuras/<nome>.py que usa esta biblioteca e grava <nome>.svg ao lado.
O teste tests/test_figuras.py confere que o SVG publicado é o que o roteiro gera.
"""

from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

TEXTO = "#16243A"
SUBTEXTO = "#425466"
LINHA = "#5B6B82"
CORES = {
    "violeta": ("#7B86E8", "#5E6AD8", "#EEF0FD"), "azul": ("#3B82F6", "#2563EB", "#EAF2FE"),
    "azulesc": ("#2F5BE0", "#1D3FBF", "#E9EEFC"), "ciano": ("#22A7C9", "#1689AA", "#E7F5F9"),
    "verde": ("#21A38F", "#168272", "#E6F5F2"), "roxo": ("#9B6BDD", "#7E4FC7", "#F2ECFB"),
    "cinza": ("#8A97AB", "#6B7890", "#EEF1F5"),
}
DESTAQUE = {"violeta": "#5E6AD8", "azul": "#2D6CDF", "verde": "#1E9C8A", "roxo": "#7E4FC7",
            "ciano": "#1689AA", "vermelho": "#B3261E", "cinza": "#6B7890"}

_T = 'fill="none" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"'
ICONES = {
    "documento": f'<path {_T} d="M20 12h18l10 10v30H20z M38 12v10h10 M26 32h16 M26 40h16"/>',
    "bucket": f'<path {_T} d="M14 20h36l-5 30H19z"/><ellipse cx="32" cy="20" rx="18" ry="5" {_T}/>',
    "fila": f'<rect x="10" y="24" width="12" height="16" rx="3" {_T}/><rect x="26" y="24" width="12" height="16" rx="3" {_T}/><rect x="42" y="24" width="12" height="16" rx="3" {_T}/>',
    "lambda": '<text x="32" y="45" text-anchor="middle" style="fill:#FFFFFF;font:700 34px Arial,sans-serif">λ</text>',
    "banco": f'<ellipse cx="32" cy="18" rx="16" ry="6" {_T}/><path {_T} d="M16 18v28c0 3.3 7.2 6 16 6s16-2.7 16-6V18 M16 32c0 3.3 7.2 6 16 6s16-2.7 16-6"/>',
    "servidor": f'<rect x="14" y="14" width="36" height="36" rx="4" {_T}/><path {_T} d="M14 26h36 M14 38h36 M20 20h10 M20 32h10 M20 44h10"/>',
    "cubo": f'<path {_T} d="M32 12l18 10v20L32 52 14 42V22z M14 22l18 10 18-10 M32 32v20"/>',
    "monitor": f'<rect x="12" y="14" width="40" height="28" rx="4" {_T}/><path {_T} d="M26 50h12 M32 42v8"/>',
    "ciclo": f'<path {_T} d="M46 26a15 15 0 0 0-27-4 M18 38a15 15 0 0 0 27 4 M19 14v8h8 M45 50v-8h-8"/>',
    "chave": f'<circle cx="24" cy="32" r="9" {_T}/><path {_T} d="M33 32h20 M46 32v7 M52 32v5"/>',
    "engrenagem": f'<circle cx="32" cy="32" r="8" {_T}/><path {_T} d="M32 12v8 M32 44v8 M12 32h8 M44 32h8 M18 18l6 6 M40 40l6 6 M46 18l-6 6 M24 40l-6 6"/>',
    "codigo": f'<rect x="10" y="14" width="44" height="36" rx="4" {_T}/><path {_T} d="M10 22h44 M26 30l-6 6 6 6 M38 30l6 6-6 6"/>',
    "topico": f'<circle cx="18" cy="32" r="6" {_T}/><circle cx="46" cy="18" r="6" {_T}/><circle cx="46" cy="46" r="6" {_T}/><path {_T} d="M24 30l16-9 M24 34l16 9"/>',
    "nuvem": f'<path {_T} d="M20 46h26a10 10 0 0 0 0-20 14 14 0 0 0-27-2 11 11 0 0 0 1 22z"/>',
}


class Figura:
    def __init__(self, largura: int, altura: int, titulo: str, descricao: str):
        self.largura, self.altura = largura, altura
        self.titulo, self.descricao = titulo, descricao
        self.partes: list[str] = []

    def _defs(self) -> str:
        grad = "".join(
            f'<linearGradient id="g-{n}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'
            for n, (a, b, _) in CORES.items())
        return ('<defs>' + grad +
                '<filter id="sombra" x="-10%" y="-10%" width="120%" height="140%"><feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#16243A" flood-opacity="0.12"/></filter>'
                f'<marker id="seta" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{LINHA}"/></marker>'
                f'<style>.t{{fill:{TEXTO};font:700 19px Arial,sans-serif}}.s{{fill:{SUBTEXTO};font:400 14px Arial,sans-serif}}'
                f".m{{fill:{TEXTO};font:400 14px 'Courier New',monospace}}.r{{fill:{LINHA};font:italic 400 14px Arial,sans-serif}}"
                '.lab{font:700 16px Arial,sans-serif}</style></defs>')

    def cartao(self, x, y, w, h, cor, icone, titulo, linhas=(), mono=False):
        a = CORES[cor][2]
        self.partes += [
            f'<g filter="url(#sombra)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{a}" stroke="#D9DEEA"/></g>',
            f'<rect x="{x}" y="{y}" width="84" height="{h}" rx="14" fill="url(#g-{cor})"/>',
            f'<rect x="{x + 70}" y="{y}" width="14" height="{h}" fill="url(#g-{cor})"/>',
            f'<g transform="translate({x + 10},{y + h / 2 - 32})">{ICONES[icone]}</g>']
        tx = x + 84 + (w - 84) / 2
        y0 = y + h / 2 - len(linhas) * 11 + 6
        self.partes.append(f'<text class="t" x="{tx}" y="{y0}" text-anchor="middle">{escape(titulo)}</text>')
        for i, l in enumerate(linhas):
            self.partes.append(f'<text class="{"m" if mono else "s"}" x="{tx}" y="{y0 + 24 * (i + 1)}" text-anchor="middle">{escape(l)}</text>')

    def fronteira(self, x, y, w, h, cor, rotulo, tracejada=True, fundo="#FFFFFF"):
        c = DESTAQUE[cor]
        d = ' stroke-dasharray="10 6"' if tracejada else ""
        self.partes.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="{fundo}" stroke="{c}" stroke-width="2.5"{d}/>')
        self.partes.append(f'<text class="lab" x="{x + 22}" y="{y + 30}" fill="{c}">{escape(rotulo)}</text>')

    def seta(self, x1, y1, x2, y2, rotulo=None, rx=None, ry=None, ancora="middle", tracejada=False, cor=LINHA):
        d = ' stroke-dasharray="7 5"' if tracejada else ""
        self.partes.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{cor}" stroke-width="2.5"{d} marker-end="url(#seta)"/>')
        if rotulo:
            px = rx if rx is not None else (x1 + x2) / 2
            py = ry if ry is not None else (y1 + y2) / 2 - 10
            self.partes.append(f'<text class="r" x="{px}" y="{py}" text-anchor="{ancora}">{escape(rotulo)}</text>')

    def caminho(self, d, tracejada=False, cor=LINHA):
        t = ' stroke-dasharray="8 6"' if tracejada else ""
        self.partes.append(f'<path d="{d}" fill="none" stroke="{cor}" stroke-width="2.5"{t} marker-end="url(#seta)"/>')

    def chave(self, x1, x2, y, cor, rotulo, abaixo=True):
        c = DESTAQUE[cor]; m = (x1 + x2) / 2; k = 12 if abaixo else -12
        d = f"M{x1},{y} q0,{k} 12,{k} L{m - 12},{y + k} q12,0 12,{k} q0,{-k} 12,{-k} L{x2 - 12},{y + k} q12,0 12,{-k}"
        self.partes.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="3" stroke-linecap="round"/>')
        self.partes.append(f'<text class="lab" x="{m}" y="{y + 2 * k + (20 if abaixo else -10)}" text-anchor="middle" fill="{c}">{escape(rotulo)}</text>')

    def texto(self, x, y, conteudo, classe="s", ancora="start", cor=None):
        estilo = f' style="fill:{DESTAQUE[cor]}"' if cor else ""
        self.partes.append(f'<text class="{classe}" x="{x}" y="{y}" text-anchor="{ancora}"{estilo}>{escape(conteudo)}</text>')

    def svg(self) -> str:
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.largura} {self.altura}" role="img" aria-labelledby="title desc">'
                f'<title id="title">{escape(self.titulo)}</title><desc id="desc">{escape(self.descricao)}</desc>{self._defs()}'
                f'<rect width="{self.largura}" height="{self.altura}" fill="#F7F8FB"/>{"".join(self.partes)}</svg>\n')

    def salvar(self, roteiro: str) -> Path:
        destino = Path(roteiro).with_suffix(".svg")
        destino.write_text(self.svg(), encoding="utf-8")
        return destino
