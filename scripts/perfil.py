#!/usr/bin/env python3
"""
Gera todos os SVGs do README do perfil (turco-vic).

  python3 scripts/perfil.py                 -> gera tudo (usa a API do GitHub se GITHUB_TOKEN existir)
  python3 scripts/perfil.py --demo          -> gera com dados falsos (pra testar local)
  python3 scripts/perfil.py --cinza ARQ.svg -> converte todas as cores de um SVG pra cinza

Os textos ficam no bloco CONTEÚDO logo abaixo — edite ali.
"""
import datetime as dt
import html
import json
import os
import random
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
USER = os.environ.get("USERNAME_GH", "turco-vic")

# ============================== CONTEÚDO ==============================
NOME = "Enzo Turcovic"
SUBTITULO = "Software Developer"
LOCAL = "Sousas · Campinas, SP"
VALORES = ["APRENDER", "COLABORAR", "RESOLVER", "ENTREGAR", "EVOLUIR"]

MANIFESTO_LINHA = "Bom software nasce de entender o problema."
MANIFESTO_TITULO = ("CÓDIGO QUE", "RESOLVE.")
PRINCIPIOS = [  # (ícone, título) — copy em discussão
    ("code", "CÓDIGO LEGÍVEL"),
    ("bars", "ENTREGA QUE FUNCIONA"),
    ("layers", "PONTA A PONTA"),
]

STACK = [
    ("FRONT-END", [("siJavascript", "JavaScript"), ("siTypescript", "TypeScript"), ("siReact", "React"),
                   ("siNextdotjs", "Next.js"), ("siVuedotjs", "Vue"), ("siTailwindcss", "Tailwind"),
                   ("siExpo", "Expo")]),
    ("BACK-END & BANCO", [("siOpenjdk", "Java"), ("siSpringboot", "Spring"), ("siNodedotjs", "Node.js"),
                          ("siExpress", "Express"), ("siPostgresql", "Postgres"), ("siMysql", "MySQL")]),
    ("FERRAMENTAS", [("siGit", "Git"), ("siGithub", "GitHub"), ("siFigma", "Figma"), ("siPostman", "Postman"), ("siSwagger", "Swagger"),
                     ("siJira", "Jira"), ("siVercel", "Vercel")]),
]

CONTATO = [  # (ícone, link, nome do arquivo)
    ("siLinkedin", "https://www.linkedin.com/in/enzoturcovic/", "linkedin"),
    ("siInstagram", "https://www.instagram.com/turco.vic/", "instagram"),
    ("siGithub", "https://github.com/turco-vic?tab=repositories", "github"),
]

# =====================================================================

# paleta — tudo derivado do cinza da camisa (#555b5d)
# paleta: cinza + azul escuro "tech"
BG, PANEL, PANEL2, LINE = "#0e1217", "#131920", "#19212b", "#253140"
SHIRT, MID, TEXT, HI = "#4f5a66", "#8792a0", "#c4cbd4", "#e8edf3"
# nomes antigos mantidos; agora são tons de azul
SKIN, SKIN2, LIP, HAIR, BEARD = "#5c9ded", "#2f6bc4", "#1f4b8f", "#16325c", "#233a57"
LEVELS = ["#19212b", "#16325c", "#1f4b8f", "#2f6bc4", "#5c9ded"]
LANG_SHADES = [SKIN, SKIN2, LIP, MID, SHIRT, "#2b3440"]
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
SANS = "'Segoe UI',-apple-system,Ubuntu,'Helvetica Neue',Arial,sans-serif"
W = 840


def esc(t):
    return html.escape(str(t), quote=True)


def svg(h, body, defs=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{h}" viewBox="0 0 {W} {h}">
<defs>
<linearGradient id="gPanel" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{PANEL2}"/><stop offset="1" stop-color="{BG}"/></linearGradient>
<linearGradient id="gSwoosh" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{SKIN2}"/><stop offset=".55" stop-color="{HAIR}"/><stop offset="1" stop-color="{LINE}"/></linearGradient>
<linearGradient id="gText" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#9cc4f5"/><stop offset="1" stop-color="{SKIN2}"/></linearGradient>
{defs}
</defs>
<style>
.m{{font-family:{MONO}}} .s{{font-family:{SANS}}}
.blink{{animation:b 1.1s steps(1) infinite}}@keyframes b{{50%{{opacity:0}}}}
.fade{{animation:f 1.4s ease-out both}}@keyframes f{{from{{opacity:0}}to{{opacity:1}}}}
.spin{{transform-box:fill-box;transform-origin:center;animation:r 24s linear infinite}}@keyframes r{{to{{transform:rotate(360deg)}}}}
</style>
{body}
</svg>'''


def label(x, y, t, dot=True, color=MID, size=9, anchor="start"):
    d = f'<circle cx="{x+3}" cy="{y-3}" r="3" fill="{SKIN}"/>' if dot else ""
    tx = x + 12 if dot else x
    return d + f'<text x="{tx}" y="{y}" class="m" font-size="{size}" letter-spacing="2" fill="{color}" text-anchor="{anchor}">{esc(t)}</text>'


def window(x, y, w, h, title):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{BG}" stroke="{LINE}"/>'
            f'<circle cx="{x+16}" cy="{y+15}" r="3.5" fill="{LIP}"/>'
            f'<circle cx="{x+28}" cy="{y+15}" r="3.5" fill="{SKIN2}"/>'
            f'<circle cx="{x+40}" cy="{y+15}" r="3.5" fill="{BEARD}"/>'
            f'<text x="{x+w/2}" y="{y+19}" class="m" font-size="9" fill="{SHIRT}" text-anchor="middle">{esc(title)}</text>'
            f'<line x1="{x}" y1="{y+30}" x2="{x+w}" y2="{y+30}" stroke="{LINE}"/>')


def write(name, content):
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(content, encoding="utf-8")
    print("ok", name)


# ------------------------------ estáticos ------------------------------
def divisor():
    body = (f'<line x1="300" y1="12" x2="405" y2="12" stroke="{LINE}"/>'
            f'<line x1="435" y1="12" x2="540" y2="12" stroke="{LINE}"/>'
            f'<rect x="414" y="6" width="12" height="12" transform="rotate(45 420 12)" fill="none" stroke="{SKIN2}"/>'
            f'<circle cx="420" cy="12" r="2" fill="{SKIN}"/>')
    write("divisor.svg", svg(24, body))


def header():
    retrato = json.loads((ROOT / "scripts" / "retrato.json").read_text(encoding="utf-8"))
    art = []
    for i, row in enumerate(retrato):
        spans = "".join(" " if c == " " else f'<tspan fill="{c[1]}">{esc(c[0])}</tspan>' for c in row)
        art.append(f'<text x="572" y="{42+i*8.8:.1f}" class="m" font-size="8" xml:space="preserve">{spans}</text>')
    art = "".join(art)
    plus = "".join(f'<text x="{x}" y="{y}" class="m" font-size="14" fill="{c}">+</text>'
                   for x, y, c in [(520, 52, SHIRT), (800, 70, SKIN2), (548, 220, SHIRT), (470, 120, BEARD)])
    sy = 262
    gap = (W - 80) / (len(VALORES) - 1)
    strip = "".join(
        f'<text x="{40+i*gap:.0f}" y="{sy+24}" class="s" font-size="10" font-weight="700" letter-spacing="3" '
        f'fill="{SKIN if i == len(VALORES)-1 else TEXT}" text-anchor="{"start" if i == 0 else "end" if i == len(VALORES)-1 else "middle"}">{v}</text>'
        for i, v in enumerate(VALORES))
    arrows = "".join(f'<text x="{40+(i+.5)*gap+(8 if i == 0 else -8 if i == len(VALORES)-2 else 0):.0f}" y="{sy+24}" class="m" font-size="11" fill="{SKIN2}" text-anchor="middle">→</text>'
                     for i in range(len(VALORES)-1))
    body = f'''
<clipPath id="c"><rect width="{W}" height="300" rx="12"/></clipPath>
<g clip-path="url(#c)">
<rect width="{W}" height="300" fill="url(#gPanel)"/>
<path d="M500 0 C 430 90, 520 170, 440 262 L {W} 262 L {W} 0 Z" fill="{BG}"/>
<path d="M500 0 C 430 90, 520 170, 440 262 L 470 262 C 545 170, 460 90, 532 0 Z" fill="url(#gSwoosh)"/>
<path d="M{W} 170 C 780 200, 760 240, 700 262 L {W} 262 Z" fill="{HAIR}" opacity=".55"/>
<circle cx="680" cy="150" r="112" fill="none" stroke="{BEARD}" stroke-dasharray="2 6" class="spin"/>
<circle cx="510" cy="200" r="7" fill="none" stroke="{SKIN}"/>
<circle cx="790" cy="30" r="10" fill="none" stroke="{SHIRT}"/>
{plus}
<g class="fade">{art}</g>
<text x="40" y="124" class="s" font-size="46" font-weight="700" fill="{HI}">{esc(NOME.split()[0])} <tspan fill="url(#gText)">{esc(" ".join(NOME.split()[1:]))}</tspan></text>
<rect x="42" y="142" width="46" height="3" rx="1.5" fill="{SKIN}"/>
<text x="40" y="176" class="s" font-size="17" fill="{TEXT}">{esc(SUBTITULO)}</text>
<text x="40" y="206" class="m" font-size="12" fill="{MID}"><tspan fill="{SKIN2}">◎</tspan> {esc(LOCAL)}</text>
<rect y="{sy}" width="{W}" height="38" fill="{LINE}"/>
{strip}{arrows}
</g>'''
    write("header.svg", svg(300, body))


def manifesto():
    h = 200
    bars = [(150, HI), (110, SHIRT), (180, SKIN2), (80, SHIRT), (130, MID)]
    code = "".join(
        f'<rect x="{530 + (12 if i in (1, 2) else 0)}" y="{88+i*16}" width="{w}" height="6" rx="3" fill="{c}" opacity="{.7 if c == SHIRT else 1}"/>'
        for i, (w, c) in enumerate(bars))
    body = f'''
<rect x=".5" y=".5" width="{W-1}" height="{h-1}" rx="12" fill="url(#gPanel)" stroke="{LINE}"/>
<rect x="24" y="28" width="3" height="{h-56}" rx="1.5" fill="{SKIN2}"/>
<circle cx="25.5" cy="100" r="6" fill="{BG}" stroke="{SKIN}"/>
{label(48, 50, "MANIFESTO", color=SKIN2, size=10)}
<text x="48" y="80" class="s" font-size="14" fill="{TEXT}">{esc(MANIFESTO_LINHA)}</text>
<text x="46" y="122" class="s" font-size="34" font-weight="800" letter-spacing="1" fill="{HI}">{esc(MANIFESTO_TITULO[0])}</text>
<text x="46" y="160" class="s" font-size="34" font-weight="800" letter-spacing="1" fill="url(#gText)">{esc(MANIFESTO_TITULO[1])}</text>
<circle cx="478" cy="44" r="12" fill="none" stroke="{SHIRT}"/>
<circle cx="478" cy="44" r="6" fill="none" stroke="{SKIN2}"/>
<circle cx="470" cy="166" r="6" fill="none" stroke="{BEARD}"/>
{window(505, 30, 305, 140, "")}
<rect x="555" y="38" width="80" height="16" rx="8" fill="{LINE}"/>
<text x="595" y="49" class="m" font-size="8.5" fill="{TEXT}" text-anchor="middle">Pedido.java</text>
<text x="670" y="49" class="m" font-size="8.5" fill="{SHIRT}" text-anchor="middle">App.vue</text>
{code.replace('y="88', 'y="76').replace('y="104', 'y="92').replace('y="120', 'y="108').replace('y="136', 'y="124').replace('y="152', 'y="140')}
<polyline points="680,148 710,128 735,138 760,104 790,112" fill="none" stroke="{SKIN2}" stroke-width="2"/>
<circle cx="760" cy="104" r="4" fill="{SKIN}"/>
'''
    write("manifesto.svg", svg(h, body))


def stack():
    icons = load_icons()
    h = 58 + len(STACK) * 92
    body = [f'<rect x=".5" y=".5" width="{W-1}" height="{h-1}" rx="12" fill="{PANEL}" stroke="{LINE}"/>',
            window(14, 14, W - 28, h - 28, "turco / toolkit")]
    y = 66
    for name, items in STACK:
        body.append(label(36, y + 26, name, color=MID, size=8.5))
        for i, (k, nm) in enumerate(items):
            x = 210 + i * 76
            body.append(f'<rect x="{x}" y="{y}" width="46" height="46" rx="10" fill="{PANEL2}" stroke="{LINE}"/>')
            if k in icons:
                body.append(f'<g transform="translate({x+11},{y+11})"><path d="{icons[k]}" fill="{TEXT}"/></g>')
            body.append(f'<text x="{x+23}" y="{y+62}" class="m" font-size="8.5" fill="{MID}" text-anchor="middle">{esc(nm)}</text>')
        y += 92
    write("stack.svg", svg(h, "\n".join(body)))


def load_icons():
    return json.loads((ROOT / "scripts" / "icones.json").read_text())


def principios():
    h = 130
    glyph = {
        "code": f'<path d="M-6 -5 L-11 0 L-6 5 M6 -5 L11 0 L6 5 M2 -7 L-2 7" stroke="{BG}" stroke-width="2" fill="none" stroke-linecap="round"/>',
        "bars": "".join(f'<rect x="{-9+i*6.5}" y="{6-hh}" width="4" height="{hh}" rx="1" fill="{BG}"/>' for i, hh in enumerate([5, 9, 13])),
        "layers": f'<path d="M0 -8 L10 -3 L0 2 L-10 -3 Z" fill="{BG}"/><path d="M-10 2 L0 7 L10 2" stroke="{BG}" stroke-width="2" fill="none"/>',
    }
    cores = [SKIN, SKIN2, LIP]
    colw = (W - 80) / 3
    body = []
    for i, (g, t) in enumerate(PRINCIPIOS):
        cx = 40 + i * colw + colw / 2
        body.append(f'<rect x="{cx-20}" y="22" width="40" height="40" rx="11" fill="{cores[i]}"/><g transform="translate({cx},42) scale(1.25)">{glyph[g]}</g>')
        body.append(f'<text x="{cx}" y="92" class="s" font-size="13" font-weight="700" letter-spacing="2" fill="{HI}" text-anchor="middle">{esc(t)}</text>')
        body.append(f'<rect x="{cx-13}" y="104" width="26" height="2" rx="1" fill="{cores[i]}"/>')
        if i:
            body.append(f'<line x1="{40+i*colw}" y1="30" x2="{40+i*colw}" y2="100" stroke="{LINE}"/>')
    write("principios.svg", svg(h, "\n".join(body)))


def contato():
    h = 170
    body = f'''
<clipPath id="c"><rect width="{W}" height="{h}" rx="12"/></clipPath>
<g clip-path="url(#c)">
<rect width="{W}" height="{h}" fill="url(#gPanel)"/>
<path d="M0 {h} C 120 120, 220 160, 330 {h} Z" fill="url(#gSwoosh)" opacity=".85"/>
<path d="M{W} 0 C 760 50, 820 100, 740 {h} L {W} {h} Z" fill="url(#gSwoosh)" opacity=".6"/>
<circle cx="70" cy="46" r="7" fill="none" stroke="{SHIRT}"/>
<circle cx="760" cy="120" r="5" fill="none" stroke="{SKIN}"/>
<text x="{W/2}" y="52" class="m" font-size="16" fill="{SKIN}" text-anchor="middle">&lt;/&gt;</text>
<text x="{W/2}" y="82" class="m" font-size="10" letter-spacing="3" fill="{MID}" text-anchor="middle">SEU PRÓXIMO PROJETO</text>
<text x="{W/2}" y="126" class="s" font-size="32" font-weight="700" fill="{HI}" text-anchor="middle">Bora construir algo <tspan fill="url(#gText)">junto?</tspan></text>
</g>
<rect x=".5" y=".5" width="{W-1}" height="{h-1}" rx="12" fill="none" stroke="{LINE}"/>'''
    write("contato.svg", svg(h, body))
    icons = load_icons()
    for k, _, nome in CONTATO:
        ic = f'''<svg xmlns="http://www.w3.org/2000/svg" width="56" height="56" viewBox="0 0 56 56">
<circle cx="28" cy="28" r="27" fill="{PANEL2}" stroke="{SKIN2}"/>
<g transform="translate(17,17) scale(.9167)"><path d="{icons[k]}" fill="{SKIN}"/></g>
</svg>'''
        write(f"icon-{nome}.svg", ic)


# ------------------------------ dados ------------------------------
def gql(query, token):
    req = urllib.request.Request("https://api.github.com/graphql",
                                 data=json.dumps({"query": query}).encode(),
                                 headers={"Authorization": f"bearer {token}", "User-Agent": "perfil-script"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.load(r)
    if "errors" in data:
        raise RuntimeError(data["errors"])
    return data["data"]


CAL = "contributionCalendar { totalContributions weeks { contributionDays { contributionCount date } } }"


def dados_github(token, hoje):
    u = gql('{ user(login: "%s") { createdAt contributionsCollection { %s } } }' % (USER, CAL), token)["user"]
    ano0 = int(u["createdAt"][:4])
    partes = ['y%d: contributionsCollection(from: "%d-01-01T00:00:00Z", to: "%d-12-31T23:59:59Z") { %s }' % (a, a, a, CAL)
              for a in range(ano0, hoje.year + 1)]
    anos = gql('{ user(login: "%s") { %s } }' % (USER, " ".join(partes)), token)["user"]
    todos = {}
    for v in anos.values():
        for w in v["contributionCalendar"]["weeks"]:
            for d in w["contributionDays"]:
                todos[d["date"]] = d["contributionCount"]
    todos = sorted((k, n) for k, n in todos.items() if k <= hoje.isoformat())
    # repositórios (paginado): estrelas + linguagens
    langs, estrelas, cursor = {}, 0, None
    while True:
        after = ', after: "%s"' % cursor if cursor else ""
        r = gql('{ user(login: "%s") { repositories(ownerAffiliations: OWNER, isFork: false, first: 100, privacy: PUBLIC%s) '
                '{ pageInfo { hasNextPage endCursor } nodes { stargazerCount languages(first: 10) { edges { size node { name } } } } } } }'
                % (USER, after), token)["user"]["repositories"]
        for repo in r["nodes"]:
            estrelas += repo["stargazerCount"]
            for e in repo["languages"]["edges"]:
                langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
        if not r["pageInfo"]["hasNextPage"]:
            break
        cursor = r["pageInfo"]["endCursor"]
    ult = u["contributionsCollection"]["contributionCalendar"]
    return {"todos": todos,
            "ano": [(d["date"], d["contributionCount"]) for w in ult["weeks"] for d in w["contributionDays"]],
            "total_ano": ult["totalContributions"], "langs": langs, "estrelas": estrelas}


def dados_demo(hoje):
    random.seed(7)
    start = dt.date(2024, 1, 24)
    todos = []
    for i in range((hoje - start).days + 1):
        d = start + dt.timedelta(days=i)
        ativo = d >= dt.date(2025, 3, 31) or random.random() < .5
        todos.append((d.isoformat(), random.choice([1, 2, 3, 5, 8, 12]) if ativo else 0))
    ini = hoje - dt.timedelta(days=364 + (hoje.weekday() + 1) % 7)
    ano = [x for x in todos if x[0] >= ini.isoformat()]
    return {"todos": todos, "ano": ano, "total_ano": sum(n for _, n in ano),
            "langs": {"JavaScript": 52, "TypeScript": 18, "Java": 14, "Vue": 9, "CSS": 5, "HTML": 2}, "estrelas": 154}


MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def fmt_data(iso):
    d = dt.date.fromisoformat(iso)
    return f"{d.day} {MESES[d.month-1]} {d.year}"


def sequencias(days):
    rec = run = 0
    rec_ini = ini = None
    for k, n in days:
        if n:
            if run == 0:
                ini = k
            run += 1
            if run > rec:
                rec, rec_ini = run, ini
        else:
            run = 0
    atual, atual_ini = 0, None
    for i, (k, n) in enumerate(reversed(days)):
        if n:
            atual += 1
            atual_ini = k
        elif i == 0:
            continue  # hoje ainda sem commit não zera
        else:
            break
    return atual, atual_ini, rec, rec_ini


def num(n):
    return f"{n:,}".replace(",", ".")


def atividade(d, agora):
    h = 360
    total = sum(n for _, n in d["todos"])
    atual, a_ini, rec, r_ini = sequencias(d["todos"])
    body = [f'<rect x=".5" y=".5" width="{W-1}" height="{h-1}" rx="12" fill="{PANEL}" stroke="{LINE}"/>']
    tiles = [("CONTRIBUIÇÕES", num(d["total_ano"]), "nos últimos 12 meses"),
             ("ESTRELAS", num(d["estrelas"]), "nos repositórios públicos"),
             ("SEQUÊNCIA ATUAL", f"{atual} dias", "desde " + fmt_data(a_ini) if a_ini else "—")]
    tw = (W - 48 - 2 * 14) / 3
    cores = [SKIN, SKIN2, LIP]
    for i, (t, n, s) in enumerate(tiles):
        x = 24 + i * (tw + 14)
        body.append(f'<rect x="{x}" y="24" width="{tw}" height="88" rx="10" fill="{BG}" stroke="{LINE}"/>')
        body.append(f'<rect x="{x}" y="24" width="4" height="88" rx="2" fill="{cores[i]}"/>')
        body.append(f'<text x="{x+20}" y="48" class="m" font-size="10" letter-spacing="2" fill="{MID}">{esc(t)}</text>')
        body.append(f'<text x="{x+20}" y="82" class="s" font-size="28" font-weight="700" fill="{HI}">{esc(n)}</text>')
        body.append(f'<text x="{x+20}" y="101" class="m" font-size="10" fill="{SKIN}">{esc(s)}</text>')

    days = d["ano"]
    body.append(f'<text x="64" y="146" class="m" font-size="10" letter-spacing="2" fill="{MID}">ÚLTIMOS 12 MESES</text>')
    body.append(f'<text x="{W-64}" y="146" class="m" font-size="11" fill="{SKIN}" text-anchor="end">recorde: {rec} dias seguidos</text>')
    nz = sorted(n for _, n in days if n)
    q = [nz[int(len(nz) * p)] for p in (.25, .5, .75)] if nz else [1, 2, 3]
    cell, gap = 10, 3
    x0, y0 = 64, 176
    first = dt.date.fromisoformat(days[0][0])
    off = (first.weekday() + 1) % 7
    ultimo = None
    pos = {}
    for i, (ds, n) in enumerate(days):
        k = i + off
        col, row = k // 7, k % 7
        lvl = 0 if n == 0 else 1 if n <= q[0] else 2 if n <= q[1] else 3 if n <= q[2] else 4
        pos[(col, row)] = lvl
        x, y = x0 + col * (cell + gap), y0 + row * (cell + gap)
        dd = dt.date.fromisoformat(ds)
        if dd.day <= 7 and row == 0 and dd.month != ultimo:
            ultimo = dd.month
            body.append(f'<text x="{x}" y="{y0-8}" class="m" font-size="9" fill="{MID}">{MESES[dd.month-1]}</text>')
    # caminho em zigue-zague (coluna desce, próxima sobe) por onde a cobrinha passa
    ncol = max(c for c, _ in pos) + 1
    trajeto = []
    for c in range(ncol):
        rows_ = range(7) if c % 2 == 0 else range(6, -1, -1)
        trajeto += [(c, r) for r in rows_]
    passo = 0.055
    D = len(trajeto) * passo + 3  # +3s de pausa com a grade cheia
    for idx, (c, r) in enumerate(trajeto):
        if (c, r) not in pos:
            continue
        x, y = x0 + c * (cell + gap), y0 + r * (cell + gap)
        lvl = pos[(c, r)]
        body.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2" fill="{LEVELS[0]}"/>')
        if lvl:
            t = (idx * passo + .15) / D
            body.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2" fill="{LEVELS[lvl]}">'
                        f'<animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;{t:.4f};{t+.002:.4f};.985;1" dur="{D:.2f}s" repeatCount="indefinite"/></rect>')
    pts = " L".join(f"{x0 + c*(cell+gap) + cell/2:.0f},{y0 + r*(cell+gap) + cell/2:.0f}" for c, r in trajeto)
    body.append(f'<path id="trilha" d="M{pts}" fill="none"/>')
    vis = len(trajeto) * passo / D
    for k, (tam, cor) in enumerate([(10, "#cfe2fb"), (10, "#9cc4f5"), (9, SKIN), (9, SKIN), (8, SKIN2), (7, SKIN2)]):
        body.append(f'<rect x="{-tam/2}" y="{-tam/2}" width="{tam}" height="{tam}" rx="2" fill="{cor}" opacity="0">'
                    f'<animateMotion dur="{D:.2f}s" repeatCount="indefinite" begin="{k*passo:.3f}s" keyPoints="0;1;1" keyTimes="0;{vis:.4f};1" calcMode="linear"><mpath href="#trilha" xlink:href="#trilha"/></animateMotion>'
                    f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;{vis:.4f};{vis+.001:.4f};1" dur="{D:.2f}s" begin="{k*passo:.3f}s" repeatCount="indefinite"/></rect>')

    ly = 290
    tot = sum(d["langs"].values()) or 1
    top = sorted(d["langs"].items(), key=lambda kv: -kv[1])[:5]
    resto = tot - sum(v for _, v in top)
    if resto > 0:
        top.append(("Outras", resto))
    bw, x = W - 128, 64
    for i, (nm, v) in enumerate(top):
        w = max(4, bw * v / tot - 4)
        body.append(f'<rect x="{x:.1f}" y="{ly}" width="{w:.1f}" height="8" rx="4" fill="{LANG_SHADES[i]}"/>')
        x += w + 4
    lx = 64
    for i, (nm, v) in enumerate(top):
        pct = f"{round(100*v/tot)}%"
        body.append(f'<circle cx="{lx+4}" cy="{ly+30}" r="4" fill="{LANG_SHADES[i]}"/>')
        body.append(f'<text x="{lx+14}" y="{ly+34}" class="m" font-size="11" fill="{TEXT}">{esc(nm)} <tspan fill="{MID}">{pct}</tspan></text>')
        lx += 14 + (len(nm) + len(pct) + 1) * 6.7 + 22
    write("atividade.svg", svg(h, "\n".join(body)))


# ------------------------------ paleta no 3D ------------------------------
RAMP = ["#131920", "#19212b", "#16325c", "#1f4b8f", "#2f6bc4", "#4f8fe8", "#8db8f2", "#c4cbd4", "#e8edf3"]
PALETA = {c.lower() for c in [BG, PANEL, PANEL2, LINE, SHIRT, MID, TEXT, HI, SKIN, SKIN2, LIP, HAIR, BEARD] + LEVELS + RAMP}


def lum(hx):
    r, g, b = (int(hx[i:i+2], 16) for i in (0, 2, 4))
    return .2126 * r + .7152 * g + .0722 * b


def para_paleta(path):
    txt = Path(path).read_text(encoding="utf-8")

    def conv(m):
        hx = m.group(1).lower()
        if len(hx) == 3:
            hx = "".join(c * 2 for c in hx)
        if "#" + hx in PALETA:
            return "#" + hx
        L = lum(hx)
        return min(RAMP, key=lambda c: abs(lum(c[1:]) - L))
    txt = re.sub(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b", conv, txt)
    Path(path).write_text(txt, encoding="utf-8")
    print("paleta ok", path)


if __name__ == "__main__":
    if "--cinza" in sys.argv or "--paleta" in sys.argv:
        flag = "--cinza" if "--cinza" in sys.argv else "--paleta"
        for p in sys.argv[sys.argv.index(flag) + 1:]:
            if Path(p).exists():
                para_paleta(p)
        sys.exit()
    agora = dt.datetime.now(dt.timezone(dt.timedelta(hours=-3)))
    for f in ["lei-do-dia.svg"]:
        (OUT / f).unlink(missing_ok=True)
    divisor(); header(); manifesto(); stack(); principios(); contato()
    token = os.environ.get("GITHUB_TOKEN")
    dados = dados_demo(agora.date()) if ("--demo" in sys.argv or not token) else dados_github(token, agora.date())
    atividade(dados, agora)
