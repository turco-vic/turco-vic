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
SUBTITULO = "Full Stack · Java · Spring · React · Vue"
LOCAL = "Sousas · Campinas, SP"
VALORES = ["RESOLVER", "ENTREGAR", "APRENDER", "COLABORAR", "EVOLUIR"]

MANIFESTO_LINHA = "Bom software nasce de entender o problema."
MANIFESTO_TITULO = ("CÓDIGO QUE", "RESOLVE.")
MANIFESTO_TEXTO = [
    "Escuto, desenho, codifico e entrego.",
    "Front, back e deploy no mesmo fluxo,",
    "pra virar resultado de verdade.",
]

PRINCIPIOS = [
    ("code", "CÓDIGO LEGÍVEL",
     ["Escrevo pensando em quem vai", "manter depois. Nome claro,", "função pequena, zero mágica."]),
    ("bars", "ENTREGA QUE FUNCIONA",
     ["Feito e no ar vale mais que", "perfeito na gaveta. Itero", "rápido e meço o resultado."]),
    ("layers", "PONTA A PONTA",
     ["Do Figma ao deploy: interface,", "API, banco e documentação", "no mesmo raciocínio."]),
]
PRINCIPIOS_RODAPE = "CONSTRUINDO JUNTO, COM FOCO EM RESULTADO"

STACK = [
    ("FRONT-END", [("siJavascript", "JavaScript"), ("siTypescript", "TypeScript"), ("siReact", "React"),
                   ("siNextdotjs", "Next.js"), ("siVuedotjs", "Vue"), ("siTailwindcss", "Tailwind"),
                   ("siExpo", "Expo")]),
    ("BACK-END & BANCO", [("siOpenjdk", "Java"), ("siSpringboot", "Spring"), ("siNodedotjs", "Node.js"),
                          ("siExpress", "Express"), ("siPostgresql", "Postgres"), ("siMysql", "MySQL")]),
    ("FERRAMENTAS", [("siGit", "Git"), ("siGithub", "GitHub"), ("siIntellijidea", "IntelliJ"),
                     ("siFigma", "Figma"), ("siPostman", "Postman"), ("siSwagger", "Swagger"),
                     ("siJira", "Jira"), ("siVercel", "Vercel")]),
]

CONTATO = ["in/enzoturcovic", "@turco.vic", "github/turco-vic"]

# (título, 3 linhas de explicação, linhas do "na prática")
LEIS = [
    ("KISS", ["Keep it simple. A solução mais simples", "que resolve é quase sempre a certa.", "Complexidade é custo, não mérito."],
     ["// antes: 4 camadas, 2 patterns", "// depois: 1 função de 12 linhas", "✓ mesmo resultado"]),
    ("DRY", ["Don't repeat yourself. Cada regra", "do negócio deve morar em um só lugar.", "Duplicou duas vezes? Extraia."],
     ["calcularFrete() em 3 telas", "→ FreteService.calcular()", "✓ 1 lugar pra corrigir"]),
    ("YAGNI", ["You aren't gonna need it. Não construa", "hoje o que talvez precise amanhã.", "Futuro imaginado não é requisito."],
     ["- suporte a 5 moedas", "- plugin system", "+ só o que o cliente pediu"]),
    ("LEI DE CONWAY", ["Sistemas copiam a estrutura de", "comunicação de quem os constrói.", "Time dividido gera código dividido."],
     ["time front  ↔  time back", "      ↓", "API cheia de remendo"]),
    ("LEI DE BROOKS", ["Colocar mais gente num projeto", "atrasado deixa ele mais atrasado.", "Comunicação também custa tempo."],
     ["devs: 3 → 6", "conversas: 3 → 15", "prazo: ↑"]),
    ("LEI DE HOFSTADTER", ["Sempre demora mais do que você", "espera, mesmo considerando a", "Lei de Hofstadter."],
     ["estimativa: 2h", "real: 5h", "próxima estimativa: 2h ¯\\_(ツ)_/¯"]),
    ("LEI DE MURPHY", ["Se algo pode dar errado, vai dar.", "Valide entrada, trate erro e", "nunca confie em 'isso nunca acontece'."],
     ["if (pedido == null)", "  throw new NotFound()", "✓ dorme tranquilo"]),
    ("REGRA DO ESCOTEIRO", ["Deixe o código um pouco melhor", "do que encontrou. Um nome melhor", "por commit já muda o projeto."],
     ["- int x = calc(a, b);", "+ int total = somar(itens);", "✓ 1 melhoria por PR"]),
    ("PRINCÍPIO DE PARETO", ["80% dos problemas vêm de 20%", "das causas. Ache os 20% antes", "de sair otimizando tudo."],
     ["endpoints lentos: 40", "responsáveis pelo atraso: 3", "→ comece por esses 3"]),
    ("LEI DE GALL", ["Todo sistema complexo que funciona", "nasceu de um sistema simples", "que funcionava."],
     ["v1: CRUD que funciona", "v2: + relatórios", "v3: + integrações"]),
    ("LEI DE POSTEL", ["Seja conservador no que envia e", "liberal no que aceita. APIs", "tolerantes quebram menos."],
     ["aceita: \" 12.345-678 \"", "normaliza: 12345678", "responde: formato fixo"]),
    ("LEI DE HYRUM", ["Com usuários suficientes, todo", "comportamento observável da sua", "API vira dependência de alguém."],
     ["// 'só mudei a ordem do JSON'", "// 3 integrações quebradas", "→ versione a API"]),
    ("LEI DE GOODHART", ["Quando uma métrica vira meta,", "ela deixa de ser boa métrica.", "Cobertura 100% não é qualidade."],
     ["meta: 100% coverage", "teste: assertTrue(true)", "✗ número bonito, bug vivo"]),
    ("LEI DE KERNIGHAN", ["Depurar é duas vezes mais difícil", "que escrever. Código esperto demais", "é impossível de depurar."],
     ["return a?b?c:d:e?f:g;", "→ if / else com nomes", "✓ você do futuro agradece"]),
    ("LEI DE LINUS", ["Com olhos suficientes, todo bug", "é raso. Code review e PR", "pequeno pegam o que você não vê."],
     ["PR: +1.200 linhas  → 'LGTM'", "PR: +80 linhas     → 3 bugs", "✓ PR pequeno"]),
    ("RESPONSABILIDADE ÚNICA", ["Uma classe, um motivo pra mudar.", "Se o nome tem 'E' ou 'Manager',", "provavelmente faz coisa demais."],
     ["PedidoEEmailManager", "→ PedidoService", "→ EmailService"]),
    ("FAIL FAST", ["Falhe cedo e alto. Erro detectado", "na entrada custa minutos; em", "produção, custa o fim de semana."],
     ["@Valid @RequestBody", "→ 400 na hora", "✗ não 500 três telas depois"]),
    ("LEI DE PARKINSON", ["O trabalho se expande até ocupar", "todo o tempo disponível. Prazo", "curto e escopo claro ajudam."],
     ["tarefa: 1 dia de prazo", "feito em: 1 dia", "tarefa igual, 1 semana: 1 semana"]),
    ("MENOR ESPANTO", ["O sistema deve fazer o que o", "usuário espera. Surpresa em", "software quase sempre é bug."],
     ["botão 'Salvar'", "✗ salva e envia e-mail", "✓ só salva"]),
    ("NAVALHA DE OCCAM", ["Entre duas explicações pro bug,", "comece pela mais simples. Quase", "sempre é a variável de ambiente."],
     ["hipótese 1: bug na JVM", "hipótese 2: .env errado", "→ era o .env"]),
    ("REGRA 90-90", ["Os primeiros 90% do código levam", "90% do tempo. Os outros 10%", "levam os outros 90%."],
     ["feature: 90% pronta", "faltam: validação, erro, deploy", "→ estime o último 10% também"]),
    ("LEI DE DEMETER", ["Fale só com seus vizinhos. Cadeia", "de pontos longa é acoplamento", "esperando pra quebrar."],
     ["pedido.getCliente()", "  .getEndereco().getCidade()", "→ pedido.cidadeEntrega()"]),
]
# =====================================================================

# paleta — tudo derivado do cinza da camisa (#555b5d)
BG, PANEL, PANEL2, LINE = "#111415", "#161a1b", "#1c2122", "#2b3133"
SHIRT, MID, TEXT, HI = "#555b5d", "#8a9194", "#c3c8ca", "#e7eaeb"
LEVELS = ["#1f2425", "#3a4042", "#555b5d", "#8a9194", "#c3c8ca"]
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
SANS = "'Segoe UI',-apple-system,Ubuntu,'Helvetica Neue',Arial,sans-serif"
W = 840


def esc(t):
    return html.escape(str(t), quote=True)


def svg(h, body, defs=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}">
<defs>
<linearGradient id="gPanel" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{PANEL2}"/><stop offset="1" stop-color="{BG}"/></linearGradient>
<linearGradient id="gSwoosh" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{SHIRT}"/><stop offset="1" stop-color="{LINE}"/></linearGradient>
<linearGradient id="gText" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{MID}"/><stop offset="1" stop-color="{HI}"/></linearGradient>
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
    d = f'<circle cx="{x+3}" cy="{y-3}" r="3" fill="{TEXT}"/>' if dot else ""
    tx = x + 12 if dot else x
    return d + f'<text x="{tx}" y="{y}" class="m" font-size="{size}" letter-spacing="2" fill="{color}" text-anchor="{anchor}">{esc(t)}</text>'


def window(x, y, w, h, title):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{BG}" stroke="{LINE}"/>'
            f'<circle cx="{x+16}" cy="{y+15}" r="3.5" fill="{SHIRT}"/>'
            f'<circle cx="{x+28}" cy="{y+15}" r="3.5" fill="{SHIRT}"/>'
            f'<circle cx="{x+40}" cy="{y+15}" r="3.5" fill="{LINE}"/>'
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
            f'<rect x="414" y="6" width="12" height="12" transform="rotate(45 420 12)" fill="none" stroke="{SHIRT}"/>'
            f'<circle cx="420" cy="12" r="2" fill="{MID}"/>')
    write("divisor.svg", svg(24, body))


def header():
    retrato = (ROOT / "scripts" / "retrato.txt").read_text(encoding="utf-8").splitlines()
    art = "".join(
        f'<text x="580" y="{46+i*7.2:.1f}" class="m" font-size="6.4" fill="{MID}" xml:space="preserve">{esc(l)}</text>'
        for i, l in enumerate(retrato))
    plus = "".join(f'<text x="{x}" y="{y}" class="m" font-size="14" fill="{SHIRT}">+</text>'
                   for x, y in [(520, 52), (800, 70), (548, 220), (470, 120)])
    strip_y = 262
    gap = (W - 80) / (len(VALORES) - 1)
    strip = "".join(
        f'<text x="{40+i*gap:.0f}" y="{strip_y+24}" class="s" font-size="10" font-weight="700" letter-spacing="3" fill="{TEXT}" text-anchor="{"start" if i == 0 else "end" if i == len(VALORES)-1 else "middle"}">{v}</text>'
        for i, v in enumerate(VALORES))
    dots = "".join(f'<circle cx="{40+(i+.5)*gap:.0f}" cy="{strip_y+20}" r="2" fill="{MID}"/>' for i in range(len(VALORES)-1))
    body = f'''
<clipPath id="c"><rect width="{W}" height="300" rx="12"/></clipPath>
<g clip-path="url(#c)">
<rect width="{W}" height="300" fill="url(#gPanel)"/>
<path d="M500 0 C 430 90, 520 170, 440 262 L {W} 262 L {W} 0 Z" fill="{BG}"/>
<path d="M500 0 C 430 90, 520 170, 440 262 L 470 262 C 545 170, 460 90, 532 0 Z" fill="url(#gSwoosh)" opacity=".9"/>
<path d="M{W} 170 C 780 200, 760 240, 700 262 L {W} 262 Z" fill="{LINE}" opacity=".6"/>
<circle cx="680" cy="150" r="112" fill="none" stroke="{LINE}" stroke-dasharray="2 6" class="spin"/>
<circle cx="510" cy="200" r="7" fill="none" stroke="{MID}"/>
<circle cx="790" cy="30" r="10" fill="none" stroke="{SHIRT}"/>
{plus}
<g class="fade">{art}</g>
<text x="40" y="44" class="m" font-size="10" fill="{SHIRT}">turco-vic / README.md</text>
<text x="40" y="128" class="s" font-size="44" font-weight="700" fill="{HI}">{esc(NOME.split()[0])} <tspan fill="url(#gText)">{esc(" ".join(NOME.split()[1:]))}</tspan></text>
<rect x="42" y="144" width="46" height="3" rx="1.5" fill="{MID}"/>
<text x="40" y="176" class="s" font-size="15" fill="{TEXT}">{esc(SUBTITULO)}</text>
<text x="40" y="204" class="m" font-size="11" fill="{SHIRT}">◎ {esc(LOCAL)}</text>
<text x="40" y="228" class="m" font-size="11" fill="{MID}">$ disponível pra trocar ideia <tspan class="blink" fill="{HI}">█</tspan></text>
<rect y="{strip_y}" width="{W}" height="38" fill="{LINE}"/>
{strip}{dots}
</g>'''
    write("header.svg", svg(300, body))


def manifesto():
    h = 240
    bars = [(150, HI), (110, SHIRT), (180, SHIRT), (80, SHIRT), (130, MID)]
    code = "".join(
        f'<rect x="{530 + (12 if i in (1, 2) else 0)}" y="{88+i*16}" width="{w}" height="6" rx="3" fill="{c}" opacity="{1 if c != SHIRT else .7}"/>'
        for i, (w, c) in enumerate(bars))
    body = f'''
<rect x=".5" y=".5" width="{W-1}" height="{h-1}" rx="12" fill="url(#gPanel)" stroke="{LINE}"/>
<rect x="24" y="28" width="3" height="{h-56}" rx="1.5" fill="{SHIRT}"/>
<circle cx="25.5" cy="128" r="6" fill="{BG}" stroke="{MID}"/>
{label(48, 46, "MANIFESTO", color=MID)}
<text x="48" y="74" class="s" font-size="13" fill="{TEXT}">{esc(MANIFESTO_LINHA)}</text>
<text x="46" y="114" class="s" font-size="32" font-weight="800" letter-spacing="1" fill="{HI}">{esc(MANIFESTO_TITULO[0])}</text>
<text x="46" y="150" class="s" font-size="32" font-weight="800" letter-spacing="1" fill="url(#gText)">{esc(MANIFESTO_TITULO[1])}</text>
<rect x="48" y="162" width="70" height="3" rx="1.5" fill="{MID}"/>
''' + "".join(f'<text x="48" y="{186+i*16}" class="s" font-size="11.5" fill="{MID}">{esc(t)}</text>' for i, t in enumerate(MANIFESTO_TEXTO)) + f'''
<circle cx="478" cy="44" r="12" fill="none" stroke="{SHIRT}"/>
<circle cx="478" cy="44" r="6" fill="none" stroke="{MID}"/>
<circle cx="470" cy="206" r="6" fill="none" stroke="{SHIRT}"/>
{window(505, 36, 305, 170, "")}
<rect x="555" y="44" width="80" height="16" rx="8" fill="{LINE}"/>
<text x="595" y="55" class="m" font-size="8.5" fill="{TEXT}" text-anchor="middle">Pedido.java</text>
<text x="670" y="55" class="m" font-size="8.5" fill="{SHIRT}" text-anchor="middle">App.vue</text>
{code}
<polyline points="680,160 710,140 735,150 760,118 790,126" fill="none" stroke="{MID}" stroke-width="2"/>
<circle cx="760" cy="118" r="4" fill="{HI}"/>
<rect x="530" y="168" width="110" height="14" rx="7" fill="none" stroke="{MID}"/>
<text x="520" y="198" class="m" font-size="7.5" letter-spacing="1.5" fill="{SHIRT}">ENTENDE · DESENHA · CONSTRÓI · ENTREGA</text>
<text x="796" y="198" class="m" font-size="7.5" letter-spacing="1.5" fill="{HI}" text-anchor="end">NO AR</text>
'''
    write("manifesto.svg", svg(h, body))


def stack():
    icons = json.loads(os.environ.get("ICONS_JSON", "{}")) or load_icons()
    rows = len(STACK)
    h = 58 + rows * 92
    body = [f'<rect x=".5" y=".5" width="{W-1}" height="{h-1}" rx="12" fill="{PANEL}" stroke="{LINE}"/>',
            window(14, 14, W - 28, h - 28, "turco / toolkit")]
    y = 66
    for name, items in STACK:
        body.append(label(36, y + 26, name, color=MID, size=8.5))
        for i, (k, nm) in enumerate(items):
            x = 210 + i * 76
            body.append(f'<rect x="{x}" y="{y}" width="46" height="46" rx="10" fill="{PANEL2}" stroke="{LINE}"/>')
            if k in icons:
                body.append(f'<g transform="translate({x+11},{y+11}) scale(1)"><path d="{icons[k]}" fill="{TEXT}"/></g>')
            body.append(f'<text x="{x+23}" y="{y+62}" class="m" font-size="8.5" fill="{SHIRT}" text-anchor="middle">{esc(nm)}</text>')
        y += 92
    write("stack.svg", svg(h, "\n".join(body)))


def load_icons():
    p = ROOT / "scripts" / "icones.json"
    return json.loads(p.read_text()) if p.exists() else {}


def principios():
    h = 250
    glyph = {
        "code": f'<path d="M-6 -5 L-11 0 L-6 5 M6 -5 L11 0 L6 5 M2 -7 L-2 7" stroke="{BG}" stroke-width="2" fill="none" stroke-linecap="round"/>',
        "bars": "".join(f'<rect x="{-9+i*6.5}" y="{6-hh}" width="4" height="{hh}" rx="1" fill="{BG}"/>' for i, hh in enumerate([5, 9, 13])),
        "layers": f'<path d="M0 -8 L10 -3 L0 2 L-10 -3 Z" fill="{BG}"/><path d="M-10 2 L0 7 L10 2" stroke="{BG}" stroke-width="2" fill="none"/>',
    }
    colw = (W - 80) / 3
    body = []
    for i, (g, t, lines) in enumerate(PRINCIPIOS):
        x = 40 + i * colw + 20
        body.append(f'<rect x="{x}" y="24" width="26" height="3" rx="1.5" fill="{MID}"/>')
        body.append(f'<rect x="{x}" y="46" width="30" height="30" rx="8" fill="{TEXT}"/><g transform="translate({x+15},61)">{glyph[g]}</g>')
        body.append(f'<text x="{x}" y="104" class="s" font-size="11" font-weight="700" letter-spacing="2" fill="{HI}">{esc(t)}</text>')
        body.append(f'<rect x="{x}" y="112" width="26" height="2" rx="1" fill="{SHIRT}"/>')
        for j, l in enumerate(lines):
            body.append(f'<text x="{x}" y="{136+j*16}" class="s" font-size="11" fill="{MID}">{esc(l)}</text>')
        if i:
            body.append(f'<line x1="{40+i*colw}" y1="40" x2="{40+i*colw}" y2="180" stroke="{LINE}"/>')
    body.append(f'<line x1="120" y1="222" x2="250" y2="222" stroke="{LINE}"/><line x1="590" y1="222" x2="720" y2="222" stroke="{LINE}"/>')
    body.append(f'<text x="{W/2}" y="226" class="m" font-size="8.5" letter-spacing="2.5" fill="{SHIRT}" text-anchor="middle">{esc(PRINCIPIOS_RODAPE)}</text>')
    write("principios.svg", svg(h, "\n".join(body)))


def contato():
    h = 240
    pills = ""
    pw = [150, 120, 150]
    total = sum(pw) + 24 * 2
    x = (W - total) / 2
    for i, (t, w) in enumerate(zip(CONTATO, pw)):
        fill, col = (TEXT, BG) if i == 0 else ("none", TEXT)
        pills += f'<rect x="{x}" y="148" width="{w}" height="30" rx="15" fill="{fill}" stroke="{MID}"/>'
        pills += f'<text x="{x+w/2}" y="167" class="m" font-size="11" fill="{col}" text-anchor="middle">{esc(t)}</text>'
        x += w + 24
    body = f'''
<clipPath id="c"><rect width="{W}" height="{h}" rx="12"/></clipPath>
<g clip-path="url(#c)">
<rect width="{W}" height="{h}" fill="url(#gPanel)"/>
<path d="M0 {h} C 120 180, 220 230, 330 {h} Z" fill="url(#gSwoosh)" opacity=".8"/>
<path d="M{W} 0 C 760 60, 820 120, 740 {h} L {W} {h} Z" fill="url(#gSwoosh)" opacity=".55"/>
<circle cx="70" cy="50" r="7" fill="none" stroke="{SHIRT}"/>
<circle cx="760" cy="120" r="5" fill="none" stroke="{MID}"/>
<text x="{W/2}" y="52" class="m" font-size="16" fill="{TEXT}" text-anchor="middle">&lt;/&gt;</text>
<text x="{W/2}" y="82" class="m" font-size="9" letter-spacing="3" fill="{MID}" text-anchor="middle">SEU PRÓXIMO PROJETO</text>
<text x="{W/2}" y="124" class="s" font-size="30" font-weight="700" fill="{TEXT}" text-anchor="middle">Bora construir algo <tspan fill="{HI}">junto?</tspan></text>
{pills}
<text x="{W/2}" y="210" class="m" font-size="10" fill="{SHIRT}" text-anchor="middle">respondo rápido · vaga, freela ou só trocar ideia</text>
</g>
<rect x=".5" y=".5" width="{W-1}" height="{h-1}" rx="12" fill="none" stroke="{LINE}"/>'''
    write("contato.svg", svg(h, body))


# ------------------------------ dinâmicos ------------------------------
def lei_do_dia(hoje):
    t, linhas, pratica = LEIS[hoje.timetuple().tm_yday % len(LEIS)]
    h = 210
    body = f'''
<rect x=".5" y=".5" width="{W-1}" height="{h-1}" rx="12" fill="url(#gPanel)" stroke="{LINE}"/>
<path d="M{W-34} 1 L{W-1} 1 L{W-1} 34 Z" fill="{SHIRT}"/>
<rect x="24" y="28" width="3" height="{h-56}" rx="1.5" fill="{MID}"/>
{label(44, 44, "LEI DO DIA · " + hoje.strftime("%d.%m.%Y"), color=MID, size=8.5)}
<text x="44" y="84" class="s" font-size="24" font-weight="800" letter-spacing="1.5" fill="{HI}">{esc(t)}</text>
''' + "".join(f'<text x="44" y="{112+i*17}" class="s" font-size="11.5" fill="{TEXT}">{esc(l)}</text>' for i, l in enumerate(linhas)) + f'''
<text x="44" y="186" class="m" font-size="7.5" letter-spacing="1.5" fill="{SHIRT}">ATUALIZADA AUTOMATICAMENTE TODA MADRUGADA · UMA LEI DIFERENTE POR DIA</text>
{window(530, 32, 280, 140, "na-pratica.log")}
''' + "".join(f'<text x="548" y="{86+i*20}" class="m" font-size="10.5" fill="{HI if l.startswith(("✓", "→", "+")) else MID if not l.startswith(("✗", "-")) else SHIRT}">{esc(l)}</text>' for i, l in enumerate(pratica)) + f'''
<text x="548" y="160" class="m" font-size="10.5" fill="{MID}">$ <tspan class="blink" fill="{HI}">█</tspan></text>
'''
    write("lei-do-dia.svg", svg(h, body))


def gql(query, token):
    req = urllib.request.Request("https://api.github.com/graphql",
                                 data=json.dumps({"query": query}).encode(),
                                 headers={"Authorization": f"bearer {token}", "User-Agent": "perfil-script"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        raise RuntimeError(data["errors"])
    return data["data"]


def dados_github(token):
    q = '''{ user(login: "%s") {
      followers { totalCount }
      repositories(ownerAffiliations: OWNER, isFork: false, first: 100, privacy: PUBLIC) {
        totalCount nodes { languages(first: 10) { edges { size node { name } } } } }
      contributionsCollection {
        totalCommitContributions restrictedContributionsCount
        contributionCalendar { totalContributions weeks { contributionDays { contributionCount date } } } } } }''' % USER
    u = gql(q, token)["user"]
    cc = u["contributionsCollection"]
    langs = {}
    for repo in u["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    days = [(d["date"], d["contributionCount"]) for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    return {
        "contrib": cc["contributionCalendar"]["totalContributions"],
        "commits": cc["totalCommitContributions"] + cc["restrictedContributionsCount"],
        "seguidores": u["followers"]["totalCount"],
        "repos": u["repositories"]["totalCount"],
        "dias": days,
        "langs": langs,
    }


def dados_demo(hoje):
    random.seed(7)
    start = hoje - dt.timedelta(days=364 + (hoje.weekday() + 1) % 7)
    days = []
    for i in range((hoje - start).days + 1):
        d = start + dt.timedelta(days=i)
        n = 0 if random.random() < .35 else random.choice([1, 2, 3, 5, 8, 12])
        days.append((d.isoformat(), n))
    return {"contrib": sum(n for _, n in days), "commits": 1712, "seguidores": 46, "repos": 120,
            "dias": days, "langs": {"JavaScript": 52, "TypeScript": 18, "Java": 14, "Vue": 9, "CSS": 5, "HTML": 2}}


def sequencias(days):
    atual = rec = run = 0
    for _, n in days:
        run = run + 1 if n else 0
        rec = max(rec, run)
    for i, (_, n) in enumerate(reversed(days)):
        if n:
            atual += 1
        elif i == 0:
            continue  # hoje ainda sem commit não zera
        else:
            break
    return atual, rec


def atividade(d, agora):
    h = 380
    body = [f'<rect x=".5" y=".5" width="{W-1}" height="{h-1}" rx="12" fill="{PANEL}" stroke="{LINE}"/>',
            label(24, 30, "GITHUB / ATIVIDADE", color=SHIRT, size=8)]
    tiles = [("CONTRIBUIÇÕES", f'{d["contrib"]:,}'.replace(",", "."), "ÚLTIMOS 12 MESES"),
             ("COMMITS NO ANO", f'{d["commits"]:,}'.replace(",", "."), "PÚBLICOS + PRIVADOS"),
             ("SEGUIDORES", str(d["seguidores"]), f'{d["repos"]} REPOS PÚBLICOS')]
    tw = (W - 48 - 2 * 14) / 3
    for i, (t, n, s) in enumerate(tiles):
        x = 24 + i * (tw + 14)
        body.append(f'<rect x="{x}" y="46" width="{tw}" height="72" rx="10" fill="{BG}" stroke="{LINE}"/>')
        body.append(label(x + 16, 68, t, color=MID, size=7.5))
        body.append(f'<text x="{x+16}" y="104" class="s" font-size="28" font-weight="700" fill="{HI}">{esc(n)}</text>')
        body.append(f'<text x="{x+tw-14}" y="104" class="m" font-size="7" letter-spacing="1.2" fill="{SHIRT}" text-anchor="end">{esc(s)}</text>')

    # calendário
    days = d["dias"]
    atual, rec = sequencias(days)
    body.append(f'<text x="64" y="150" class="m" font-size="7.5" letter-spacing="2" fill="{MID}">CALENDÁRIO DE CONTRIBUIÇÕES</text>')
    body.append(f'<text x="{W-40}" y="150" class="m" font-size="8" fill="{MID}" text-anchor="end">sequência {atual}d · recorde {rec}d</text>')
    nz = sorted(n for _, n in days if n)
    q = [nz[int(len(nz) * p)] for p in (.25, .5, .75)] if nz else [1, 2, 3]
    cell, gap = 10, 3
    x0, y0 = 64, 178
    first = dt.date.fromisoformat(days[0][0])
    off = (first.weekday() + 1) % 7  # domingo = 0
    meses = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
    ultimo_mes = None
    for i, (ds, n) in enumerate(days):
        k = i + off
        col, row = k // 7, k % 7
        x, y = x0 + col * (cell + gap), y0 + row * (cell + gap)
        lvl = 0 if n == 0 else 1 if n <= q[0] else 2 if n <= q[1] else 3 if n <= q[2] else 4
        body.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2" fill="{LEVELS[lvl]}"/>')
        dd = dt.date.fromisoformat(ds)
        if dd.day <= 7 and row == 0 and dd.month != ultimo_mes:
            ultimo_mes = dd.month
            body.append(f'<text x="{x}" y="{y0-8}" class="m" font-size="7.5" fill="{SHIRT}">{meses[dd.month-1]}</text>')
    for r, t in [(1, "seg"), (3, "qua"), (5, "sex")]:
        body.append(f'<text x="{x0-8}" y="{y0+r*(cell+gap)+8}" class="m" font-size="7.5" fill="{SHIRT}" text-anchor="end">{t}</text>')
    body.append(f'<circle cx="{W-30}" cy="{y0+20}" r="7" fill="none" stroke="{SHIRT}"/><circle cx="{W-30}" cy="{y0+20}" r="3" fill="{MID}"/>')
    body.append(f'<circle cx="30" cy="{y0+70}" r="6" fill="none" stroke="{LINE}"/>')

    # linguagens
    ly = 290
    body.append(f'<text x="64" y="{ly}" class="m" font-size="7.5" letter-spacing="2" fill="{MID}">MISTURA DE LINGUAGENS</text>')
    tot = sum(d["langs"].values()) or 1
    top = sorted(d["langs"].items(), key=lambda kv: -kv[1])[:5]
    resto = tot - sum(v for _, v in top)
    if resto > 0:
        top.append(("Outras", resto))
    shades = [HI, TEXT, MID, SHIRT, "#3a4042", LINE]
    bw = W - 128
    x = 64
    for i, (nm, v) in enumerate(top):
        w = max(4, bw * v / tot - 4)
        body.append(f'<rect x="{x:.1f}" y="{ly+12}" width="{w:.1f}" height="8" rx="4" fill="{shades[i]}"/>')
        x += w + 4
    lx = 64
    for i, (nm, v) in enumerate(top):
        pct = f"{round(100*v/tot)}%"
        body.append(f'<circle cx="{lx+3}" cy="{ly+41}" r="3.5" fill="{shades[i]}"/>')
        body.append(f'<text x="{lx+12}" y="{ly+44}" class="m" font-size="9" fill="{TEXT}">{esc(nm)}</text>')
        body.append(f'<text x="{lx+12+len(nm)*5.6+8}" y="{ly+44}" class="m" font-size="9" fill="{SHIRT}">{pct}</text>')
        lx += 12 + len(nm) * 5.6 + 8 + len(pct) * 5.6 + 26
    body.append(label(24, h - 18, "ATUALIZADO EM " + agora.strftime("%d.%m.%Y · %H:%M"), color=SHIRT, size=7))
    write("atividade.svg", svg(h, "\n".join(body)))


# ------------------------------ cinza ------------------------------
def para_cinza(path):
    txt = Path(path).read_text(encoding="utf-8")

    def conv(m):
        hx = m.group(1)
        if len(hx) == 3:
            hx = "".join(c * 2 for c in hx)
        r, g, b = (int(hx[i:i+2], 16) for i in (0, 2, 4))
        l = round(.2126 * r + .7152 * g + .0722 * b)
        return "#%02x%02x%02x" % (max(0, l - 3), min(255, l + 2), min(255, l + 4))
    txt = re.sub(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b", conv, txt)
    Path(path).write_text(txt, encoding="utf-8")
    print("cinza ok", path)


if __name__ == "__main__":
    if "--cinza" in sys.argv:
        for p in sys.argv[sys.argv.index("--cinza") + 1:]:
            if Path(p).exists():
                para_cinza(p)
        sys.exit()
    tz = dt.timezone(dt.timedelta(hours=-3))
    agora = dt.datetime.now(tz)
    divisor(); header(); manifesto(); stack(); principios(); contato()
    lei_do_dia(agora.date())
    token = os.environ.get("GITHUB_TOKEN")
    if "--demo" in sys.argv or not token:
        dados = dados_demo(agora.date())
    else:
        dados = dados_github(token)
    atividade(dados, agora)
