"""Gera os cards de atividade com dados reais da API do GitHub.

Precisa de um token com acesso aos repositórios (escopo "repo" e "read:user")
para contar também os privados:

    GH_TOKEN=...  GH_USER=patrickvca  python profile/gen_stats.py

No GitHub Actions o token vem do secret METRICS_TOKEN.
Só usa a biblioteca padrão do Python, então o Actions não instala nada.
"""

import json
import math
import os
import sys
import urllib.request
from collections import Counter
from datetime import datetime, timedelta, timezone

from theme import (BORDER, CYAN, DIM, MIST, MUTED,
                   WIDTH, card_frame, esc, gradient_defs, svg, write)

API = "https://api.github.com/graphql"
# Arquivos de configuração que o GitHub conta como linguagem e só poluem o gráfico.
IGNORED_LANGS = {"Procfile", "Batchfile", "Hack", "Dockerfile", "PowerShell", "Shell"}
RENAMED_LANGS = {"PLpgSQL": "SQL"}
LANG_COLORS = ["#3B82F6", "#38BDF8", "#1D4ED8", "#7DD3FC", "#6366F1", "#0EA5E9", "#93C5FD", "#475569"]
LEVELS = ["#161C28", "#0B3B78", "#1D4ED8", "#3B82F6", "#38BDF8"]
MONTHS = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def query(token: str, q: str, variables: dict) -> dict:
    req = urllib.request.Request(
        API,
        data=json.dumps({"query": q, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-stats"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.load(resp)
    if payload.get("errors"):
        raise SystemExit(f"Erro da API do GitHub: {payload['errors']}")
    return payload["data"]


def fetch(token: str, login: str) -> dict:
    base = query(token, """
    query($login: String!) {
      user(login: $login) {
        createdAt
        contributionsCollection {
          contributionCalendar { totalContributions
            weeks { contributionDays { date contributionCount weekday } } }
        }
        repositories(ownerAffiliations: OWNER, isFork: false, first: 100) {
          totalCount
          nodes { isPrivate stargazerCount
            languages(first: 12, orderBy: {field: SIZE, direction: DESC}) {
              edges { size node { name } } } }
        }
      }
    }""", {"login": login})["user"]

    # Commits de todos os anos, desde a criação da conta.
    commits = 0
    start = datetime.fromisoformat(base["createdAt"].replace("Z", "+00:00")).year
    now = datetime.now(timezone.utc)
    for year in range(start, now.year + 1):
        frm = f"{year}-01-01T00:00:00Z"
        to = f"{year}-12-31T23:59:59Z" if year < now.year else now.strftime("%Y-%m-%dT%H:%M:%SZ")
        cc = query(token, """
        query($login: String!, $from: DateTime!, $to: DateTime!) {
          user(login: $login) { contributionsCollection(from: $from, to: $to) {
            totalCommitContributions restrictedContributionsCount } }
        }""", {"login": login, "from": frm, "to": to})["user"]["contributionsCollection"]
        commits += cc["totalCommitContributions"]
    base["allTimeCommits"] = commits
    return base


# ---------------------------------------------------------------- cálculos


def languages(repos: list[dict]) -> list[tuple[str, float]]:
    sizes: Counter = Counter()
    for repo in repos:
        for edge in repo["languages"]["edges"]:
            name = RENAMED_LANGS.get(edge["node"]["name"], edge["node"]["name"])
            if name not in IGNORED_LANGS:
                sizes[name] += edge["size"]
    total = sum(sizes.values()) or 1
    top = sizes.most_common(7)
    rest = total - sum(s for _, s in top)
    result = [(n, s / total * 100) for n, s in top]
    if rest > 0:
        result.append(("Outras", rest / total * 100))
    return result


def level(count: int, peak: int) -> int:
    if count == 0:
        return 0
    return min(4, 1 + int(3 * count / max(peak, 1)))


# ---------------------------------------------------------------- cards


def stats_card(data: dict, days: list[dict], updated: str) -> str:
    w, h = WIDTH, 150
    repos = data["repositories"]
    private = sum(1 for r in repos["nodes"] if r["isPrivate"])
    active = sum(1 for d in days if d["contributionCount"])
    metrics = [
        (f"{data['contributionsCollection']['contributionCalendar']['totalContributions']:,}".replace(",", "."), "contribuições em 12 meses"),
        (f"{data['allTimeCommits']:,}".replace(",", "."), "commits no total"),
        (str(repos["totalCount"]), f"repositórios ({private} privados)"),
        (str(active), "dias com código no último ano"),
    ]
    col = (w - 48) / len(metrics)
    cells = []
    for i, (value, label) in enumerate(metrics):
        x = 24 + i * col
        sep = f'<rect x="{x:.0f}" y="34" width="1" height="62" fill="{BORDER}" fill-opacity="0.1"/>' if i else ""
        cells.append(f"""{sep}
<text x="{x + col / 2:.0f}" y="72" font-size="34" font-weight="700" fill="url(#line)" text-anchor="middle">{esc(value)}</text>
<text x="{x + col / 2:.0f}" y="98" font-size="13" fill="{MUTED}" text-anchor="middle">{esc(label)}</text>""")
    body = f"""{gradient_defs()}
{card_frame(w, h)}
{''.join(cells)}
<text class="mono" x="{w / 2}" y="{h - 18}" font-size="11" fill="{DIM}" text-anchor="middle">inclui repositórios privados · atualizado em {updated}</text>"""
    alt = ", ".join(f"{v} {l}" for v, l in metrics)
    return svg(w, h, body, alt)


def langs_card(langs: list[tuple[str, float]]) -> str:
    w, h = WIDTH, 170
    bar_w = w - 64
    parts, x = [], 32.0
    for i, (_, pct) in enumerate(langs):
        seg = bar_w * pct / 100
        parts.append(f'<rect x="{x:.1f}" y="58" width="{max(seg - 2, 1):.1f}" height="12" fill="{LANG_COLORS[i % len(LANG_COLORS)]}"/>')
        x += seg
    legend = []
    per_row = 4
    col = bar_w / per_row
    for i, (name, pct) in enumerate(langs):
        lx = 32 + (i % per_row) * col
        ly = 104 + (i // per_row) * 30
        legend.append(
            f'<circle cx="{lx + 5}" cy="{ly - 4}" r="5" fill="{LANG_COLORS[i % len(LANG_COLORS)]}"/>'
            f'<text x="{lx + 18}" y="{ly}" font-size="14" fill="{MIST}">{esc(name)}'
            f'<tspan class="mono" fill="{DIM}" font-size="12">  {pct:.1f}%</tspan></text>'
        )
    body = f"""{gradient_defs()}
{card_frame(w, h)}
<defs><clipPath id="bar"><rect x="32" y="58" width="{bar_w}" height="12" rx="6"/></clipPath></defs>
<text class="mono" x="32" y="40" font-size="13" fill="{DIM}"><tspan fill="{CYAN}">$</tspan> linguagens mais usadas</text>
<g clip-path="url(#bar)">{''.join(parts)}</g>
{''.join(legend)}"""
    alt = "Linguagens mais usadas: " + ", ".join(f"{n} {p:.1f}%" for n, p in langs)
    return svg(w, h, body, alt)


def heatmap_card(weeks: list[list[dict]], total: int) -> str:
    w = WIDTH
    cell, gap = 12, 3
    step = cell + gap
    ox = (w - len(weeks) * step + gap) / 2 + 14
    oy = 64
    h = oy + 7 * step + 46
    peak = max((d["contributionCount"] for wk in weeks for d in wk), default=0)
    rects, months = [], []
    last_month = None
    for wi, wk in enumerate(weeks):
        for d in wk:
            lv = level(d["contributionCount"], peak)
            rects.append(
                f'<rect x="{ox + wi * step:.0f}" y="{oy + d["weekday"] * step}" width="{cell}" height="{cell}" rx="2.5" fill="{LEVELS[lv]}">'
                f'<title>{d["date"]}: {d["contributionCount"]}</title></rect>'
            )
        m = int(wk[0]["date"][5:7]) - 1
        if m != last_month and wi < len(weeks) - 2:
            months.append(f'<text x="{ox + wi * step:.0f}" y="{oy - 10}" font-size="11.5" fill="{DIM}">{MONTHS[m]}</text>')
            last_month = m
    days_lbl = "".join(
        f'<text x="{ox - 10:.0f}" y="{oy + i * step + 10}" font-size="10.5" fill="{DIM}" text-anchor="end">{t}</text>'
        for i, t in ((1, "seg"), (3, "qua"), (5, "sex"))
    )
    legend_x = w - 32 - 5 * step - 70
    legend = "".join(
        f'<rect x="{legend_x + 36 + i * step}" y="{h - 30}" width="{cell}" height="{cell}" rx="2.5" fill="{c}"/>'
        for i, c in enumerate(LEVELS)
    )
    body = f"""{card_frame(w, h)}
<text class="mono" x="32" y="34" font-size="13" fill="{DIM}"><tspan fill="{CYAN}">$</tspan> {total} contribuições no último ano</text>
{''.join(months)}{days_lbl}{''.join(rects)}
<text x="{legend_x + 28}" y="{h - 20}" font-size="11" fill="{DIM}" text-anchor="end">menos</text>
{legend}
<text x="{legend_x + 40 + 5 * step}" y="{h - 20}" font-size="11" fill="{DIM}">mais</text>"""
    return svg(w, h, body, f"Mapa de contribuições: {total} no último ano")


def shade(hex_color: str, factor: float) -> str:
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    return "#{:02x}{:02x}{:02x}".format(*(min(255, max(0, int(c * factor))) for c in (r, g, b)))


def heatmap_3d_card(weeks: list[list[dict]], days: list[dict]) -> str:
    w, h = WIDTH, 300
    s = 11.0  # lado de cada dia
    # Eixo das semanas sobe levemente para a direita; eixo dos dias desce para a frente.
    wx, wy = 0.98 * s, -0.2 * s
    dx, dy = 0.6 * s, 0.45 * s
    max_h = 70
    peak = max((d["contributionCount"] for d in days), default=0) or 1
    ox, oy = 40, 240

    def iso(x: float, y: float, z: float = 0) -> tuple[float, float]:
        return ox + x * wx + y * dx, oy + x * wy + y * dy - z

    def pts(p: list) -> str:
        return " ".join(f"{a:.1f},{b:.1f}" for a, b in p)

    cubes = [(wi, d["weekday"], d["contributionCount"]) for wi, wk in enumerate(weeks) for d in wk]
    # Desenha do fundo para a frente: quem está mais à direita e mais atrás vem primeiro.
    cubes.sort(key=lambda c: -(0.612 * c[0] - c[1]))

    polys = []
    pad = 0.1
    for x, y, count in cubes:
        base = LEVELS[level(count, peak)]
        z = 2 + (max_h * math.sqrt(count / peak) if count else 0)
        x0, x1, y0, y1 = x + pad, x + 1 - pad, y + pad, y + 1 - pad
        top = [iso(x0, y0, z), iso(x1, y0, z), iso(x1, y1, z), iso(x0, y1, z)]
        front = [iso(x0, y1, z), iso(x1, y1, z), iso(x1, y1, 0), iso(x0, y1, 0)]
        left = [iso(x0, y0, z), iso(x0, y1, z), iso(x0, y1, 0), iso(x0, y0, 0)]
        polys.append(
            f'<polygon points="{pts(left)}" fill="{shade(base, 0.55)}"/>'
            f'<polygon points="{pts(front)}" fill="{shade(base, 0.75)}"/>'
            f'<polygon points="{pts(top)}" fill="{shade(base, 1.15) if count else base}"/>'
        )

    best = max(days, key=lambda d: d["contributionCount"]) if days else None
    weekday_tot = Counter()
    for d in days:
        weekday_tot[d["weekday"]] += d["contributionCount"]
    names = ["domingo", "segunda", "terça", "quarta", "quinta", "sexta", "sábado"]
    fav = names[max(weekday_tot, key=weekday_tot.get)] if weekday_tot else "-"
    active = sum(1 for d in days if d["contributionCount"])
    avg = sum(d["contributionCount"] for d in days) / max(active, 1)
    info = [
        (f"{best['contributionCount']}", f"no dia mais ativo ({best['date'][8:10]}/{best['date'][5:7]})") if best else ("0", "dia mais ativo"),
        (f"{sum(1 for wk in weeks if any(d['contributionCount'] for d in wk))}", "semanas com atividade"),
        (f"{avg:.1f}", "por dia ativo, em média"),
        (fav, "dia da semana mais produtivo"),
    ]
    ix = 700
    info_svg = "".join(
        f'<text x="{ix}" y="{96 + i * 52}" font-size="24" font-weight="700" fill="url(#line)">{esc(v)}</text>'
        f'<text x="{ix}" y="{116 + i * 52}" font-size="12.5" fill="{MUTED}">{esc(l)}</text>'
        for i, (v, l) in enumerate(info)
    )
    body = f"""{gradient_defs()}
{card_frame(w, h)}
<text class="mono" x="32" y="34" font-size="13" fill="{DIM}"><tspan fill="{CYAN}">$</tspan> último ano em 3D · altura = contribuições do dia</text>
<g>{''.join(polys)}</g>
<rect x="{ix - 24}" y="66" width="1" height="{h - 110}" fill="{BORDER}" fill-opacity="0.12"/>
{info_svg}"""
    alt = "Contribuições do último ano em 3D. " + ", ".join(f"{v} {l}" for v, l in info)
    return svg(w, h, body, alt)


def main() -> None:
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    login = os.environ.get("GH_USER", "patrickvca")
    if not token:
        sys.exit("Defina GH_TOKEN com um token pessoal (escopos repo e read:user).")
    data = fetch(token, login)
    weeks = [wk["contributionDays"] for wk in data["contributionsCollection"]["contributionCalendar"]["weeks"]]
    days = [d for wk in weeks for d in wk]
    total = data["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    brt = timezone(timedelta(hours=-3))
    updated = datetime.now(brt).strftime("%d/%m/%Y")

    print("Gerando cards de atividade:")
    write("stats.svg", stats_card(data, days, updated))
    write("langs.svg", langs_card(languages(data["repositories"]["nodes"])))
    write("heatmap.svg", heatmap_card(weeks, total))
    write("heatmap-3d.svg", heatmap_3d_card(weeks, days))


if __name__ == "__main__":
    main()
