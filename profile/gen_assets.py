"""Gera os SVGs fixos do perfil: cabeçalho, títulos, cards e rodapé.

Rode depois de mudar textos ou projetos:  python profile/gen_assets.py
Os números de atividade ficam em gen_stats.py, que o GitHub Actions roda todo dia.
"""

import base64

from theme import (BLUE, BLUE_LIGHT, BORDER, CARD_2, CYAN, DIM, INK, MIST,
                   MUTED, OUT, WIDTH, card_frame, esc, gradient_defs, svg,
                   text_width, wrap, write)

# ---------------------------------------------------------------- conteúdo

NAME = "Patrick Oliveira"
ROLE = "Desenvolvedor web"
TAGLINE = "Sites, lojas virtuais, sistemas e chatbots para pequenos negócios"
PLACE = "Vitória da Conquista (BA) · atendo todo o Brasil"

ABOUT = (
    "Desenvolvedor web em Vitória da Conquista (BA) e estudante de Ciência da "
    "Computação na Uninter. Crio sites, lojas virtuais, sistemas e chatbots para "
    "empresas e profissionais que querem vender pela internet e organizar a rotina, "
    "do primeiro rascunho ao suporte depois da entrega."
)
HIGHLIGHTS = [
    "Atendimento direto, sem intermediários",
    "Entrega com guia de uso",
    "Suporte depois da entrega",
]

SERVICES = [
    ("site", "Sites e landing pages", "Para ser encontrado no Google e receber contatos pelo WhatsApp."),
    ("store", "Lojas virtuais", "Catálogo, carrinho, frete pelo CEP e Pix, cartão e boleto."),
    ("system", "Sistemas e CRM", "Clientes, vendas, estoque e finanças em um só lugar."),
    ("bot", "Chatbots e automações", "Atendimento automático e fim das tarefas repetitivas."),
]

# (arquivo, etiqueta, nome, descrição, tecnologias, selo)
PROJECTS = [
    ("crm", "Sistema · Vendas", "CRM de vendas",
     "Funil de negócios, contatos, agenda da equipe, metas e relatórios com previsão "
     "de receita, com conversas abertas direto no WhatsApp Web.",
     ["React", "TypeScript", "Zustand", "GSAP"], "DEMO NO AR"),
    ("chatbot", "Automação · WhatsApp", "Chatbot com IA",
     "Atendimento automático 24 horas: responde clientes na hora, recebe pedidos e "
     "organiza os contatos, com painel para gerenciar os assistentes.",
     ["Python", "FastAPI", "OpenAI", "PostgreSQL"], "VÍDEO"),
    ("finance", "Aplicativo · Finanças", "Finance",
     "App de controle financeiro para Android e Windows, com cartões, metas e "
     "investimentos, e site próprio que apresenta recursos e planos.",
     ["React Native", "Expo", "tRPC", "Supabase"], "NO AR"),
    ("cardapio", "Delivery · Restaurantes", "Cardápio digital",
     "Cardápio com busca e categorias, sacola, entrega pelo CEP, Pix ou cartão, "
     "cartão fidelidade e pedido enviado pronto para o WhatsApp da loja.",
     ["React", "TypeScript", "Supabase", "Tailwind"], "DEMO NO AR"),
    ("ellize", "Loja virtual · Cliente", "Ellize Collection",
     "Loja com catálogo, carrinho, frete pelo CEP e Pix, cartão e boleto. Painel para "
     "a equipe cadastrar peças, acompanhar pedidos e ver relatórios.",
     ["TypeScript", "Supabase", "PostgreSQL"], "NO AR"),
    ("psicologia", "Site profissional · Cliente", "Site para psicóloga",
     "Apresentação, dúvidas frequentes e agendamento direto pelo WhatsApp, "
     "preparado para aparecer no Google.",
     ["React", "TypeScript", "Tailwind", "Motion"], "NO AR"),
]

TITLES = [
    ("about", "01", "Sobre"),
    ("services", "02", "O que eu faço"),
    ("projects", "03", "Projetos em destaque"),
    ("more", "04", "Outros projetos e estudos"),
    ("stack", "05", "Tecnologias"),
    ("stats", "06", "Atividade"),
    ("contact", "07", "Contato"),
]


# ---------------------------------------------------------------- peças


def logo_data_uri() -> str:
    data = (OUT / "logo-po.png").read_bytes()
    return "data:image/png;base64," + base64.b64encode(data).decode()


def header() -> str:
    w, h = WIDTH, 250
    style = """
  .blob-a { animation: drift-a 14s ease-in-out infinite alternate; }
  .blob-b { animation: drift-b 18s ease-in-out infinite alternate; }
  .bar { animation: grow 1.6s cubic-bezier(.2,.8,.2,1) both .3s; transform-origin: 0 0; }
  .fade { animation: fade .9s ease-out both; }
  .fade-2 { animation: fade .9s ease-out both .25s; }
  .fade-3 { animation: fade .9s ease-out both .5s; }
  .cursor { animation: blink 1.1s steps(1) infinite; }
  @keyframes drift-a { from { transform: translate(0,0); } to { transform: translate(90px,30px); } }
  @keyframes drift-b { from { transform: translate(0,0); } to { transform: translate(-110px,-20px); } }
  @keyframes grow { from { transform: scaleX(0); } to { transform: scaleX(1); } }
  @keyframes fade { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }
  @keyframes blink { 50% { opacity: 0; } }
"""
    tx = 262
    body = f"""{gradient_defs()}
<defs>
  <clipPath id="frame"><rect width="{w}" height="{h}" rx="18"/></clipPath>
  <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="48"/></filter>
  <pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse">
    <path d="M28 0H0V28" fill="none" stroke="{BORDER}" stroke-opacity="0.05"/>
  </pattern>
</defs>
<g clip-path="url(#frame)">
  <rect width="{w}" height="{h}" fill="{INK}"/>
  <rect width="{w}" height="{h}" fill="url(#grid)"/>
  <g filter="url(#blur)">
    <circle class="blob-a" cx="610" cy="40" r="120" fill="{BLUE}" opacity="0.55"/>
    <circle class="blob-b" cx="820" cy="220" r="110" fill="{CYAN}" opacity="0.28"/>
  </g>
</g>
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="18" fill="none" stroke="{BORDER}" stroke-opacity="0.14"/>
<image class="fade" x="58" y="62" width="160" height="124" href="{logo_data_uri()}"/>
<g class="fade-2">
  <text x="{tx}" y="96" font-size="46" font-weight="700" fill="{MIST}" letter-spacing="-0.5">{esc(NAME)}</text>
  <text x="{tx + 2}" y="132" font-size="22" font-weight="600" fill="url(#line)">{esc(ROLE)}</text>
  <rect class="bar" x="{tx + 2}" y="146" width="120" height="3" rx="1.5" fill="url(#line)"/>
</g>
<g class="fade-3">
  <text x="{tx + 2}" y="178" font-size="16" fill="{MUTED}">{esc(TAGLINE)}</text>
  <text class="mono" x="{tx + 2}" y="206" font-size="13" fill="{DIM}"><tspan fill="{CYAN}">~</tspan> {esc(PLACE)}<tspan class="cursor" fill="{CYAN}"> ▍</tspan></text>
</g>"""
    return svg(w, h, body, f"{NAME}, {ROLE}. {TAGLINE}.", style)


def title(number: str, label: str) -> str:
    w, h = WIDTH, 54
    label_w = text_width(label, 22) + 8
    start = 66 + label_w + 18
    body = f"""{gradient_defs()}
<text class="mono" x="2" y="35" font-size="15" fill="{BLUE_LIGHT}">{number} /</text>
<text x="62" y="36" font-size="22" font-weight="600" fill="{MIST}">{esc(label)}</text>
<rect x="{start:.0f}" y="28" width="{w - start - 2:.0f}" height="1" fill="{BORDER}" fill-opacity="0.14"/>
<rect x="{start:.0f}" y="27.5" width="64" height="2" rx="1" fill="url(#line)"/>"""
    return svg(w, h, body, f"{number} / {label}")


def check_icon(x: float, y: float) -> str:
    return (
        f'<circle cx="{x}" cy="{y}" r="9" fill="{BLUE}" fill-opacity="0.18" stroke="{BLUE_LIGHT}" stroke-opacity="0.6"/>'
        f'<path d="M{x - 4} {y} l3 3 l5 -6" fill="none" stroke="{CYAN}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def about_card() -> str:
    w = WIDTH
    left_w = 500
    lines = wrap(ABOUT, 16, left_w)
    h = max(70 + len(lines) * 26 + 30, 210)
    text = "".join(
        f'<text x="32" y="{78 + i * 26}" font-size="16" fill="{MIST}" fill-opacity="0.92">{esc(l)}</text>'
        for i, l in enumerate(lines)
    )
    hx = 32 + left_w + 46
    items = "".join(
        f'{check_icon(hx + 9, 82 + i * 40)}<text x="{hx + 30}" y="{87 + i * 40}" font-size="14.5" fill="{MIST}">{esc(t)}</text>'
        for i, t in enumerate(HIGHLIGHTS)
    )
    body = f"""{gradient_defs()}
{card_frame(w, h)}
<text class="mono" x="32" y="42" font-size="13" fill="{DIM}"><tspan fill="{CYAN}">$</tspan> whoami</text>
{text}
<rect x="{hx - 24}" y="56" width="1" height="{h - 90}" fill="{BORDER}" fill-opacity="0.12"/>
<text class="mono" x="{hx}" y="42" font-size="13" fill="{DIM}"><tspan fill="{CYAN}">$</tspan> como trabalho</text>
{items}"""
    return svg(w, h, body, ABOUT + " " + ". ".join(HIGHLIGHTS) + ".")


def service_icon(kind: str, x: float, y: float) -> str:
    s = f'fill="none" stroke="{CYAN}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"'
    shapes = {
        "site": f'<rect x="{x}" y="{y}" width="26" height="20" rx="3" {s}/><path d="M{x} {y + 6}h26" {s}/>'
                f'<circle cx="{x + 4}" cy="{y + 3}" r="0.8" fill="{CYAN}"/><circle cx="{x + 7.5}" cy="{y + 3}" r="0.8" fill="{CYAN}"/>',
        "store": f'<path d="M{x + 2} {y + 7}h22l-2 15h-18z" {s}/><path d="M{x + 8} {y + 7}v-2a5 5 0 0 1 10 0v2" {s}/>',
        "system": f'<path d="M{x + 2} {y + 22}h24" {s}/><path d="M{x + 5} {y + 18}v-7M{x + 12} {y + 18}v-12M{x + 19} {y + 18}v-9M{x + 25} {y + 18}v-15" {s}/>',
        "bot": f'<rect x="{x + 1}" y="{y + 3}" width="24" height="16" rx="5" {s}/><path d="M{x + 7} {y + 19}l-3 4v-4" {s}/>'
               f'<circle cx="{x + 9}" cy="{y + 11}" r="1.4" fill="{CYAN}"/><circle cx="{x + 17}" cy="{y + 11}" r="1.4" fill="{CYAN}"/>',
    }
    return shapes[kind]


def services_card() -> str:
    w, h = WIDTH, 224
    cw, ch = (w - 48) / 2, 88
    parts = []
    for i, (icon, name, text) in enumerate(SERVICES):
        x = 24 + (i % 2) * cw
        y = 24 + (i // 2) * ch
        lines = wrap(text, 15, cw - 110)
        desc = "".join(
            f'<text x="{x + 84}" y="{y + 52 + j * 20}" font-size="15" fill="{MUTED}">{esc(l)}</text>'
            for j, l in enumerate(lines)
        )
        parts.append(f"""
<rect x="{x + 16}" y="{y + 12}" width="50" height="50" rx="12" fill="{BLUE}" fill-opacity="0.14" stroke="{BLUE_LIGHT}" stroke-opacity="0.35"/>
{service_icon(icon, x + 28, y + 26)}
<text x="{x + 84}" y="{y + 30}" font-size="18" font-weight="600" fill="{MIST}">{esc(name)}</text>
{desc}""")
    grid = (f'<rect x="{w / 2:.0f}" y="36" width="1" height="{h - 72}" fill="{BORDER}" fill-opacity="0.1"/>'
            f'<rect x="40" y="{h / 2:.0f}" width="{w - 80}" height="1" fill="{BORDER}" fill-opacity="0.1"/>')
    body = f"{card_frame(w, h)}\n{grid}" + "".join(parts)
    alt = "; ".join(f"{n}: {t}" for _, n, t in SERVICES)
    return svg(w, h, body, alt)


def chip(x: float, y: float, label: str) -> tuple[str, float]:
    cw = text_width(label, 11.5) * 1.08 + 18
    return (
        f'<rect x="{x}" y="{y}" width="{cw:.1f}" height="22" rx="11" fill="{CARD_2}" stroke="{BORDER}" stroke-opacity="0.16"/>'
        f'<text class="mono" x="{x + cw / 2:.1f}" y="{y + 15}" font-size="11.5" fill="{MIST}" fill-opacity="0.85" text-anchor="middle">{esc(label)}</text>',
        cw,
    )


def project_card(tag: str, name: str, desc: str, stack: list[str], badge: str) -> str:
    w, h = 434, 214
    lines = wrap(desc, 13.5, w - 56)[:3]
    desc_svg = "".join(
        f'<text x="26" y="{98 + i * 20}" font-size="13.5" fill="{MUTED}">{esc(l)}</text>'
        for i, l in enumerate(lines)
    )
    chips, x = [], 26
    for item in stack:
        c, cw = chip(x, h - 44, item)
        chips.append(c)
        x += cw + 8
    bw = text_width(badge, 10.5) * 1.15 + 24
    live = badge != "VÍDEO"
    dot = CYAN if live else BLUE_LIGHT
    style = ".pulse { animation: pulse 2.2s ease-in-out infinite; } @keyframes pulse { 50% { opacity: .25; } }"
    body = f"""{gradient_defs()}
<clipPath id="round"><rect width="{w}" height="{h}" rx="14"/></clipPath>
{card_frame(w, h)}
<rect x="0" y="0" width="{w}" height="3" fill="url(#line)" opacity="0.85" clip-path="url(#round)"/>
<text class="mono" x="26" y="38" font-size="11.5" fill="{CYAN}" letter-spacing="0.4">{esc(tag.upper())}</text>
<rect x="{w - 24 - bw:.1f}" y="22" width="{bw:.1f}" height="24" rx="12" fill="{BLUE}" fill-opacity="0.16" stroke="{BLUE_LIGHT}" stroke-opacity="0.45"/>
<circle class="{'pulse' if live else ''}" cx="{w - 24 - bw + 13:.1f}" cy="34" r="3.5" fill="{dot}"/>
<text class="mono" x="{w - 24 - bw + 22:.1f}" y="38" font-size="10.5" font-weight="700" fill="{MIST}">{esc(badge)}</text>
<text x="26" y="72" font-size="22" font-weight="700" fill="{MIST}">{esc(name)}</text>
<text x="{w - 30}" y="72" font-size="18" fill="{DIM}" text-anchor="end">↗</text>
{desc_svg}
{''.join(chips)}"""
    return svg(w, h, body, f"{name}: {desc} Tecnologias: {', '.join(stack)}.", style)


def footer() -> str:
    w, h = WIDTH, 90
    style = ".sweep { animation: sweep 6s linear infinite; } @keyframes sweep { from { transform: translateX(-200px); } to { transform: translateX(1080px); } }"
    body = f"""{gradient_defs()}
<defs><linearGradient id="glow" x1="0" x2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset=".5" stop-color="{CYAN}"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></linearGradient></defs>
<rect x="0" y="20" width="{w}" height="1" fill="{BORDER}" fill-opacity="0.14"/>
<rect class="sweep" x="0" y="19.5" width="180" height="2" fill="url(#glow)"/>
<text x="{w / 2}" y="60" font-size="15" fill="{MUTED}" text-anchor="middle">Obrigado pela visita <tspan fill="{CYAN}">·</tspan> vamos tirar a sua ideia do papel</text>"""
    return svg(w, h, body, "Obrigado pela visita")


def main() -> None:
    print("Gerando SVGs fixos:")
    write("header.svg", header())
    for key, number, label in TITLES:
        write(f"title-{key}.svg", title(number, label))
    write("about.svg", about_card())
    write("services.svg", services_card())
    for key, tag, name, desc, stack, badge in PROJECTS:
        write(f"project-{key}.svg", project_card(tag, name, desc, stack, badge))
    write("footer.svg", footer())


if __name__ == "__main__":
    main()
