"""Збирає сайт (сторінка на розділ) з dovidnyk.md. Запуск: py -3 -X utf8 src/build.py"""
import re, html, math, pathlib, json, hashlib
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
    t = re.sub(r'\[([^\]]+)\]\((?:<([^>]+)>|([^)\s]+))\)', lambda m: k(f'<a href="{html.escape(m[2] or m[3])}"' + (' target="_blank" rel="noopener">' if (m[2] or m[3]).startswith('http') else '>')) + m[1] + k('</a>'), t)
    t = html.escape(t, quote=False)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    return re.sub(r'\x00(\d+)\x00', lambda m: keep[int(m[1])], t)
plain = lambda t: re.sub('<[^>]+>', '', inl(t))
IC = {'copy': '<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V5a1 1 0 0 0-1-1H5a1 1 0 0 0-1 1v10a1 1 0 0 0 1 1h3"/>',
 'link': '<path d="M10 14a4 4 0 0 0 6 .4l3-3a4 4 0 0 0-5.700-5.700l-1.500 1.500M14 10a4 4 0 0 0-6-.4l-3 3a4 4 0 0 0 5.700 5.700l1.500-1.500"/>',
 'note': '<path d="M6 3h12v18l-6-4-6 4z"/>', 'menu': '<path d="M4 6h16M4 12h16M4 18h16"/>',
 'find': '<circle cx="11" cy="11" r="6.500"/><path d="m16 16 4.500 4.500"/>', 'x': '<path d="m6 6 12 12M18 6 6 18"/>',
 'more': '<circle cx="5" cy="12" r="1.2"/><circle cx="12" cy="12" r="1.2"/><circle cx="19" cy="12" r="1.2"/>', 'home': '<path d="M4 11 12 4l8 7v9h-5v-6H9v6H4z"/>', 'chat': '<path d="M4 5h16v11H11l-5 4v-4H4z"/><path d="M8 9h8M8 12h5"/>', 'check': '<rect x="4" y="4" width="16" height="16" rx="3"/><path d="m8 12 3 3 5-6"/>', 'text': '<path d="M3 18 8 6l5 12M5 14h6M14 18l3.500-8 3.500 8M15.200 15.500h4.600"/>', 'left': '<path d="M19 12H5m6-6-6 6 6 6"/>', 'right': '<path d="M5 12h14m-6-6 6 6-6 6"/>',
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
CALC = '''<form class="calc" id="calc" onsubmit="return false"><h3>Порахувати розмір файлу</h3><div class="row">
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
class Page: pass
pages, cur, i, fig, sub = [], None, 1, 0, False
def put(h): cur.out.append(h)
def closesub():
    global sub
    if sub: put('</section>'); sub = False
while i < len(md):
    l = md[i]
    if not l.strip(): i += 1; continue
    if l.startswith('## '):
        if cur: closesub()
        cur = Page(); cur.t = plain(l[3:]); cur.id = slug(cur.t); cur.subs = []; cur.out = []; pages.append(cur); i += 1; continue
    if l.startswith('### '):
        closesub(); t = plain(l[4:]); s = slug(t); cur.subs.append((s, t)); sub = True
        put(f'<section class="sub" id="{s}" data-t="{t}"><div class="hd"><h2>{t}</h2><button type="button" class="more" data-more aria-haspopup="dialog" aria-label="Дії з розділом: {t}">{ic("more")}</button></div>'); i += 1; continue
    if l.startswith('```'):
        buf = []; i += 1
        while not md[i].startswith('```'): buf.append(md[i]); i += 1
        i += 1; put(f'<div class="tpl"><pre>{html.escape(chr(10).join(buf), quote=False)}</pre><button type="button" class="btn" data-a="pre">Копіювати текст</button></div>'); continue
    if l.startswith('*Diagram:'):
        cap = re.match(r'\*Diagram: (.+?) \(', l)[1]; i += 1
        while not md[i].strip(): i += 1
        while md[i].strip(): i += 1
        put(f'<figure><figcaption>{inl(cap)}</figcaption>{FIGS[fig]}</figure>'); fig += 1; continue
    if l.startswith('|'):
        rows = []
        while i < len(md) and md[i].startswith('|'):
            rows.append([c.strip() for c in re.split(r'(?<!\\)\|', md[i])[1:-1]]); i += 1
        hd, body = rows[0], rows[2:]
        cls = 'stack' if len(hd) > 2 else ''
        h = ''.join(f'<th scope="col">{inl(c)}</th>' for c in hd)
        b = ''.join('<tr>' + ''.join(f'<td data-l="{plain(hd[n])}">{inl(c)}</td>' for n, c in enumerate(r)) + '</tr>' for r in body)
        put(f'<div class="tbl"><table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table><button type="button" class="lnk" data-a="table">Копіювати таблицю</button></div>')
        if cur.t.startswith('Формати'): put(CALC)
        continue
    m = re.match(r'(- \[[ x]\] |- |\d+\. )', l)
    if m:
        kind = 'check' if '[' in m[1] else 'ul' if m[1][0] == '-' else 'ol'; items = []
        while i < len(md) and (mm := re.match(r'(- \[[ x]\] |- |\d+\. )(.*)', md[i])): items.append(mm[2]); i += 1
        if kind == 'check':
            put('<div class="chk"><p class="cnt"><b id="chk-n">0 з %d</b><button type="button" class="lnk" id="chk-r">Зняти галочки</button></p><ul>' % len(items) + ''.join(f'<li><label for="ck{n}"><input type="checkbox" id="ck{n}"><span>{inl(x)}</span></label></li>' for n, x in enumerate(items)) + '</ul></div>')
        else: put(f'<{kind}>' + ''.join(f'<li>{inl(x)}</li>' for x in items) + f'</{kind}>')
        if cur.subs and cur.subs[-1][1].startswith('Що запитати'): put('<button type="button" class="btn" data-a="sub">Копіювати всі питання</button>')
        continue
    par = []
    while i < len(md) and md[i].strip() and not re.match(r'(#|\||- |\d+\. |\*Diagram|```)', md[i]): par.append(md[i].rstrip('\\')); i += 1
    if not par: raise SystemExit(f'рядок {i}: {md[i]!r}')
    put(f'<p>{inl(" ".join(par))}</p>')
    if cur.subs and cur.subs[-1][1].startswith('Що написати'):
        put(f'<div class="tpl"><h3>Шаблон листа</h3><pre id="tpl">{ORDER}</pre><button type="button" class="btn" data-a="tpl">Копіювати шаблон</button></div>')
closesub()
assert fig == 5, fig
# групи меню й короткий опис кожного розділу для головної
GROUPS = [('Замовлення', ['Від ідеї до тиражу: порядок, ціни, строки', 'Готові тексти, які лишилось скопіювати', 'Переклад із друкарської на людську', 'Що перевірити, перш ніж казати «дякую»']),
 ('Основи', ['Фарба, крапки й шлях від файлу до виробу', 'Вісім правил, якщо часу мало', 'Вильоти, безпечна зона, мітки']),
 ('Файл', ['Готові розміри й калькулятор', 'PDF, TIFF, SVG та як називати файли', 'Скільки пікселів потрібно', 'CMYK, Pantone, профілі, чорний', 'Найменший текст і найтонша лінія']),
 ('Виробництво', ['Надріз, вирізка, контур, відстані', 'Офсет, цифра, УФ, шовкотрафарет', 'Крейдований, офсетний, самоклейка, вініл', 'Ламінація, лак, фольга, згини']),
 ('Для гурту', ['Футболки, худі, шопери, значки, нашивки', 'Конверт, етикетка, буклет', 'Задник, банер, плакат, квиток, перепустка', 'Коробки, розгортка, зразок']),
 ('Здача в друк', ['Affinity, Illustrator, Photoshop, Corel', 'Галочки, питання й шаблон листа', 'Симптом, причина, рішення']),
 ('Довідка', ['Слова, які почуєш у друкарні', 'Звідки взято цифри'])]
flat = [(g, d) for g, ds in GROUPS for d in ds]
assert len(flat) == len(pages), [p.t for p in pages]
for p, (g, d) in zip(pages, flat): p.g, p.d, p.url = g, d, p.id + '.html'
HREF = {}
for p in pages:
    HREF[p.t] = p.url
    for s, t in p.subs: HREF.setdefault(t, f'{p.url}#{s}')
# ---------- підказки до термінів: ставляться під час збірки, на сторінці нічого не перемальовується ----------
A = '[а-яіїєґ]*'
TERMS = [(f'вильот{A}', 'Вильоти', 'Запас фону за лінією обрізу, зазвичай 2–3 мм. Його друкують і зрізають.', 'Вильоти'), (f'безпечн{A} зон{A}', 'Безпечна зона', 'Внутрішній відступ від обрізу. Усе важливе лежить усередині неї.', 'Безпечна зона'), (f'ліні{A} обрізу', 'Лінія обрізу', 'Де закінчується готовий виріб.', 'Обрізний формат'), ('CMYK', 'CMYK', 'Чотири фарби друку: блакитна, пурпурова, жовта й чорна.', 'CMYK'), (r'spot(?:-кольор\w*|-колір)?', 'Spot-колір', 'Окремий канал із власною назвою: спеціальна фарба або команда, наприклад «різати».', 'Spot-колір'), ('Pantone', 'Pantone', 'Каталог готових фарб із номерами.', 'Pantone'), ('overprint', 'Overprint', 'Друк поверх нижнього кольору, без вирізання фону під об’єктом.', 'Overprint, білило й лак'), ('K100', 'K100', 'Лише чорна фарба на 100 %, без блакитної, пурпурової й жовтої.', 'Насичений чорний'), (f'сум{A} фарб', 'Сума фарб, TAC', 'Скільки фарби лягає в одну точку, якщо скласти чотири числа CMYK.', 'Сума фарб'), (f'профіл{A}', 'Профіль', 'Описує, який колір дає ця фарба на цьому папері.', 'Профілі'), ('dpi', 'dpi', 'Скільки точок зображення припадає на дюйм, тобто на 25,4 мм.', 'PPI, DPI і LPI'), ('растр(?:овий|ова|ове|ового|і|у|ом)?', 'Растр', 'Зображення з пікселів. Якщо збільшити, стає нечітким.', 'Растр'), (f'вектор{A}', 'Вектор', 'Графіка з ліній за координатами. Чітка в будь-якому розмірі.', 'Вектор'), ('крив(?:і|их)', 'Криві', 'Текст, перетворений на векторні форми. Шрифт уже не потрібен.', 'Шрифти й лінії'), (f'ламінаці{A}', 'Ламінація', 'Тонка прозора плівка поверх друку. Захищає від води й подряпин.', 'Ламінація'), (f'біг(?:уванн{A}|увати)', 'Бігування', 'Продавлена канавка, щоб щільний папір згинався рівно.', 'Бігування'), (f'крейдован{A}', 'Крейдований папір', 'Папір із гладким мінеральним шаром. Фарба лишається зверху, тому колір яскравий.', 'Крейдований папір'), (f'підкладк{A}', 'Підкладка', 'Папір, з якого знімають наліпку.', 'З чого складається наліпка'), (f'плотер{A}', 'Плотер', 'Машина з ножем, яка ріже за векторною лінією.', 'Плотер і його мітки'), ('kiss cut', 'Kiss cut', 'Надріз плівки, підкладка лишається цілою.', 'Kiss cut'), ('die cut', 'Die cut', 'Різ наскрізь, разом із підкладкою.', 'Die cut'), ('RIP', 'RIP', 'Програма, що перетворює файл на растрові крапки для машини.', 'Шлях від файлу до готового виробу'), (f'білил{A}', 'Білило', 'Окрема біла фарба для прозорих і кольорових матеріалів.', 'Overprint, білило й лак'), ('муар', 'Муар', 'Небажаний візерунок від накладання растрових сіток.', 'Як із чотирьох фарб виходять відтінки')]
RX = re.compile(r'(?<![\w])(?:' + '|'.join(f'({t[0]})' for t in TERMS) + r')(?![\w])', re.I)
def terms(p):
    if p.g == 'Довідка' or p.t == 'Типові помилки': return ''.join(p.out)
    seen, stack, o = set(), [], []
    for tok in re.split(r'(<[^>]+>)', ''.join(p.out)):
        if tok.startswith('<'):
            m = re.match(r'<(/?)([a-z0-9]+)', tok, re.I)
            if m and m[1]:
                while stack and stack.pop()[0] != m[2]: pass
            elif m and m[2] not in ('input', 'br', 'img') and not tok.endswith('/>'): stack.append((m[2], tok))
            o.append(tok); continue
        names = {s[0] for s in stack}
        if not names & {'p', 'li', 'td'} or names & {'a', 'code', 'button', 'figure', 'label', 'form', 'pre', 'h2', 'th'}: o.append(tok); continue
        def f(m):
            k = next(n for n, g in enumerate(m.groups()) if g is not None); t = TERMS[k]; h = HREF[t[3]]
            if k in seen or h.split('#')[0] == p.url: return m[0]
            seen.add(k); return f'<span class="term" role="button" tabindex="0" data-n="{t[1]}" data-d="{html.escape(t[2])}" data-h="{h}">{m[0]}</span>'
        o.append(RX.sub(f, tok))
    return ''.join(o)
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

ver = hashlib.md5(b''.join((ROOT/f).read_bytes() for f in ('style.css', 'app.js')) + '\n'.join(md).encode() + pathlib.Path(__file__).read_bytes()).hexdigest()[:8]
SITE = 'https://arewe-art.github.io/druk-dovidnyk/'
def menu(now=None):
    h = f'<a class="m-home" href="./"{" aria-current=page" if now is None else ""}>Головна</a><a class="m-home" href="chatgpt.html"{" aria-current=page" if now == "cg" else ""}>Помічник у ChatGPT</a><a class="m-home" href="knyha.html"{" aria-current=page" if now == "book" else ""}>Читати все як книгу</a>'
    for g, _ in GROUPS:
        h += f'<h2>{g}</h2><ul>' + ''.join(f'<li><a href="{"#" + p.id if now == "book" else p.url}"{" aria-current=page" if p is now else ""}>{p.t}</a></li>' for p in pages if p.g == g) + '</ul>'
    return h
CHK = next(p for p in pages if p.t.startswith('Чекліст'))
EARLY = "<script>try{var d=document.documentElement,g=function(k){return JSON.parse(localStorage.getItem('druk-'+k))},t=g('theme'),f=g('fs');if(t)d.dataset.theme=t;if(f)d.style.setProperty('--k',1+f*.09)}catch(e){}</script>"
def shell(title, desc, url, body, now=None, cls=''):
    tab = lambda i, h, n, id, on='': f'<a href="{h}" id="{id}"{on}>{ic(i)}<span>{n}</span></a>'
    return f"""<!doctype html><html lang="uk"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>{title}</title><meta name="description" content="{desc}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:image" content="{SITE}og.png"><meta property="og:type" content="website"><link rel="canonical" href="{SITE}{url}">
<link rel="icon" href="favicon.svg"><link rel="apple-touch-icon" href="icons/180.png"><link rel="manifest" href="manifest.webmanifest"><meta name="theme-color" content="#ffe000">
{"".join(f'<link rel="preload" href="fonts/{f}.woff2" as="font" type="font/woff2" crossorigin>' for f in ("golos-cyrillic", "geologica-cyrillic", "golos-latin"))}<link rel="stylesheet" href="style.css?v={ver}">{EARLY}
<script type="speculationrules">{{"prefetch":[{{"where":{{"href_matches":"/*.html"}},"eagerness":"moderate"}}]}}</script></head><body class="{cls}">
<a class="skip" href="#text">До тексту</a>
<header class="bar"><a class="home" href="./">Хелп Марічці</a><a class="tb find" href="./#zmist" data-open="d-find">{ic("find")}<span>Пошук</span></a><a class="tb keep" href="./#zmist" data-open="d-notes">{ic("note")}<span>Нотатки</span> <b class="nn" hidden>0</b></a><a class="tb" href="dovidnyk-z-druku.pdf" data-open="d-view">{ic("text")}<span>Вигляд</span></a></header>
{body}
<nav class="tabs" aria-label="Швидкі дії">{tab("home", "./", "Головна", "t-home", ' aria-current="page"' if now is None else "")}{tab("menu", "./#zmist", "Довідник", "t-nav", ' data-open="d-nav"')}{tab("chat", "chatgpt.html", "Помічник", "t-cg", ' aria-current="page"' if now == "cg" else "")}{tab("find", "./#zmist", "Пошук", "t-find", ' data-open="d-find"')}{tab("text", "dovidnyk-z-druku.pdf", "Вигляд", "t-view", ' data-open="d-view"')}</nav>
<div id="sel" hidden><button type="button" id="s-copy">{ic("copy")}Копіювати</button><button type="button" id="s-note">{ic("note")}У нотатки</button></div><div id="toast" role="status"></div>
<dialog id="d-nav" class="full" aria-label="Зміст"><div class="dh"><b>Зміст</b><button type="button" class="tb" data-x aria-label="Закрити">{ic("x")}</button></div><nav class="side dlg" aria-label="Усі розділи">{menu(now)}</nav></dialog>
<dialog id="d-find" class="full" aria-label="Пошук"><div class="dh"><input id="q" type="search" enterkeyhint="search" placeholder="Що шукаєш? Наприклад, вильоти" aria-label="Що шукати" autocomplete="off"><button type="button" class="tb" data-x aria-label="Закрити">{ic("x")}</button></div><div id="res"></div></dialog>
<dialog id="d-notes" class="full right" aria-label="Нотатки"><div class="dh"><b>Нотатки</b><button type="button" class="tb" data-x aria-label="Закрити">{ic("x")}</button></div><div id="list"></div><p class="acts"><button type="button" class="btn" id="n-copy">Копіювати все</button><button type="button" class="btn" id="n-save">Завантажити</button><button type="button" class="btn" id="n-clear">Очистити</button></p></dialog>
<dialog id="d-view" class="sheet-d" aria-label="Вигляд"><div class="dh"><b>Вигляд</b><button type="button" class="tb" data-x aria-label="Закрити">{ic("x")}</button></div><div class="in"><p class="lb">Розмір тексту</p><div class="seg" id="v-fs"><button type="button" data-v="-1">Менший</button><button type="button" data-v="0">Звичайний</button><button type="button" data-v="2">Більший</button><button type="button" data-v="4">Великий</button></div><p class="lb">Тема</p><div class="seg" id="v-th"><button type="button" data-v="">Як на пристрої</button><button type="button" data-v="light">Світла</button><button type="button" data-v="dark">Темна</button></div><p class="lb">Забрати з собою</p><p class="get"><a class="btn" href="dovidnyk-z-druku.pdf" download>Завантажити PDF</a><button type="button" class="btn" id="v-app" hidden>Встановити на телефон</button></p><p class="hint" id="v-ios" hidden>Щоб додати на екран iPhone, натисни «Поділитися», а тоді «На початковий екран».</p></div></dialog>
<dialog id="d-tip" class="sheet-d" aria-label="Пояснення терміна"><div class="dh"><b id="tip-n"></b><button type="button" class="tb" data-x aria-label="Закрити">{ic("x")}</button></div><div class="in"><p id="tip-d"></p><p class="get"><a class="btn" id="tip-h" href="./">Читати докладніше</a></p></div></dialog>
<dialog id="d-more" class="sheet-d" aria-label="Дії з розділом"><div class="dh"><b id="more-n"></b><button type="button" class="tb" data-x aria-label="Закрити">{ic("x")}</button></div><div class="in list"><button type="button" data-do="copy">{ic("copy")}Копіювати текст</button><button type="button" data-do="note">{ic("note")}Додати в нотатки</button><button type="button" data-do="link">{ic("link")}Копіювати посилання</button></div></dialog>
<script src="app.js?v={ver}"></script></body></html>"""
def article(p):
    return f'<article id="{p.id}" data-t="{p.t}"><h1>{p.t}</h1>'
for n, p in enumerate(pages):
    toc = ''.join(f'<li><a href="#{s}">{t}</a></li>' for s, t in p.subs)
    many = len(p.subs) > 1
    pv = pages[n-1] if n else None; nx = pages[n+1] if n+1 < len(pages) else None
    acts = f'<p class="page-acts"><button type="button" class="lnk" data-a="page">{ic("copy")}Копіювати сторінку</button><button type="button" class="lnk" data-a="pagenote">{ic("note")}У нотатки</button></p>'
    inner = f'<details class="here"><summary>На цій сторінці</summary><ul>{toc}</ul></details>' if many else ''
    pn = '<nav class="pn" aria-label="Сусідні розділи">' + (f'<a class="pv" href="{pv.url}">{ic("left")}<span>Назад<b>{pv.t}</b></span></a>' if pv else '<span></span>') + (f'<a class="nx" href="{nx.url}"><span>Далі<b>{nx.t}</b></span>{ic("right")}</a>' if nx else f'<a class="nx" href="./"><span>Кінець довідника<b>На головну</b></span>{ic("right")}</a>') + '</nav>'
    body = f'<div class="wrap"><nav class="side" id="side" aria-label="Розділи">{menu(p)}</nav><script>{{const s=document.getElementById("side"),a=s.querySelector("[aria-current]");s.scrollTop=Math.max(0,a.offsetTop-s.clientHeight/2)}}</script><main id="text"><p class="crumb">{p.g}, розділ {n+1} з {len(pages)} · <a href="knyha.html#{p.id}">Читати як книгу</a></p>{article(p)}{acts}{inner}{terms(p)}</article>{pn}</main><aside class="toc">{f"<h2>На цій сторінці</h2><ul>{toc}</ul>" if many else ""}</aside></div>'
    (ROOT/p.url).write_text(shell(f'{p.t} · Хелп Марічці з друком', p.d + '.', p.url, body, p, 'doc'), encoding='utf8', newline='\n')
# ---------- книга: увесь довідник однією сторінкою ----------
IN = {p.url: '#' + p.id for p in pages}
def inbook(h): return re.sub(r'((?:href|data-h)=")([a-z0-9-]+\.html)(#[a-z0-9-]+)?"', lambda m: f'{m[1]}{m[3] or IN[m[2]]}"' if m[2] in IN else m[0], h)
bk, gg = '', None
for p in pages:
    if p.g != gg: gg = p.g; bk += f'<p class="part">{gg}</p>'
    bk += f'<article id="{p.id}" data-t="{p.t}"><div class="hd"><h1>{p.t}</h1><button type="button" class="more" data-more aria-haspopup="dialog" aria-label="Дії з розділом: {p.t}">{ic("more")}</button></div>{inbook(terms(p))}</article>'
btoc = ''.join(f'<li><a href="#{p.id}">{p.t}</a></li>' for p in pages)
book = f"""<div class="wrap wb"><nav class="side" id="side" aria-label="Зміст книги">{menu("book")}</nav><main id="text" class="bookm"><p class="btitle">Хелп Марічці з друком: книга</p><p>Увесь довідник підряд. Можна просто гортати й читати, а місце, де зупинишся, сайт запам'ятає.</p>
<p id="bmark" hidden></p><script>try{{const l=JSON.parse(localStorage.getItem("druk-book"));if(l&&/^[a-z0-9-]+$/.test(l.id)&&!location.hash){{const c=document.getElementById("bmark"),a=document.createElement("a");a.className="btn";a.href="#"+l.id;a.textContent="Продовжити: "+l.t;c.append(a);c.hidden=false}}}}catch(e){{}}</script>
<details class="here bh"><summary>Зміст книги</summary><ul>{btoc}</ul></details>{bk}<p class="fin">Кінець. <a href="./">На головну</a></p></main></div>"""
(ROOT/'knyha.html').write_text(shell('Книга · Хелп Марічці з друком', 'Увесь довідник про друк на одній сторінці.', 'knyha.html', book, 'book', 'doc book-page'), encoding='utf8', newline='\n')
# ---------- головна ----------
OLD = json.loads((ROOT/'src/old_links.json').read_text(encoding='utf8')) if (ROOT/'src/old_links.json').exists() else {}
where = {s: p.url if s == p.id else f'{p.url}#{s}' for p in pages for s in [p.id] + [a for a, _ in p.subs]}
where.update({k: where[v] for k, v in OLD.items()})
go = lambda t: HREF[t]
cards = ''.join(f'<section><h2>{g}</h2><ul>' + ''.join(f'<li><a href="{p.url}"><b>{p.t}</b>{p.d}</a></li>' for p in pages if p.g == g) + '</ul></section>' for g, _ in GROUPS)
NEED = [('Замовити друк', 'З чого почати й у якому порядку', 'Як замовити друк'), ('Написати дизайнеру чи друкарні', 'Готові тексти, скопіювати й дописати', 'Завдання дизайнеру й листи'), ('Друкарня повернула файл', 'Що вони мали на увазі й хто виправляє', 'Що каже друкарня'), ('Прийшов файл від дизайнера', 'Що перевірити самій, без програм', 'Файл від дизайнера'), ('Відправляю в друк', 'Чекліст із 12 пунктів', 'Чекліст і питання до друкарні'), ('Приїхав тираж', 'Що подивитися одразу', 'Готовий тираж')]
WHAT = [('Футболки й мерч', 'Одяг і мерч'), ('Наліпки', 'Стікери й контурна порізка'), ('Афіші', 'Афіші й плакати'), ('Банер на сцену', 'Задник і банери'), ('Квитки й перепустки', 'Квитки й перепустки'), ('Вініл', 'Вініл'), ('CD', 'CD'), ('Коробки', 'Пакування')]
home = f"""<script>{{const m={json.dumps(where)},h=location.hash.slice(1);if(m[h])location.replace(m[h])}}</script>
<div class="hero"><div class="hero-t"><h1>Хелп Марічці з друком</h1><p>Вильоти, криві, CMYK, «контура не збігаються»… Тут зібрано все, щоб розібратися самій. А ще можна запустити собі помічника в ChatGPT, бо питання про друк чомусь завжди виникають об одинадцятій вечора.</p>
<nav class="start" aria-label="З чого почати"><a href="chatgpt.html"><b>Запустити помічника</b><span>Свій друкарський експерт у ChatGPT</span></a><a href="#zmist"><b>Розібратися самій</b><span>Довідник за розділами</span></a><a href="knyha.html"><b>Читати як книгу</b><span>Усе підряд на одній сторінці</span></a></nav></div>{hero}</div>
<main class="hub" id="text"><h2>Що зараз треба?</h2><div class="tiles">{"".join(f'<a href="{go(t) if t in HREF else t}"><b>{n}</b><span>{d}</span></a>' for n, d, t in NEED)}</div>
<h2>Що друкуємо?</h2><div class="chips">{"".join(f'<a href="{go(t)}">{n}</a>' for n, t in WHAT)}</div>
<h2 id="zmist">Усі розділи</h2><p id="cont" hidden></p><script>try{{const l=JSON.parse(localStorage.getItem("druk-last"));if(l&&/^[a-z0-9-]+\\.html$/.test(l.u)){{const c=document.getElementById("cont"),a=document.createElement("a");a.href=l.u;a.textContent=l.t;c.append("Минулого разу: ",a);c.hidden=false}}}}catch(e){{}}</script><div class="cards">{cards}</div></main>
<footer><p>Гарних концертів і тиражів без браку! А цифри перед замовленням завжди звіряй зі своєю друкарнею.</p><p><a href="dovidnyk-z-druku.pdf" download>Завантажити PDF</a><a href="src/dovidnyk.md" download>Завантажити текст</a><a href="chatgpt.html">Помічник для ChatGPT</a><span>Оновлено 29 грудня 2026</span></p></footer>"""
(ROOT/'index.html').write_text(shell('Хелп Марічці з друком', 'Усе про друк для гурту простими словами: мерч, наліпки, афіші, вініл, пакування, листи в друкарню. І помічник у ChatGPT.', '', home, None, 'is-home'), encoding='utf8', newline='\n')
# ---------- помічник для ChatGPT ----------
CG = ROOT/'src/chatgpt'; rd = lambda f: (CG/f).read_text(encoding='utf8').strip()
INS = rd('instrukciya.txt')
(ROOT/'druk-ekspert.txt').write_text('\n\n'.join(['ДРУКАРСЬКИЙ ЕКСПЕРТ: інструкція та база знань\nЯкщо цей файл додали в чат, працюй за інструкцією нижче.', '===== ІНСТРУКЦІЯ =====\n' + INS, '===== ЧАСТИНА 1 =====\n' + rd('1_robota_menedzherky.md'), '===== ЧАСТИНА 2 =====\n' + rd('2_merch_muzyka_scena.md'), '===== ЧАСТИНА 3 =====\n' + rd('3_dovidnyk_druk.md'), '===== ЧАСТИНА 4: скрипт перевірки файлів =====\n# PYTHON START\n' + rd('perevirka_failu.py') + '\n# PYTHON END']) + '\n', encoding='utf8', newline='\n')
ASK = ['Хочу 100 чорних футболок до концерту 20 березня. Що обрати і що спитати в друкарні?', 'Склади завдання дизайнеру на афішу А3', 'Друкарня відповіла ось це: … Що це означає і що мені робити?', 'Перевір файл від дизайнера. Виріб 148 на 210 мм, вильоти 2 мм. Можна віддавати в друк?', 'Приїхав тираж. Що перевірити просто зараз?', 'Поясни ще простіше']
FILE = '<a class="btn big" href="druk-ekspert.txt" download="druk-ekspert.txt">Завантажити файл знань</a>'
AI = SITE + 'ai.html'
PROMPT = f'Стань моїм друкарським експертом. Відкрий цю сторінку, прочитай її повністю й далі працюй за нею в цьому чаті: {AI} Коли треба подробиці, відкривай розділи, на які вона посилається. Якщо сторінка не відкрилась, скажи прямо й не вдавай, що прочитав.'
from urllib.parse import quote
cg = f"""<main class="one" id="text"><article id="chatgpt" data-t="Помічник у ChatGPT"><h1>Помічник у ChatGPT</h1>
<p>Це твій друкарський експерт у телефоні. Пояснить, чого хоче друкарня, складе завдання дизайнеру, напише листа й перевірить файл.</p>
<section class="sub way" id="shvydko"><h2>Швидко: одним повідомленням</h2><p>ChatGPT сам відкриє нашу сторінку й прочитає, як тобі допомагати. Працює в тому чаті, куди надіслано.</p>
<ol class="steps"><li><b>Скопіюй повідомлення.</b><br><button type="button" class="btn big" data-a="from" data-from="prompt">Скопіювати повідомлення</button></li><li><b>Встав його в новий чат</b> і надішли. <a href="https://chatgpt.com/?q={quote(PROMPT)}" target="_blank" rel="noopener">Відкрити ChatGPT</a></li><li><b>Напиши, що треба.</b> Наприклад: «Друкарня повернула файл, ось що написали».</li></ol>
<details class="ins"><summary>Що в цьому повідомленні</summary><pre id="prompt">{PROMPT}</pre></details></section>
<section class="sub way" id="nalashtuvannya"><h2>Назавжди: свій проєкт</h2><p>Кілька хвилин один раз, і кожен новий чат у проєкті вже все знає. Так надійніше, бо знання лежать у самому ChatGPT.</p><ol class="steps">
<li><b>Завантаж файл.</b> У ньому всі знання про друк.<br>{FILE}</li>
<li><b>Створи проєкт.</b> У ChatGPT натисни <b>+</b>, вибери новий проєкт (New project) і назви його «Друк».</li>
<li><b>Додай туди файл</b> <code>druk-ekspert.txt</code>. На телефоні він у «Завантаженнях» або «Файлах».</li>
<li><b>Скопіюй інструкцію.</b><br><button type="button" class="btn big" data-a="from" data-from="ins">Скопіювати інструкцію</button></li>
<li><b>Встав її в налаштування.</b> У проєкті відкрий <b>•••</b>, далі Project settings, поле Instructions, і збережи.</li>
<li><b>Пиши в чатах цього проєкту.</b></li></ol>
<p>Назви кнопок можуть трохи відрізнятися. Якщо в застосунку немає якогось пункту, відкрий chatgpt.com у браузері.</p>
<details class="ins"><summary>Текст інструкції</summary><pre id="ins">{html.escape(INS, quote=False)}</pre></details></section>
<section class="sub" id="zapytannya"><h2>Що можна запитати</h2><p>Натисни, щоб скопіювати.</p><div class="asks">{"".join(f'<button type="button" data-a="ask">{a}</button>' for a in ASK)}</div><p>Файл від дизайнера додавай сам, а не скриншотом: зі скриншота не видно розміру й кольорів. Вимоги своєї друкарні теж надсилай, вони головні.</p></section>
<section class="sub" id="vazhlyvo"><h2>Важливо</h2><ul><li>Чат може помилятися, останнє слово за друкарнею.</li><li>Ціни й строки бери тільки в друкарні.</li><li>Перед оплатою тиражу попроси письмове «файл підходить» і пробний зразок.</li></ul></section></article></main>"""
aiins = INS
for x, y in [('2. Файл druk-ekspert.txt: частина 1 (процес, ТЗ, листи, приймання), частина 2 (одяг, вініл, CD, сцена, пакування), частина 3 (основи, папір, колір, наліпки, помилки), частина 4 (скрипт перевірки файлів).', '2. Ця сторінка й розділи, на які вона посилається нижче. Відкрий потрібний розділ, перш ніж називати точні цифри.'), ('за шаблоном із частини 1', 'за шаблоном із розділу «Завдання дизайнеру й листи»'), ('Візьми скрипт із частини 4, між рядками PYTHON START і PYTHON END, виконай його в Python', 'Відкрий скрипт perevirka.txt (посилання нижче), виконай його код у Python')]:
    assert aiins.count(x) == 1, x; aiins = aiins.replace(x, y)
FACTS = rd('korotko.md')
(CG.parent.parent/'perevirka.txt').write_text(rd('perevirka_failu.py') + '\n', encoding='utf8', newline='\n')
def simple(t):
    o = []
    for blk in t.split('\n\n'):
        L = blk.split('\n')
        if L[0].startswith('## '): o.append(f'<h2>{inl(L[0][3:])}</h2>'); L = L[1:]
        if L and L[0].startswith('- '): o.append('<ul>' + ''.join(f'<li>{inl(x[2:])}</li>' for x in L) + '</ul>')
        elif L: o.append(f'<p>{inl(" ".join(L))}</p>')
    return ''.join(o)
(ROOT/'ai.html').write_text(f"""<!doctype html><html lang="uk"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Друкарський експерт: інструкція для ChatGPT</title><meta name="description" content="Інструкція й база знань про друк для чат-помічника."><link rel="icon" href="favicon.svg"><link rel="stylesheet" href="style.css?v={ver}"></head><body><main class="one" style="margin:auto;padding:28px 20px"><h1>Друкарський експерт: інструкція для ChatGPT</h1>
<p>Цю сторінку людина надсилає у свій чат, щоб він допомагав їй із друком. Якщо ти людина, тобі зручніше <a href="{SITE}chatgpt.html">тут</a>.</p>
<h2>Як працювати</h2><pre>{html.escape(aiins, quote=False)}</pre>{simple(FACTS)}
<h2>Розділи з подробицями</h2><ul>{"".join(f'<li><a href="{SITE}{p.url}">{p.t}</a>: {p.d}</li>' for p in pages)}</ul>
<h2>Файли</h2><ul><li><a href="{SITE}perevirka.txt">perevirka.txt</a>: код Python для перевірки PDF, SVG, TIFF, JPG і PNG</li><li><a href="{SITE}druk-ekspert.txt">druk-ekspert.txt</a>: уся база знань одним файлом</li></ul></main></body></html>""", encoding='utf8', newline='\n')
(ROOT/'chatgpt.html').write_text(shell('Помічник у ChatGPT · Хелп Марічці з друком', 'Як за хвилину зробити з ChatGPT друкарського експерта.', 'chatgpt.html', cg, 'cg', 'doc'), encoding='utf8', newline='\n')
# ---------- пошук, офлайн, друк ----------
idx = []
for p in pages:
    full = ''.join(p.out); parts = re.split(r'(?=<section class="sub")', full)
    for q in parts:
        m = re.match(r'<section class="sub" id="([^"]+)" data-t="([^"]+)"', q)
        q = re.sub(r'<div class="hd">.*?</div>|<button.*?</button>|<form.*?</form>|<svg.*?</svg>', ' ', q, flags=re.S)
        b = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', q))).strip()
        if m: idx.append([f'{p.url}#{m[1]}', m[2], p.t, b])
        else: idx.append([p.url, p.t, p.g, b])
(ROOT/'search.json').write_text(json.dumps(idx, ensure_ascii=False, separators=(',', ':')), encoding='utf8')
files = ['./', 'favicon.svg', 'manifest.webmanifest', 'icons/192.png', f'style.css?v={ver}', f'app.js?v={ver}', 'search.json', 'chatgpt.html', 'knyha.html'] + [p.url for p in pages] + [f'fonts/{f}.woff2' for f in ('golos-cyrillic', 'golos-latin', 'geologica-cyrillic', 'geologica-latin')]
(ROOT/'sw.js').write_text(f"""// згенеровано build.py: спершу мережа, без мережі збережена копія
const V='druk-{ver}',F={json.dumps(files)};
self.addEventListener('install',e=>e.waitUntil(caches.open(V).then(c=>c.addAll(F)).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('druk-')&&x!==V).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{{const r=e.request,u=new URL(r.url);if(r.method!=='GET'||u.origin!==location.origin||!u.pathname.startsWith(new URL(self.registration.scope).pathname))return;
 if(/\\.(woff2|png|svg)$/.test(u.pathname)||u.search.startsWith('?v=')){{e.respondWith(caches.match(r).then(h=>h||fetch(r)));return}}
 e.respondWith(fetch(r).catch(()=>caches.match(r,{{ignoreSearch:true}}).then(h=>h||(r.mode==='navigate'?caches.match('./'):Response.error()))))}});
""", encoding='utf8', newline='\n')
(ROOT/'manifest.webmanifest').write_text(json.dumps({'name': 'Хелп Марічці з друком', 'short_name': 'Хелп з друком', 'lang': 'uk', 'start_url': './', 'scope': './', 'display': 'standalone', 'background_color': '#ffe000', 'theme_color': '#ffe000', 'icons': [{'src': 'icons/192.png', 'sizes': '192x192', 'type': 'image/png'}, {'src': 'icons/512.png', 'sizes': '512x512', 'type': 'image/png'}, {'src': 'icons/512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'}]}, ensure_ascii=False), encoding='utf8')
(ROOT/'src/print.html').write_text(f'<!doctype html><html lang="uk"><head><meta charset="utf-8"><title>Довідник з друку</title><link rel="stylesheet" href="../style.css"></head><body class="book"><div class="hero"><div class="hero-t"><h1>Хелп Марічці з друком</h1><p>Довідник: від першої фарби на папері до готового тиражу.</p></div>{hero}</div><div class="book-toc"><h2>Зміст</h2><ol>' + ''.join(f'<li><a href="#{p.id}">{p.t}</a></li>' for p in pages) + '</ol></div>' + ''.join(article(p) + ''.join(p.out) + '</article>' for p in pages) + '</body></html>', encoding='utf8', newline='\n')
missing = [x for x in OLD if x not in where]
print('ok', ver, len(pages), 'сторінок', sum(len(p.subs) for p in pages), 'підрозділів', len(idx), 'у пошуку')
