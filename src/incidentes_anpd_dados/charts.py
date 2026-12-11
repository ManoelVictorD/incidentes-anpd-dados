"""Gráficos em SVG puro — sem dependência externa, sem JavaScript.

Motivo (baseline A7/A39): o relatório e o dashboard não carregam nenhuma
biblioteca de gráfico de CDN — zero requisição externa, zero SRI para
gerenciar, console silencioso garantido por construção.
"""
from __future__ import annotations

import html

ARDOSIA = "#111827"
MAGENTA = "#BE185D"
AZUL = "#0369A1"
CINZA = "#6B7280"
CLARO = "#E5E7EB"
MAGENTA_CLARO = "#F9A8D4"
AZUL_CLARO = "#7DD3FC"


def _esc(texto: str) -> str:
    return html.escape(str(texto), quote=True)


def grafico_barras(
    serie: list[dict],
    largura: int = 720,
    altura: int = 320,
    titulo: str = "",
) -> str:
    """Barras verticais da série anual. 2026 (parcial) vai hachurado + rótulo."""
    margem_esq, margem_dir = 56, 16
    margem_topo, margem_base = 34 if titulo else 14, 44
    plot_w = largura - margem_esq - margem_dir
    plot_h = altura - margem_topo - margem_base
    maximo = max(int(r["comunicados"]) for r in serie) or 1
    n = len(serie)
    slot = plot_w / n
    barra_w = min(56, slot * 0.62)
    partes = [
        f'<svg viewBox="0 0 {largura} {altura}" role="img" '
        f'aria-label="Gráfico de barras: comunicados de incidente por ano" '
        f'>'
    ]
    if titulo:
        partes.append(
            f'<text x="{largura // 2}" y="20" text-anchor="middle" font-size="15" '
            f'font-weight="700" fill="{ARDOSIA}">{_esc(titulo)}</text>'
        )
    for i in range(5):
        valor = maximo * i / 4
        y = margem_topo + plot_h - (plot_h * i / 4)
        partes.append(
            f'<line x1="{margem_esq}" y1="{y:.1f}" x2="{largura - margem_dir}" y2="{y:.1f}" '
            f'stroke="{CLARO}" stroke-width="1"/>'
            f'<text x="{margem_esq - 8}" y="{y + 4:.1f}" text-anchor="end" font-size="11" '
            f'fill="{CINZA}">{int(valor)}</text>'
        )
    for i, item in enumerate(serie):
        valor = int(item["comunicados"])
        h = plot_h * valor / maximo
        x = margem_esq + slot * i + (slot - barra_w) / 2
        y = margem_topo + plot_h - h
        parcial = item.get("periodo") == "jan-set"
        cor = AZUL if not parcial else MAGENTA
        partes.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{barra_w:.1f}" height="{h:.1f}" '
            f'rx="4" fill="{cor}">{f"<title>{valor} comunicados em {item['ano']} (parcial jan–set)</title>" if parcial else f"<title>{valor} comunicados em {item['ano']}</title>"}</rect>'
        )
        partes.append(
            f'<text x="{x + barra_w / 2:.1f}" y="{y - 6:.1f}" text-anchor="middle" '
            f'font-size="12" font-weight="700" fill="{ARDOSIA}">{valor}</text>'
        )
        rotulo = f"{item['ano']}{'*' if parcial else ''}"
        partes.append(
            f'<text x="{x + barra_w / 2:.1f}" y="{margem_topo + plot_h + 20}" '
            f'text-anchor="middle" font-size="12" fill="{ARDOSIA}">{rotulo}</text>'
        )
    partes.append("</svg>")
    return "".join(partes)


def grafico_barras_horizontais(
    itens: list[dict],
    chave_rotulo: str,
    chave_valor: str,
    largura: int = 720,
    altura: int = 260,
    titulo: str = "",
) -> str:
    """Barras horizontais (ex.: artigos mais sancionados)."""
    margem_esq, margem_dir = 250, 48
    margem_topo = 34 if titulo else 14
    linha_h = (altura - margem_topo - 16) / max(len(itens), 1)
    barra_h = min(26, linha_h * 0.55)
    maximo = max(int(r[chave_valor]) for r in itens) or 1
    plot_w = largura - margem_esq - margem_dir
    partes = [
        f'<svg viewBox="0 0 {largura} {altura}" role="img" '
        f'aria-label="Gráfico de barras horizontais">'
    ]
    if titulo:
        partes.append(
            f'<text x="{largura // 2}" y="20" text-anchor="middle" font-size="15" '
            f'font-weight="700" fill="{ARDOSIA}">{_esc(titulo)}</text>'
        )
    for i, item in enumerate(itens):
        valor = int(item[chave_valor])
        y = margem_topo + linha_h * i + (linha_h - barra_h) / 2
        w = plot_w * valor / maximo
        cor = MAGENTA if i == 0 else (AZUL if i % 2 else "#4B5563")
        partes.append(
            f'<text x="{margem_esq - 8}" y="{y + barra_h / 2 + 4:.1f}" text-anchor="end" '
            f'font-size="12" fill="{ARDOSIA}">{_esc(str(item[chave_rotulo]))}</text>'
            f'<rect x="{margem_esq}" y="{y:.1f}" width="{max(w, 2):.1f}" height="{barra_h:.1f}" '
            f'rx="4" fill="{cor}"><title>{valor} decisões</title></rect>'
            f'<text x="{margem_esq + w + 8:.1f}" y="{y + barra_h / 2 + 4:.1f}" font-size="12" '
            f'font-weight="700" fill="{ARDOSIA}">{valor}</text>'
        )
    partes.append("</svg>")
    return "".join(partes)


def grafico_donut(
    partes_dados: list[tuple[str, int, str]],
    largura: int = 320,
    altura: int = 240,
    titulo: str = "",
) -> str:
    """Donut simples (ex.: decisões públicas vs privadas)."""
    import math

    total = sum(v for _, v, _ in partes_dados) or 1
    cx, cy, r = largura // 2 - 40, altura // 2 + (12 if titulo else 0), 72
    partes = [
        f'<svg viewBox="0 0 {largura} {altura}" role="img" aria-label="Gráfico de rosca" '
        f'>'
    ]
    if titulo:
        partes.append(
            f'<text x="{largura // 2}" y="20" text-anchor="middle" font-size="15" '
            f'font-weight="700" fill="{ARDOSIA}">{_esc(titulo)}</text>'
        )
    angulo = -90.0
    for rotulo, valor, cor in partes_dados:
        fracao = valor / total
        a0 = math.radians(angulo)
        a1 = math.radians(angulo + 360 * fracao)
        x0, y0 = cx + r * math.cos(a0), cy + r * math.sin(a0)
        x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
        grande = 1 if fracao > 0.5 else 0
        partes.append(
            f'<path d="M {cx} {cy} L {x0:.1f} {y0:.1f} '
            f'A {r} {r} 0 {grande} 1 {x1:.1f} {y1:.1f} Z" fill="{cor}">'
            f"<title>{_esc(rotulo)}: {valor} ({fracao * 100:.1f}%)</title></path>"
        )
        angulo += 360 * fracao
    partes.append(
        f'<circle cx="{cx}" cy="{cy}" r="40" fill="#FFFFFF"/>'
        f'<text x="{cx}" y="{cy - 2}" text-anchor="middle" font-size="20" font-weight="800" '
        f'fill="{ARDOSIA}">{total}</text>'
        f'<text x="{cx}" y="{cy + 16}" text-anchor="middle" font-size="11" fill="{CINZA}">decisões</text>'
    )
    lx = cx + r + 24
    for i, (rotulo, valor, cor) in enumerate(partes_dados):
        y = cy - 24 + i * 24
        partes.append(
            f'<rect x="{lx}" y="{y - 9}" width="12" height="12" rx="3" fill="{cor}"/>'
            f'<text x="{lx + 18}" y="{y + 2}" font-size="12" fill="{ARDOSIA}">'
            f"{_esc(rotulo)} — {valor}</text>"
        )
    partes.append("</svg>")
    return "".join(partes)
