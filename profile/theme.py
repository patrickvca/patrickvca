"""Cores, fontes e utilitários comuns aos SVGs do perfil.

A paleta segue o portfólio (patrickvca.github.io/Portfolio): fundo quase preto,
texto em azul-acinzentado claro e o degradê azul do botão de orçamento.
"""

from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent
WIDTH = 880

INK = "#0C0C0C"
CARD = "#10141C"
CARD_2 = "#141A26"
BORDER = "#D7E2EA"  # usado com opacidade baixa
MIST = "#D7E2EA"
MUTED = "#8B98A8"
DIM = "#5B6676"
BLUE = "#1D4ED8"
BLUE_LIGHT = "#3B82F6"
NAVY = "#1E3A8A"
CYAN = "#38BDF8"
SKY = "#0284C7"

# O GitHub mostra o SVG como <img>, então fontes externas não carregam.
# Kanit fica na frente para quem a tiver instalada; o resto é fonte de sistema.
FONT = "Kanit, 'Segoe UI', Inter, 'Helvetica Neue', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Cascadia Code', Consolas, 'SFMono-Regular', monospace"


def esc(text: str) -> str:
    return escape(str(text), quote=True)


def svg(width: int, height: int, body: str, title: str, extra_style: str = "") -> str:
    """Documento SVG com título acessível e estilos base."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="t">
<title id="t">{esc(title)}</title>
<style>
  text {{ font-family: {FONT}; }}
  .mono {{ font-family: {MONO}; }}
  {extra_style}
  @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
</style>
{body}
</svg>
"""


def gradient_defs() -> str:
    return f"""<defs>
  <linearGradient id="brand" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#020B1F"/>
    <stop offset="0.37" stop-color="{BLUE}"/>
    <stop offset="0.72" stop-color="{NAVY}"/>
    <stop offset="1" stop-color="{SKY}"/>
  </linearGradient>
  <linearGradient id="line" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{BLUE}"/>
    <stop offset="1" stop-color="{CYAN}"/>
  </linearGradient>
</defs>"""


def text_width(text: str, size: float) -> float:
    """Largura aproximada de um texto em fonte sem serifa."""
    wide = sum(1 for c in text if c in "MWmw@%")
    narrow = sum(1 for c in text if c in "il.,:;'|!I ()[]")
    normal = len(text) - wide - narrow
    return size * (0.56 * normal + 0.82 * wide + 0.3 * narrow)


def wrap(text: str, size: float, max_width: float) -> list[str]:
    lines, current = [], ""
    for word in text.split():
        candidate = f"{current} {word}".strip()
        if current and text_width(candidate, size) > max_width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines


def card_frame(width: int, height: int, radius: int = 14) -> str:
    return (
        f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="{radius}" '
        f'fill="{CARD}" stroke="{BORDER}" stroke-opacity="0.14"/>'
    )


def write(name: str, content: str) -> None:
    (OUT / name).write_text(content, encoding="utf-8")
    print(f"  {name}")
