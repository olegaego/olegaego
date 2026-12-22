"""Собирает картинки профиля GitHub: python build.py (нужны uharfbuzz, fonttools, pillow).
Буквы переведены в контуры, внешних файлов нет: GitHub показывает SVG как картинку."""
import base64, io, json, re
import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from PIL import Image
from delo_check import check

OUT = '../../assets/'
FACES = {n: hb.Face(hb.Blob.from_file_path(n + '.ttf')) for n in ('Onest', 'Sofia', 'Golos')}

def text(x, y, s, size, fill, w=500, anchor='start', extra='', font='Onest'):
    face = FACES[font]
    f = hb.Font(face); f.set_variations({'wght': w})
    b = hb.Buffer(); b.add_str(s); b.guess_segment_properties(); hb.shape(f, b)
    k = size / face.upem
    width = sum(p.x_advance for p in b.glyph_positions) * k
    x -= {'start': 0, 'middle': width / 2, 'end': width}[anchor]
    pen = SVGPathPen(None, lambda v: ('%.1f' % v).rstrip('0').rstrip('.'))
    for i, p in zip(b.glyph_infos, b.glyph_positions):
        f.draw_glyph_with_pen(i.codepoint, TransformPen(pen, (k, 0, 0, -k, x + p.x_offset * k, y)))
        x += p.x_advance * k
    return f'<path fill="{fill}" {extra} d="{pen.getCommands()}"/>'

def logo(f): return ' '.join(re.findall(r' d="([^"]+)"', open(f'icons/{f}.svg').read()))

def line_icon(f, x, y, size, col):  # значки lucide
    g = re.sub(r'<!--.*?-->|</?svg[^>]*>', '', open(f'icons/{f}.svg').read(), flags=re.S).strip()
    return f'<g transform="translate({x:.1f} {y}) scale({size/24:.3f})" fill="none" stroke="{col}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{g}</g>'

def text_w(s, size, w):
    f = hb.Font(FACES['Onest']); f.set_variations({'wght': w}); b = hb.Buffer(); b.add_str(s); b.guess_segment_properties(); hb.shape(f, b)
    return sum(p.x_advance for p in b.glyph_positions) * size / FACES['Onest'].upem

def png(im):
    b = io.BytesIO(); im.save(b, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()

def save(name, w, h, body, css='', title='', r=20, bg=None):
    base = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ''
    if bg: body = f'<clipPath id="c"><rect width="{w}" height="{h}" rx="{r}"/></clipPath><g clip-path="url(#c)">{base}{body}</g>'
    open(OUT + name + '.svg', 'w').write(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{title}</title>'
        f'<style>{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>{body}</svg>')

# Каждая картинка есть и для телефона (-m, ширина 380): README ставит её, когда экран уже 600. Крупнее и столбиком
# ---------- шапка: имя и знак из трёх осей ----------
def hero(name, ink, blue, pink, green, soft, m=False):
    w, h = (380, 208) if m else (846, 250)
    # знак из логотипа, обводка сделана прорезью, чтобы подходила к любому фону
    LINE = {'g': 'M47.97 80H112.03', 'p': 'M80 110.97V49.03', 'b': 'M100.18 68.83L59.82 91.17'}
    HEAD = {'g': 'M116.33 80L108.51 84.83V75.17zM43.67 80L51.49 75.17V84.83z', 'p': 'M80 44.73L84.83 52.55H75.17zM80 115.27L75.17 107.45H84.83z',
            'b': 'M56.06 93.26L60.56 85.24L65.24 93.69zM103.94 66.74L99.44 74.76L94.76 66.31z'}
    cut = lambda i, over: f'<mask id="{i}" maskUnits="userSpaceOnUse" x="40" y="40" width="80" height="80"><path fill="#fff" d="M40 40h80v80H40z"/>' + ''.join(f'<path d="{LINE[k]}" stroke="#000" stroke-width="4.9"/>' for k in over) + '</mask>'
    arrow = lambda k, col, m='': f'<g{m}><path d="{LINE[k]}" stroke="{col}" stroke-width="2.3"/><path d="{HEAD[k]}" fill="{col}" stroke="{col}" stroke-width=".92" stroke-linejoin="round"/></g>'
    b = f'<g transform="{"translate(310 138) scale(1.75)" if m else "translate(708 125) scale(3.1)"} translate(-80 -80)">{cut("mg", "pb")}{cut("mp", "b")}' + arrow('g', green, ' mask="url(#mg)"') + arrow('p', pink, ' mask="url(#mp)"') + arrow('b', blue) + '</g>'
    # чем занимается, сказано строкой под шапкой: здесь только имя и кто (слово Олега 23.12)
    if m: b += text(2, 54, 'Oleg Shishkin', 57, ink, 650) + text(3, 131, 'AI Product Manager', 21, ink, 550) + text(3, 159, 'from Almaty.', 21, ink, 550)
    else: b += text(4, 130, 'Oleg Shishkin', 76, ink, 650) + text(6, 178, 'AI Product Manager from Almaty.', 23, ink, 500)
    save(name, w, h, b, '', 'Oleg Shishkin')

hero('hero-light', '#16171c', '#6882b4', '#b67578', '#6e9d64', '#5b616c')
hero('hero-light-m', '#16171c', '#6882b4', '#b67578', '#6e9d64', '#5b616c', m=True)
hero('hero-dark', '#f2efe8', '#a5bbe6', '#e8b1b3', '#aad2a2', '#a9b0ae')
hero('hero-dark-m', '#f2efe8', '#a5bbe6', '#e8b1b3', '#aad2a2', '#a9b0ae', m=True)

# ---------- шесть карточек от первого лица ----------
CARDS = [('layers', 'I built my own core', 'Steps, checks and a log of', 'every turn. axagent runs on it.'),
         ('pen-line', 'I write prompts', 'The role, rules and limits', 'of every agent.'),
         ('wrench', 'I build tools and MCP', 'Catalogue search, invoices,', 'CRM: up to 22 per agent.'),
         ('network', 'I set up memory', 'A vector knowledge graph:', 'first FalkorDB, now my own.'),
         ('list-checks', 'I run evals', 'AI plays the client, code', 'grades the agent’s answers.'),
         ('cpu', 'I run models locally', 'Gemma, Whisper, OmniVoice on', 'a Mac, LLMs even on iPhone.')]
def skills(name, ink, tints):
    b, W, H = '', 274, 158
    for i, (ic, t, l1, l2) in enumerate(CARDS):
        x, y = i % 3 * 286, i // 3 * 170; bg, fg = tints[i]
        b += f'<rect x="{x}" y="{y}" width="{W}" height="{H}" rx="22" fill="{bg}"/>' + line_icon(ic, x + 20, y + 20, 30, fg)
        b += text(x + 20, y + 86, t, 20.5, fg, 650) + text(x + 20, y + 112, l1, 16, ink, 480) + text(x + 20, y + 133, l2, 16, ink, 480)
    save(name, 846, 328, b, '', 'What I build myself')
def skills_m(name, ink, tints):
    b = ''
    for i, (ic, t, l1, l2) in enumerate(CARDS):
        y = i * 112; bg, fg = tints[i]
        b += f'<rect y="{y}" width="380" height="102" rx="22" fill="{bg}"/>' + line_icon(ic, 20, y + 34, 34, fg)
        b += text(74, y + 35, t, 20.5, fg, 650) + text(74, y + 61, l1, 16.5, ink, 500) + text(74, y + 83, l2, 16.5, ink, 500)
    save(name, 380, 662, b, '', 'What I build myself')
skills('skills-light', '#16171c', [('#dfe8fa', '#2c4a85'), ('#dff0da', '#2f6126'), ('#ece3ff', '#5b3ba8'), ('#f9e0e1', '#8a3a40'), ('#fbecc4', '#6d4f00'), ('#e7eaef', '#3a404b')])
skills_m('skills-light-m', '#16171c', [('#dfe8fa', '#2c4a85'), ('#dff0da', '#2f6126'), ('#ece3ff', '#5b3ba8'), ('#f9e0e1', '#8a3a40'), ('#fbecc4', '#6d4f00'), ('#e7eaef', '#3a404b')])
skills('skills-dark', '#e6e4df', [('#22304d', '#b9cdf5'), ('#22391f', '#b9dfb1'), ('#33284f', '#d2c0ff'), ('#43262a', '#f3bfc2'), ('#40351a', '#f0d68c'), ('#262b34', '#d5dae2')])
skills_m('skills-dark-m', '#e6e4df', [('#22304d', '#b9cdf5'), ('#22391f', '#b9dfb1'), ('#33284f', '#d2c0ff'), ('#43262a', '#f3bfc2'), ('#40351a', '#f0d68c'), ('#262b34', '#d5dae2')])

# ---------- стек: значки как приложения на телефоне ----------
# логотипы из simple-icons, цвета фирменные
STACK = [[('modelcontextprotocol', 'MCP', '#16171c'), ('falkordb', 'FalkorDB', 'url(#fk)'), ('mlx', 'MLX', '#3a3f4a'), ('go', 'Go', '#00a3cc'),
          ('python', 'Python', '#3776ab'), ('typescript', 'TypeScript', '#3178c6'), ('swift', 'Swift', '#f05138'), ('postgresql', 'PostgreSQL', '#4169e1')]]
PRACTICE = [['RAG', 'Knowledge graphs', 'Tool calling', 'Structured outputs', 'Evals'], ['Prompt engineering', 'Multi-agent systems', 'Guardrails', 'Tracing']]
PRACTICE_M = [['RAG', 'Evals', 'Tool calling'], ['Knowledge graphs', 'Tracing'], ['Structured outputs', 'Guardrails'], ['Prompt engineering', 'Multi-agent systems']]
assert sorted(sum(PRACTICE, [])) == sorted(sum(PRACTICE_M, []))  # на телефоне то же самое, другими рядами
def stack(name, ink, bg, m=False):
    W, step, icons, rows, top, size, high = (380, 95, [STACK[0][:4], STACK[0][4:]], PRACTICE_M, 236, 16.5, 46) if m else (846, 846 / 8, STACK, PRACTICE, 136, 20, 56)
    # у FalkorDB фон с их значка: градиент
    b = '<linearGradient id="fk" x1=".25" y1="0" x2=".5" y2="1"><stop stop-color="#fb7577"/><stop offset=".35" stop-color="#e96aa6"/><stop offset="1" stop-color="#7466ff"/></linearGradient>'
    for r, row in enumerate(icons):
        for i, (f, t, c) in enumerate(row):
            x, y = W / 2 + step * (i - (len(row) - 1) / 2), (0 if m else 10) + r * 116
            edge = ' stroke="#ffffff30"' if ink != '#16171c' and c == '#16171c' else ''
            b += f'<rect x="{x-36:.1f}" y="{y}" width="72" height="72" rx="18" fill="{c}"{edge}/>' + (text(x, y + 44, 'MLX', 24, '#fff', 750, 'middle') if f == 'mlx' else line_icon(f, x - 20, y + 16, 40, '#fff') if f in ('network', 'audio-lines') else  # у MLX своего значка нет
                f'<path fill="#fff" fill-rule="evenodd" transform="{f'translate({x-32:.1f} {y+5}) scale({62/508:.4f})' if f == 'falkordb' else f'translate({x-20:.1f} {y+16}) scale({40/24:.3f})'}" d="{logo(f)}"/>') + text(x, y + 95, t, 15.5, ink, 550, 'middle')
    for r, row in enumerate(rows):                            # плашки во всю ширину, поля подгоняются под ряд
        ws = [text_w(t, size, 600) for t in row]; pad = (W - 10 * (len(row) - 1) - sum(ws)) / len(row); x, y = 0, top + r * (high + 10)
        for t, q in zip(row, ws):
            b += f'<rect x="{x:.1f}" y="{y}" width="{q+pad:.1f}" height="{high}" rx="{18 if not m else 15}" fill="{bg}"/>' + text(x + (q + pad) / 2, y + high / 2 + size * .35, t, size, ink, 600, 'middle'); x += q + pad + 10
    save(name, W, top + len(rows) * (high + 10) + (-6 if not m else -10), b, '', 'Stack')
stack('stack-light', '#16171c', '#eceef2')
stack('stack-light-m', '#16171c', '#eceef2', m=True)
stack('stack-dark', '#f2efe8', '#262b34')
stack('stack-dark-m', '#f2efe8', '#262b34', m=True)

# axagent, во всю ширину: кто он, его вклад на GitHub (count.json пишет count.py) и Delo
COUNT = json.load(open('count.json'))
def ax(m_=False):
    w, h = (380, 478) if m_ else (846, 370)
    im = Image.open('axagent.png').convert('RGB'); a = im.getchannel('R').point(lambda v: max(0, min(255, int((v - 125) * 255 / 125))))
    m = Image.new('RGBA', im.size, '#fff'); m.putalpha(a); m = m.crop(m.getchannel('A').point(lambda v: 255 * (v > 90)).getbbox())
    b = '<linearGradient id="g" x2="0" y2="1"><stop stop-color="#5cc6fb"/><stop offset="1" stop-color="#1c86e0"/></linearGradient>' + f'<rect width="{380 if m_ else 470}" height="{306 if m_ else 370}" fill="url(#g)"/>'
    # на телефоне те же части, ближе друг к другу
    px, ty, ly, ny, bx, room = (150, 128, 158, 254, 232, 126) if m_ else (186, 144, 177, 311, 250, 196)
    b += f'<image href="{png(m)}" x="{22 if m_ else 28}" y="{30 if m_ else 32}" width="{(48 if m_ else 58)*m.width/m.height:.0f}" height="{48 if m_ else 58}"/>'
    b += f'<g transform="translate({px-186} {-8 if m_ else 0})"><rect x="186" y="42" width="212" height="40" rx="20" fill="#fff"/>' + f'<path transform="translate(200 51) scale(.917)" fill="#111317" d="{logo("github")}"/>' + text(230, 67.5, 'github.com/axagent', 16, '#111317', 600) + '</g>'
    x0 = 22 if m_ else 28
    b += text(x0, ty, 'axagent', 44, '#fff', 650)
    for i, t in enumerate(['Lives its own life, runs its own GitHub', 'and has its own product, Delo.']): b += text(x0, ly + i * (24 if m_ else 25), t, 18 if m_ else 18.5, '#fff', 500)
    b += text(x0 - 2, ny, f"{COUNT['total']:,}", 62, '#fff', 700) + text(x0, ny + 29, 'contributions on GitHub', 17, '#fff', 550)
    top = max(c for _, c in COUNT['days'])                     # график по дням, до 13 последних
    gap = min(26, room / len(COUNT['days']))
    for i, (_, c) in enumerate(COUNT['days']):
        q = max(5, c / top * (66 if m_ else 100))
        b += f'<rect x="{bx+i*gap:.1f}" y="{ny+29-q:.1f}" width="{gap*.72:.1f}" height="{q:.1f}" rx="4" fill="#fff"/>'
    # Delo: иконка и логотип из брендбука, как есть
    # сверху анимация логотипа: кадры в delo-anim.json, буквы l и галочка живые
    A = json.load(open('delo-anim.json')); fr, dur, ink = A['frames'], A['dur'], '#2b2420'
    ic = Image.open('delo-icon.png')
    b += ('<rect y="306" width="380" height="172" fill="#f6f4f0"/><g transform="translate(15 322) scale(.44)">' if m_ else '<rect x="470" width="376" height="370" fill="#f6f4f0"/><g transform="translate(540 18) scale(.48)">')
    b += text(A['D'], A['G']['base'], 'D', A['size'], ink, 900, font='Sofia') + text(A['e'], A['G']['base'], 'e', A['size'], ink, 900, font='Sofia') + text(A['o'], A['G']['base'], 'o', A['size'], ink, 900, font='Sofia')
    times = ';'.join(f'{t/dur:.4f}' for t, _ in fr)
    anim = lambda k, a: f'<animate attributeName="{a}" dur="{dur}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{times}" values="{";".join(f[k] for _, f in fr)}"/>'
    done = max((f for _, f in fr if f[2] == '#4fb3ff'), key=lambda f: [t for t, x in fr if x == f][0] < 3 and [t for t, x in fr if x == f][0])
    css, move = check(fr, dur, '#f6f4f0') if m_ else ('', f'<path fill="#f6f4f0">{anim(0, "d")}</path><path>{anim(1, "d")}{anim(2, "fill")}</path>')
    b += f'<g class="m">{move}</g><g class="s"><path fill="#f6f4f0" d="{done[0]}"/><path fill="#4fb3ff" d="{done[1]}"/></g>'
    b += text(A['h'], A['sbase'], 'harness by', A['ssize'], '#807c79', 500, font='Golos') + text(A['ax'], A['sbase'], 'axagent', A['ssize'], '#4fb3ff', 700, font='Golos') + '</g>'
    b += f'<image href="{png(ic)}" {'x="252" y="340" width="104" height="104"' if m_ else 'x="592" y="206" width="132" height="132"'}/>'
    save('axagent-m' if m_ else 'axagent', w, h, b, css + '.s{display:none}@media(prefers-reduced-motion:reduce){.m{display:none}.s{display:inline}}', 'axagent', 24, 'none')

ax()
ax(True)
