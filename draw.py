# Draws every card of the profile README into src/ as SVG.
# Hand-made cards: hero, buttons, stack, projects, training log. Live cards from GitHub data: stats, heatmap.
# Run: python draw.py && python build.py   (build.py embeds the fonts and writes img/)
# A GitHub Action runs both every night, so the numbers stay current.
import datetime as dt, json, os, subprocess, urllib.request

LOGIN = 'zyrogX'

# ---------- edit these to change what the cards say ----------
NAME_FIRST, NAME_LAST = 'Muhammad', 'Iftikhar'
TAGLINE = 'I build AI tools: RAG chatbots, fine-tuned LLMs and ML apps.'
CHIPS = [('ML student', 1), ('LLMs & RAG', 0), ('Flutter', 0), ('based in Pakistan', 0)]
BUTTONS = [  # (file name, label, small text, highlighted)
    ('btn-site', 'zyrogx.github.io', 'portfolio', 1),
    ('btn-linkedin', 'LinkedIn', 'in/zyrog', 0),
    ('btn-repos', 'Projects', f'{19} repos', 0),
]
STACK = [
    ('AI / ML', ['PyTorch', 'TensorFlow', 'scikit-learn', 'Transformers', 'LangChain', 'OpenCV', 'spaCy']),
    ('Backend', ['Python', 'FastAPI', 'Flask', 'SQL']),
    ('Mobile', ['Flutter', 'Dart']),
    ('Tools', ['Git', 'GitHub Actions', 'n8n', 'Heroku']),
]
PROJECTS = [  # (file name, repo, title, language, two description lines, tags)
    ('proj-1', 'Youtube_chatbot', 'YouTube Chatbot', 'Python',
     ['Paste a YouTube link, then chat with the video.', 'Retrieval-augmented answers from the transcript.'], ['RAG', 'LangChain']),
    ('proj-2', 'PEFT--LLaMA-3.2-3B-', 'LLaMA 3.2 3B, fine-tuned', 'Jupyter',
     ['Parameter-efficient fine-tuning of a 3B model', 'with LoRA adapters on a single GPU.'], ['PEFT', 'LoRA']),
    ('proj-3', 'email-spam-ham-phishing-detector', 'Spam & Phishing Detector', 'Jupyter',
     ['Sorts emails into ham, spam or phishing.', 'XGBoost with SMOTE for the rare classes.'], ['XGBoost', 'NLP']),
    ('proj-4', 'chat_diagnosis_demo', 'Chat Diagnosis', 'App',
     ['Lets parents reach doctors directly,', 'with AI help to describe symptoms.'], ['AI', 'Healthcare']),
]
TRAINING = [  # (goal, percent done) for the "training log" card; update as you go
    ('master_deep_learning', 70),
    ('llms_rag_and_agents', 55),
    ('ship_a_saas_ai_product', 25),
    ('contribute_to_open_source_ai', 15),
]
# --------------------------------------------------------------

BG, PANEL, LINE = '#0e0e11', '#15151a', '#26262d'  # near-black, one yellow accent
TEXT, MUTED, DIM = '#f1f1ec', '#b9b9c0', '#7f7f88'
MINT, VIOLET = '#fff500', '#f1f1ec'  # accent (yellow), second colour
LANG = {'Python': '#3776ab', 'Jupyter': '#f37626', 'Dart': '#00b4ab', 'App': VIOLET}

HEAD = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{a}">
<style>
/*FONTS*/
.s{{font-family:'SG','Segoe UI',-apple-system,Helvetica,Arial,sans-serif}}
.m{{font-family:'JB',ui-monospace,SFMono-Regular,Consolas,Menlo,monospace}}
.up{{animation:up .7s cubic-bezier(.2,.8,.2,1) both}}
@keyframes up{{from{{opacity:0;transform:translateY(14px)}}}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<defs>
<linearGradient id="gr" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{mint}"/><stop offset="1" stop-color="{violet}"/></linearGradient>
<pattern id="grid" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.2" fill="#1e1e25"/></pattern>
<radialGradient id="glow" cx="1" cy="0" r="1"><stop offset="0" stop-color="{violet}" stop-opacity="0"/><stop offset="1" stop-color="{violet}" stop-opacity="0"/></radialGradient>
</defs>
'''

def head(w, h, a, css=''):
    return HEAD.format(w=w, h=h, a=esc(a), css=css, mint=MINT, violet=VIOLET)

def card(w, h, glow=True):
    return (f'<rect width="{w}" height="{h}" rx="22" fill="{BG}"/><rect width="{w}" height="{h}" rx="22" fill="url(#grid)"/>'
            + (f'<rect width="{w}" height="{h}" rx="22" fill="url(#glow)"/>' if glow else '')
            + f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="21.5" fill="none" stroke="{LINE}"/>')

def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')

def mono_w(t, size):  # rough width of monospace text
    return len(t) * size * 0.6

def chip(x, y, t, hot=False, size=14, h=34):
    cw = mono_w(t, size) + 28
    fill, stroke, fg = (MINT, MINT, BG) if hot else (PANEL, LINE, TEXT)
    return cw, (f'<rect x="{x:.0f}" y="{y}" width="{cw:.0f}" height="{h}" rx="{h/2:.0f}" fill="{fill}" stroke="{stroke}"/>'
                f'<text x="{x + 14:.0f}" y="{y + h/2 + size*0.36:.0f}" class="m" font-size="{size}" font-weight="{700 if hot else 400}" fill="{fg}">{esc(t)}</text>')

def w(name, s):
    os.makedirs('src', exist_ok=True)
    open(f'src/{name}.svg', 'w', encoding='utf-8').write(s)

# ---------- hero ----------
def neural_net():
    layers = [(870, [96, 150, 204]), (980, [69, 123, 177, 231]), (1090, [96, 150, 204]), (1160, [150])]
    edges, nodes = [], []
    k = 0
    for (x1, ys1), (x2, ys2) in zip(layers, layers[1:]):
        for y1 in ys1:
            for y2 in ys2:
                edges.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="e" style="animation-delay:{-(k % 7) * .23:.2f}s"/>')
                k += 1
    for li, (x, ys) in enumerate(layers):
        for yi, y in enumerate(ys):
            col = MINT if li % 2 == 0 else VIOLET
            nodes.append(f'<circle cx="{x}" cy="{y}" r="9" fill="{BG}" stroke="{col}" stroke-width="2.5"/>'
                         f'<circle cx="{x}" cy="{y}" r="4" fill="{col}" class="n" style="animation-delay:{(li * 4 + yi) * .17:.2f}s"/>')
    return f'<g class="up" style="animation-delay:.35s">{"".join(edges)}{"".join(nodes)}</g>'

hero_css = (f'.e{{stroke:url(#gr);stroke-width:1.2;stroke-opacity:.45;stroke-dasharray:4 9;animation:fl 1.6s linear infinite}}'
            '@keyframes fl{to{stroke-dashoffset:-26}}'
            '.n{transform-box:fill-box;transform-origin:center;animation:pu 2.2s ease-in-out infinite}'
            '@keyframes pu{50%{transform:scale(.45);opacity:.5}}')
x, cs = 56, []
for i, (t, hot) in enumerate(CHIPS):
    cw, svg = chip(x, 222, t, hot)
    cs.append(f'<g class="up" style="animation-delay:{.45 + i * .08:.2f}s">{svg}</g>')
    x += cw + 10
w('hero', head(1200, 300, f"Hi, I'm {NAME_FIRST} {NAME_LAST}. {TAGLINE}", hero_css) + card(1200, 300) + f'''
<text x="56" y="70" class="m up" font-size="15" fill="{MINT}">// hello, world</text>
<text x="56" y="136" class="s up" font-size="62" font-weight="800" letter-spacing="-2.4" fill="{TEXT}" style="animation-delay:.1s">{NAME_FIRST} <tspan fill="{MINT}">{NAME_LAST}</tspan></text>
<text x="58" y="186" class="s up" font-size="22" fill="{MUTED}" style="animation-delay:.2s">{esc(TAGLINE)}</text>
{''.join(cs)}
{neural_net()}
</svg>''')

# ---------- buttons ----------
for name, label, sub, hot in BUTTONS:
    bw = int(mono_w(label, 17) + (mono_w(sub, 14) + 14 if sub else 0) + 46)
    fg, bg, bd, sc = (BG, MINT, MINT, '#3d3b12') if hot else (TEXT, PANEL, LINE, MUTED)
    w(name, head(bw, 46, f'{label} {sub}'.strip()) + f'''<rect x="1" y="1" width="{bw-2}" height="44" rx="12" fill="{bg}" stroke="{bd}"/>
<text x="23" y="29" class="m" font-size="17" font-weight="700" fill="{fg}">{esc(label)}{f'<tspan font-weight="400" fill="{sc}" font-size="14" dx="14">{esc(sub)}</tspan>' if sub else ''}</text>
</svg>''')

# ---------- stack ----------
rows, y = [], 112
for i, (label, items) in enumerate(STACK):
    x = 210
    parts = [f'<text x="48" y="{y + 22}" class="m" font-size="14" fill="{DIM}">{esc(label)}</text>']
    for t in items:
        cw, svg = chip(x, y, t)
        parts.append(svg)
        x += cw + 10
    rows.append(f'<g class="up" style="animation-delay:{.15 + i * .1:.2f}s">{"".join(parts)}</g>')
    y += 52
H = y + 26
w('stack', head(1200, H, 'Tech stack: ' + '; '.join(f'{l}: {", ".join(i)}' for l, i in STACK)) + card(1200, H, glow=False) + f'''
<text x="48" y="70" class="s up" font-size="32" font-weight="800" letter-spacing="-1.2" fill="{TEXT}">What I work with</text>
<line x1="48" y1="90" x2="1152" y2="90" stroke="{LINE}"/>
{''.join(rows)}
</svg>''')

# ---------- projects ----------
for name, repo, title, lang, desc, tags in PROJECTS:
    tg, x = [], 32
    for t in tags:
        cw, svg = chip(x, 146, t, size=13, h=28)
        tg.append(svg)
        x += cw + 8
    w(name, head(590, 200, f'Project: {title}. {" ".join(desc)}') + card(590, 200, glow=False) + f'''
<circle cx="40" cy="42" r="6" fill="{LANG.get(lang, MUTED)}"/>
<text x="54" y="47" class="m" font-size="13" fill="{MUTED}">{esc(lang)} · {esc(repo)}</text>
<text x="552" y="48" class="m" font-size="18" fill="{MINT}" text-anchor="end">↗</text>
<text x="32" y="88" class="s" font-size="26" font-weight="800" letter-spacing="-0.72" fill="{TEXT}">{esc(title)}</text>
<text x="32" y="114" class="s" font-size="16" fill="{MUTED}">{esc(desc[0])}</text>
<text x="32" y="135" class="s" font-size="16" fill="{MUTED}">{esc(desc[1])}</text>
{''.join(tg)}
</svg>''')

# ---------- training log ----------
lines, y = [], 116
cmd = f'python train.py --model={LOGIN.lower()} --epochs={len(TRAINING)}'
lines.append(f'<g class="ty" style="animation-delay:.3s"><text x="60" y="{y}" class="m" font-size="17" font-weight="700" fill="{MINT}">$</text>'
             f'<text x="84" y="{y}" class="m" font-size="17" font-weight="700" fill="{TEXT}">{cmd}</text></g>')
y += 46
for i, (goal, pct) in enumerate(TRAINING):
    d = .8 + i * .45
    bar_x, bar_w = 660, 330
    lines.append(f'''<g class="ty" style="animation-delay:{d:.2f}s">
<text x="60" y="{y}" class="m" font-size="16" fill="{DIM}">Epoch {i+1}/{len(TRAINING)}</text>
<text x="200" y="{y}" class="m" font-size="16" fill="{TEXT}">{goal}</text>
<rect x="{bar_x}" y="{y-13}" width="{bar_w}" height="14" rx="7" fill="{PANEL}" stroke="{LINE}"/>
<rect x="{bar_x}" y="{y-13}" width="{bar_w * pct / 100:.0f}" height="14" rx="7" fill="{MINT}" class="bar" style="animation-delay:{d + .2:.2f}s"/>
<text x="1010" y="{y}" class="m" font-size="16" font-weight="700" fill="{MINT if pct >= 50 else MUTED}">{pct:>3}%</text>
</g>''')
    y += 38
y += 14
lines.append(f'<g class="ty" style="animation-delay:{.8 + len(TRAINING) * .45:.2f}s"><text x="60" y="{y}" class="m" font-size="16" fill="{VIOLET}">→ checkpoint saved: zyrogx.github.io</text></g>')
y += 38
lines.append(f'<g class="ty" style="animation-delay:{1.1 + len(TRAINING) * .45:.2f}s"><text x="60" y="{y}" class="m" font-size="17" font-weight="700" fill="{MINT}">$</text>'
             f'<rect x="84" y="{y - 15}" width="10" height="19" fill="{MINT}" class="bl"/></g>')
H = y + 50
w('training', head(1200, H, 'Training log of my goals: ' + ', '.join(f'{g.replace("_", " ")} {p}%' for g, p in TRAINING),
  '.ty{animation:ty .55s steps(20) both}@keyframes ty{from{clip-path:inset(0 100% 0 0)}}'
  '.bar{animation:gw 1.1s cubic-bezier(.2,.8,.2,1) both}@keyframes gw{from{width:0}}'
  '.bl{animation:bl 1.1s steps(1) infinite}@keyframes bl{50%{opacity:0}}') + card(1200, H, glow=False) + f'''
<rect x="24" y="24" width="1152" height="{H - 48}" rx="14" fill="#121217" stroke="{LINE}"/>
<circle cx="50" cy="52" r="6" fill="#ff6b6b"/><circle cx="70" cy="52" r="6" fill="#3a3a42"/><circle cx="90" cy="52" r="6" fill="{MINT}"/>
<text x="600" y="57" class="m" font-size="14" fill="{DIM}" text-anchor="middle">training — goals for 2026</text>
<line x1="24" y1="76" x2="1176" y2="76" stroke="{LINE}"/>
{''.join(lines)}
</svg>''')

# ---------- live GitHub numbers ----------
token = os.environ.get('GH_TOKEN') or subprocess.run(['gh', 'auth', 'token'], capture_output=True, text=True).stdout.strip()
q = '{ user(login:"%s"){ contributionsCollection{ contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount } } } } } }' % LOGIN
req = urllib.request.Request('https://api.github.com/graphql', json.dumps({'query': q}).encode(),
                             {'Authorization': f'bearer {token}', 'User-Agent': 'profile-readme'})
cal = json.load(urllib.request.urlopen(req))['data']['user']['contributionsCollection']['contributionCalendar']
weeks = [[(dt.date.fromisoformat(d['date']), d['contributionCount']) for d in wk['contributionDays']] for wk in cal['weeks']]
days = [d for wk in weeks for d in wk]
today = days[-1][0]
fmt = lambda n: f'{n:,}'
stamp = f'redrawn every night · {today.day} {today.strftime("%b %Y")}'

active = sum(1 for _, n in days if n)
best_day, best_n = max(days, key=lambda x: x[1])
streak = run = 0
for _, n in days:
    run = run + 1 if n else 0
    streak = max(streak, run)

# stats
tiles = [(fmt(cal['totalContributions']), ['contributions in', 'the last year'], 1),
         (fmt(active), ['days with at least', 'one contribution'], 0),
         (fmt(streak), ['days in my longest', 'streak'], 0),
         (fmt(best_n), ['my best single day,', f'{best_day.day} {best_day.strftime("%b %Y")}'], 0)]
ts = []
for i, (big, small, hot) in enumerate(tiles):
    x = 48 + i * 280
    fg, sub, bg, bd = (BG, '#3d3b12', MINT, MINT) if hot else (TEXT, MUTED, PANEL, LINE)
    ts.append(f'''<g class="up" style="animation-delay:{.15 + i * .1:.2f}s"><rect x="{x}" y="108" width="264" height="164" rx="16" fill="{bg}" stroke="{bd}"/>
<text x="{x + 22}" y="178" class="s" font-size="58" font-weight="800" letter-spacing="-2.4" fill="{fg}">{big}</text>
<text x="{x + 22}" y="216" class="m" font-size="14" fill="{sub}">{small[0]}</text><text x="{x + 22}" y="238" class="m" font-size="14" fill="{sub}">{small[1]}</text></g>''')
w('stats', head(1200, 312, f'On GitHub: {tiles[0][0]} contributions in the last year, {tiles[1][0]} active days, a {tiles[2][0]}-day longest streak, {tiles[3][0]} on my best day.')
  + card(1200, 312) + f'''
<text x="48" y="72" class="s up" font-size="32" font-weight="800" letter-spacing="-1.2" fill="{TEXT}">On GitHub</text>
<text x="1152" y="70" class="m up" font-size="14" fill="{DIM}" text-anchor="end">{stamp}</text>
{''.join(ts)}
</svg>''')

# heatmap: the whole last year, one cell per day
last = weeks[-52:]
vals = sorted(n for wk in last for _, n in wk if n)
cut = [vals[int(len(vals) * f)] for f in (.25, .5, .75)] if vals else [1, 2, 3]
SHADES = [PANEL, '#3a3812', '#7a7614', '#c4bd0c', MINT]
def shade(n):
    if not n: return SHADES[0]
    return SHADES[1 + sum(n > c for c in cut)]
cells, labels, seen = [], [], set()
X0, Y0, S, G = 48, 124, 17, 4
for ci, wk in enumerate(last):
    x = X0 + ci * (S + G)
    for d, n in wk:
        y = Y0 + ((d.weekday() + 1) % 7) * (S + G)
        cells.append(f'<rect x="{x}" y="{y}" width="{S}" height="{S}" rx="4" fill="{shade(n)}" class="c" style="animation-delay:{ci * .018:.3f}s"><title>{n} on {d.isoformat()}</title></rect>')
    first = wk[0][0]
    key = (first.year, first.month)
    if first.day <= 7 and key not in seen and ci < 50:
        seen.add(key)
        labels.append(f'<text x="{x}" y="{Y0 - 12}" class="m" font-size="12" fill="{DIM}">{first.strftime("%b")}</text>')
legend_y = Y0 + 7 * (S + G) + 22
legend = ''.join(f'<rect x="{1040 + i * 22}" y="{legend_y - 13}" width="16" height="16" rx="4" fill="{c}"/>' for i, c in enumerate(SHADES))
H = legend_y + 30
w('heatmap', head(1200, H, f'Contributions per day over the last year: {fmt(cal["totalContributions"])} in total.',
  '.c{animation:fd .5s ease both}@keyframes fd{from{opacity:0}}') + card(1200, H, glow=False) + f'''
<text x="48" y="64" class="s up" font-size="26" font-weight="800" letter-spacing="-0.96" fill="{TEXT}">A year of commits</text>
<text x="1152" y="62" class="m up" font-size="14" fill="{DIM}" text-anchor="end">{fmt(cal["totalContributions"])} contributions</text>
{''.join(labels)}{''.join(cells)}
<text x="1030" y="{legend_y}" class="m" font-size="12" fill="{DIM}" text-anchor="end">less</text>{legend}<text x="1156" y="{legend_y}" class="m" font-size="12" fill="{DIM}">more</text>
</svg>''')

print('drew', len(os.listdir('src')), 'cards')
