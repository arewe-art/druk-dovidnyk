"""Збирає index.html з dovidnyk.md. Запуск: py -3 -X utf8 src/build.py"""
import re, html, math, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
md = (ROOT/'src/dovidnyk.md').read_text(encoding='utf8').split('\n')
TR = dict(zip('абвгґдеєжзиіїйклмнопрстуфхцчшщьюя', 'a b v h g d e ye zh z y i yi i k l m n o p r s t u f kh ts ch sh shch _ yu ya'.split()))
used = set()
def slug(t):
    s = ''.join(TR.get(c, c) for c in t.lower()).replace('_', '')
    s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:48].strip('-') or 'r'
    b, n = s, 2
    while s in used: s = f'{b}-{n}'; n += 1
    used.add(s); return s
def inl(t):
    t = re.sub(r'\\([\\`*_{}\[\]()#+\-.!|<>~])', r'\1', t)
    keep = []
    def k(h): keep.append(h); return f'\x00{len(keep)-1}\x00'
    t = re.sub(r'`([^`]+)`', lambda m: k(f'<code>{html.escape(m[1])}</code>'), t)
    t = re.sub(r'\[([^\]]+)\]\((?:<([^>]+)>|([^)\s]+))\)', lambda m: k(f'<a href="{html.escape(m[2] or m[3])}" target="_blank" rel="noopener">') + m[1] + k('</a>'), t)
    t = html.escape(t, quote=False)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    return re.sub(r'\x00(\d+)\x00', lambda m: keep[int(m[1])], t)
plain = lambda t: re.sub('<[^>]+>', '', inl(t))
IC = {'copy': '<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V5a1 1 0 0 0-1-1H5a1 1 0 0 0-1 1v10a1 1 0 0 0 1 1h3"/>',
 'link': '<path d="M10 14a4 4 0 0 0 6 .4l3-3a4 4 0 0 0-5.700-5.700l-1.500 1.500M14 10a4 4 0 0 0-6-.4l-3 3a4 4 0 0 0 5.700 5.700l1.500-1.500"/>',
 'note': '<path d="M6 3h12v18l-6-4-6 4z"/>', 'menu': '<path d="M4 6h16M4 12h16M4 18h16"/>',
 'find': '<circle cx="11" cy="11" r="6.500"/><path d="m16 16 4.500 4.500"/>', 'x': '<path d="m6 6 12 12M18 6 6 18"/>',
 'pdf': '<path d="M12 4v11m-4.500-4 4.500 4.500 4.500-4.500M5 20h14"/>'}
ic = lambda n: f'<svg class="ic" viewBox="0 0 24 24" aria-hidden="true">{IC[n]}</svg>'

# ---------- схеми ----------
def patch(r, cap, sub):
    d = '' if r else '<rect width="128" height="128" fill="#0093d0"/>'
    if r: d = ''.join(f'<circle cx="{8+16*i}" cy="{8+16*j}" r="{r}"/>' for i in range(8) for j in range(8))
    return f'<div><svg viewBox="0 0 128 128" fill="#0093d0" aria-hidden="true">{d}</svg><b>{cap}</b><span>{sub}</span></div>'
F1 = '<div class="four">' + patch(2.85,'10 %','майже папір') + patch(4.94,'30 %','світлий тон') + patch(6.99,'60 %','насичений тон') + patch(0,'100 %, плашка','суцільна фарба') + '</div>'
F2 = '''<div class="anat"><svg viewBox="0 0 340 350" aria-hidden="true"><rect x="2" y="2" width="336" height="346" fill="#fbd3e6" stroke="#d6006c" stroke-width="2" stroke-dasharray="7 5"/><rect x="28" y="28" width="284" height="294" fill="#fff" stroke="#161616" stroke-width="2.5"/><rect x="72" y="72" width="196" height="206" fill="#cfeaf7" stroke="#0079ad" stroke-width="2" stroke-dasharray="7 5"/><text x="170" y="172" text-anchor="middle" font-weight="700" font-size="17">Безпечна зона</text><text x="170" y="194" text-anchor="middle" font-size="14">текст, логотип, QR-код</text></svg>
<dl><dt><i style="border-color:#d6006c;border-style:dashed"></i>Край файлу з вильотами</dt><dd>На 2–3 мм далі за обріз. Сюди заходить тільки фон, його зріжуть.</dd><dt><i style="border-color:#161616"></i>Лінія обрізу</dt><dd>Розмір готового виробу, наприклад 148 × 210 мм для A5.</dd><dt><i style="border-color:#0079ad;border-style:dashed"></i>Межа безпечної зони</dt><dd>На 3–5 мм усередину від обрізу. Поза нею нічого важливого не став.</dd></dl></div>'''
def cutp(bleed, cap, sub):
    r = '<rect x="38" y="22" width="244" height="164"' if bleed else '<rect x="66" y="50" width="188" height="108"'
    return f'<div><svg viewBox="0 0 320 208" aria-hidden="true"><rect x="1" y="1" width="318" height="206" fill="#fff" stroke="#bbb"/>{r} fill="#7cc7e8"/><rect class="knife" x="66" y="50" width="188" height="108" fill="none" stroke="#d6006c" stroke-width="3" stroke-dasharray="8 5"/></svg><b>{cap}</b><span>{sub}</span></div>'
F3 = '<div class="two">' + cutp(0,'Без вильотів','<span id="cut-a">фон закінчується там, де має бути різ</span>') + cutp(1,'З вильотами','<span id="cut-b">фону вистачає навіть після зсуву</span>') + '</div><div class="slide"><label for="cut">Посунь ніж: <output id="cut-o" for="cut">1 мм праворуч</output></label><input id="cut" type="range" min="-2" max="2" step="0.5" value="1"></div>'
def knife(y2, cap, sub):
    return f'<div><svg viewBox="0 0 320 130" aria-hidden="true"><rect x="10" y="30" width="300" height="38" fill="#7cc7e8"/><rect x="10" y="68" width="300" height="38" fill="#e9e6df"/><text x="160" y="54" text-anchor="middle" font-size="14">плівка</text><text x="160" y="92" text-anchor="middle" font-size="14">підкладка</text><path d="M80 10V{y2}M240 10V{y2}" stroke="#d6006c" stroke-width="4"/></svg><b>{cap}</b><span>{sub}</span></div>'
F4 = '<div class="two">' + knife(68,'Kiss cut, надріз','багато наліпок на одному аркуші') + knife(114,'Die cut, наскрізь','кожна наліпка окремо, за формою') + '</div>'
def paper(c):
    if c: g = '<rect x="10" y="60" width="300" height="70" fill="#e9e6df"/><rect x="10" y="42" width="300" height="18" fill="#fff" stroke="#999"/><path d="M50 42q2-14 16-14h28q14 0 16 14zM210 42q2-14 16-14h28q14 0 16 14z" fill="#0093d0"/><text x="160" y="56" text-anchor="middle" font-size="13">крейда</text><text x="160" y="101" text-anchor="middle" font-size="14">папір</text>'
    else: g = '<rect x="10" y="42" width="300" height="88" fill="#e9e6df"/><path d="M34 42q2-6 14-6h64q12 0 14 6-2 32-46 34-44-2-46-34zM194 42q2-6 14-6h64q12 0 14 6-2 32-46 34-44-2-46-34z" fill="#0093d0" fill-opacity=".7"/><text x="160" y="112" text-anchor="middle" font-size="14">папір</text>'
    return f'<div><svg viewBox="0 0 320 140" aria-hidden="true">{g}</svg><b>{"Крейдований" if c else "Офсетний, некрейдований"}</b><span>{"крапка чітка, колір яскравий" if c else "крапка ширша, колір спокійніший"}</span></div>'
F5 = '<div class="two">' + paper(1) + paper(0) + '</div>'
FIGS = [F1, F2, F3, F4, F5]
CALC = '''<form class="calc" id="calc" onsubmit="return false"><h4>Порахувати розмір файлу</h4><div class="row">
<label>Виріб<select id="c-p"><option value="">Свій розмір</option><option value="90x50">Візитка 90 × 50</option><option value="99x210">Єврофлаєр 99 × 210</option><option value="105x148">A6 105 × 148</option><option value="148x210" selected>A5 148 × 210</option><option value="210x297">A4 210 × 297</option><option value="297x420">A3 297 × 420</option></select></label>
<label>Ширина, мм<input id="c-w" type="number" inputmode="decimal" min="1" step="any" value="148"></label><label>Висота, мм<input id="c-h" type="number" inputmode="decimal" min="1" step="any" value="210"></label>
<label>Вильоти, мм<input id="c-b" type="number" inputmode="decimal" min="0" step="any" value="2"></label><label>Роздільність, dpi<input id="c-d" type="number" inputmode="numeric" min="1" step="any" value="300"></label></div>
<div class="out" aria-live="polite"><p>Файл разом із вильотами<b id="o-mm">152 × 214 мм</b></p><p>У пікселях<b id="o-px">1796 × 2528 px</b></p><p>Для важливого, відступ 5 мм<b id="o-s">138 × 200 мм</b></p></div><button type="button" class="btn" id="c-copy">Копіювати результат</button></form>'''
ORDER = '''Вітаю! Хочу замовити друк.

Виріб:
Розмір після обрізу, мм:
Тираж:
Матеріал:
Друк (4+0 або 4+4):
Ламінація:
Різ (у розмір, надріз чи наскрізь за контуром):
Потрібно до:

Файл: PDF, CMYK, вильоти 2 мм. Підкажіть, будь ласка, чи підходять такі параметри і чи можна отримати пробний аркуш.'''
# ---------- markdown ----------
def tools(label):
    return f'<span class="tools"><button type="button" data-a="copy" title="Копіювати текст" aria-label="Копіювати: {label}">{ic("copy")}</button><button type="button" data-a="note" title="Винести в нотатки" aria-label="Винести в нотатки: {label}">{ic("note")}</button><button type="button" data-a="link" title="Копіювати посилання" aria-label="Копіювати посилання: {label}">{ic("link")}</button></span>'
out, toc, i, fig, sub, ch = [], [], 1, 0, False, False
def closesub():
    global sub
    if sub: out.append('</div>'); sub = False
while i < len(md):
    l = md[i]
    if not l.strip(): i += 1; continue
    if l.startswith('## '):
        closesub()
        if ch: out.append('</section>')
        t = plain(l[3:]); s = slug(t); toc.append([s, t, []]); ch = True
        out.append(f'<section class="ch" id="{s}"><h2 data-t="{t}">{t}{tools(t)}</h2>'); i += 1; continue
    if l.startswith('### '):
        closesub(); t = plain(l[4:]); s = slug(t); toc[-1][2].append((s, t)); sub = True
        out.append(f'<div class="sub" id="{s}"><h3 data-t="{t}">{t}{tools(t)}</h3>'); i += 1; continue
    if l.startswith('*Diagram:'):
        cap = re.match(r'\*Diagram: (.+?) \(', l)[1]; i += 1
        while not md[i].strip(): i += 1
        while md[i].strip(): i += 1
        out.append(f'<figure><figcaption>{inl(cap)}</figcaption>{FIGS[fig]}</figure>'); fig += 1; continue
    if l.startswith('|'):
        rows = []
        while i < len(md) and md[i].startswith('|'):
            rows.append([c.strip() for c in re.split(r'(?<!\\)\|', md[i])[1:-1]]); i += 1
        hd, body = rows[0], rows[2:]
        cls = 'stack' if len(hd) > 2 else ''
        h = ''.join(f'<th scope="col">{inl(c)}</th>' for c in hd)
        b = ''.join('<tr>' + ''.join(f'<td data-l="{plain(hd[n])}">{inl(c)}</td>' for n, c in enumerate(r)) + '</tr>' for r in body)
        out.append(f'<div class="tbl"><table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table><button type="button" class="btn small" data-a="table">Копіювати таблицю</button></div>')
        if toc[-1][1].startswith('Формати') : out.append(CALC)
        continue
    m = re.match(r'(- \[[ x]\] |- |\d+\. )', l)
    if m:
        kind = 'check' if '[' in m[1] else 'ul' if m[1][0] == '-' else 'ol'; items = []
        while i < len(md) and (mm := re.match(r'(- \[[ x]\] |- |\d+\. )(.*)', md[i])): items.append(mm[2]); i += 1
        if kind == 'check':
            out.append('<div class="chk"><p class="cnt"><b id="chk-n">0 з %d</b><button type="button" class="btn small" id="chk-r">Зняти галочки</button></p><ul>' % len(items) + ''.join(f'<li><label for="ck{n}"><input type="checkbox" id="ck{n}"><span>{inl(x)}</span></label></li>' for n, x in enumerate(items)) + '</ul></div>')
        else: out.append(f'<{kind}>' + ''.join(f'<li>{inl(x)}</li>' for x in items) + f'</{kind}>')
        if toc[-1][2] and toc[-1][2][-1][1].startswith('Що запитати'): out.append('<button type="button" class="btn" data-a="copysub">Копіювати всі питання</button>')
        continue
    par = []
    while i < len(md) and md[i].strip() and not re.match(r'(#|\||- |\d+\. |\*Diagram)', md[i]): par.append(md[i].rstrip('\\')); i += 1
    if not par: raise SystemExit(f'рядок {i}: {md[i]!r}')
    out.append(f'<p>{inl(" ".join(par))}</p>')
    if toc[-1][2] and toc[-1][2][-1][1].startswith('Що написати'):
        out.append(f'<div class="tpl"><h4>Шаблон листа</h4><pre id="tpl">{ORDER}</pre><button type="button" class="btn" data-a="tpl">Копіювати шаблон</button></div>')
closesub(); out.append('</section>')
assert fig == 5, fig
GROUPS = [('Основи', 3), ('Файл', 5), ('Виробництво', 2), ('Здача в друк', 3), ('Довідка', 2)]
assert sum(n for _, n in GROUPS) == len(toc), [t[1] for t in toc]
nav, n = '', 0
for g, c in GROUPS:
    nav += f'<h2>{g}</h2><ul>'
    for s, t, subs in toc[n:n+c]:
        nav += f'<li><a href="#{s}">{t}</a>' + ('<ul>' + ''.join(f'<li><a href="#{a}">{b}</a></li>' for a, b in subs) + '</ul>' if subs else '') + '</li>'
    nav += '</ul>'; n += c
ids = {t: s for s, t, _ in toc}; [ids.setdefault(b, a) for _, _, ss in toc for a, b in ss]
# ---------- обкладинка: справжні растрові сітки під різними кутами ----------
def disc(cx, cy, R, ang, col):
    p, a = 13.5, math.radians(ang); ca, sa = math.cos(a), math.sin(a); o = []
    N = int(R/p)+2
    for u in range(-N, N+1):
        for v in range(-N, N+1):
            x, y = (u*ca-v*sa)*p, (u*sa+v*ca)*p; d = math.hypot(x, y)/R
            if d < 1: o.append(f'<circle cx="{cx+x:.1f}" cy="{cy+y:.1f}" r="{p*.66*(1-d*d)**.42:.1f}"/>')
    return f'<g fill="{col}">{"".join(o)}</g>'
reg = lambda x, y: f'<g fill="none" stroke="#161616" stroke-width="1.5"><circle cx="{x}" cy="{y}" r="7"/><path d="M{x-12} {y}h24M{x} {y-12}v24"/></g>'
hero = f'''<svg class="sheet" viewBox="0 0 560 600" role="img" aria-label="Друкарський аркуш: три растрові сітки, блакитна, пурпурова й жовта, накладаються і дають інші кольори"><rect x="12" y="14" width="548" height="586" fill="#161616"/><rect width="548" height="586" fill="#fff"/>
<g class="ink">{disc(274,206,148,0,"#ffe000")}{disc(190,346,148,15,"#00a5e3")}{disc(358,346,148,75,"#e5007e")}</g>
<path d="M44 14v22M14 44h22M504 14v22M534 44h-22M44 572v-22M14 542h22M504 572v-22M534 542h-22" stroke="#161616" stroke-width="1.500"/>{reg(274,25)}{reg(25,293)}{reg(523,293)}
<g font-size="17" font-weight="700" fill="#161616"><text x="404" y="112">жовта, Y</text><text x="54" y="516">блакитна, C</text><text x="494" y="516" text-anchor="end">пурпурова, M</text></g>
<g transform="translate(214 556)"><rect width="30" height="20" fill="#00a5e3"/><rect x="30" width="30" height="20" fill="#e5007e"/><rect x="60" width="30" height="20" fill="#ffe000"/><rect x="90" width="30" height="20" fill="#161616"/></g></svg>'''
ver = __import__('hashlib').md5((ROOT/'style.css').read_bytes()+(ROOT/'app.js').read_bytes()).hexdigest()[:8]
go = lambda t: '#' + ids[t]
page = f'''<!doctype html><html lang="uk"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Довідник з друку</title>
<meta name="description" content="Як працює друк і як підготувати файл, щоб його не повернули: вильоти, папір, колір, наліпки, чекліст."><meta property="og:title" content="Довідник з друку"><meta property="og:description" content="Як працює друк і як підготувати файл, щоб його не повернули."><meta property="og:image" content="https://arewe-art.github.io/druk-dovidnyk/og.png"><meta property="og:type" content="website">
<link rel="icon" href="favicon.svg"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Geologica:wght@600;800&family=Golos+Text:wght@400;600;700&display=swap"><link rel="stylesheet" href="style.css?v={ver}"></head><body>
<a class="skip" href="#{toc[0][0]}">До тексту</a>
<header class="bar"><button type="button" id="b-menu" class="tb only-m" aria-expanded="false" aria-controls="nav">{ic("menu")}<span>Зміст</span></button><a class="home" href="#top">Довідник з друку</a><button type="button" id="b-find" class="tb find">{ic("find")}<span>Пошук</span></button><span class="size" role="group" aria-label="Розмір тексту"><button type="button" id="b-less" class="tb" aria-label="Менший текст">А−</button><button type="button" id="b-more" class="tb" aria-label="Більший текст">А+</button></span><button type="button" id="b-notes" class="tb">{ic("note")}<span>Нотатки</span> <b id="n-n" hidden>0</b></button><a class="tb pdf" href="dovidnyk-z-druku.pdf" download>{ic("pdf")}<span>PDF</span></a><i id="prog"></i></header>
<div class="hero" id="top"><div class="hero-t"><h1>Як підготувати файл до друку</h1><p>Від того, як фарба лягає на папір, до листа в друкарню. Без попередніх знань.</p>
<nav class="start" aria-label="З чого почати"><a href="{go("Як працює друк")}"><b>Я вперше про це читаю</b>Почати з основ</a><a href="{go("Чекліст і питання до друкарні")}"><b>Здаю файл сьогодні</b>Одразу до чекліста</a><a href="{go("Стікери й контурна порізка")}"><b>Роблю наліпки</b>Контур і відстані</a><a href="{go("Типові помилки")}"><b>Файл повернули</b>Знайти причину</a></nav></div>{hero}</div>
<div class="wrap"><nav id="nav" aria-label="Зміст">{nav}</nav><main>{"".join(out)}</main></div>
<footer><p>Вимоги друкарень різняться, тому перед замовленням звір цифри зі своєю.</p><p><a href="dovidnyk-z-druku.pdf" download>Завантажити PDF</a><a href="src/dovidnyk.md" download>Завантажити текст</a><span>Оновлено 29 грудня 2026</span></p></footer>
<div id="sel" hidden><button type="button" id="s-copy">{ic("copy")}Копіювати</button><button type="button" id="s-note">{ic("note")}У нотатки</button></div><div id="tip" role="tooltip" hidden></div><div id="toast" role="status"></div>
<dialog id="d-find" aria-label="Пошук"><form method="dialog"><input id="q" type="search" placeholder="Наприклад, вильоти" aria-label="Що шукати" autocomplete="off"><button class="tb" aria-label="Закрити">{ic("x")}</button></form><div id="res"></div></dialog>
<dialog id="d-notes" aria-label="Нотатки"><form method="dialog"><h2>Нотатки</h2><button class="tb" aria-label="Закрити">{ic("x")}</button></form><div id="list"></div><p class="acts"><button type="button" class="btn" id="n-copy">Копіювати все</button><button type="button" class="btn" id="n-save">Завантажити</button><button type="button" class="btn" id="n-clear">Очистити</button></p></dialog>
<script>const IDS={__import__("json").dumps(ids, ensure_ascii=False)}</script><script src="app.js?v={ver}"></script></body></html>'''
(ROOT/'index.html').write_text(page, encoding='utf8', newline='\n')
print('ok', len(page), len(toc), 'розділів', sum(len(t[2]) for t in toc), 'підрозділів')
