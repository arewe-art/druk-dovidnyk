"""Технічна перевірка файлу перед друком: PDF, SVG, TIFF/JPG/PNG.
Запуск у чаті:  print(zvit("/mnt/data/файл.pdf", "148x210", 2))
Другий параметр: розмір ПІСЛЯ обрізу в мм (або None), третій: вильоти в мм.
Контур окремим файлом:  print(porivnyaty("/mnt/data/макет.pdf", "/mnt/data/контур.svg"))
Скрипт лише показує факти. Він не бачить дизайну й не замінює перевірку в друкарні."""
import re, os, math

MM = 25.4 / 72
def _r(n): return f"{n:.1f}".replace(".", ",")
def _size(w, h): return f"{_r(w)} × {_r(h)} мм"
def _target(size, bleed):
    if not size: return None
    a, b = [float(x.replace(",", ".")) for x in re.split(r"\s*[xх×*]\s*", str(size).strip().lower())]
    return a, b, a + 2*bleed, b + 2*bleed
def _near(w, h, a, b, t=0.6): return (abs(w-a) < t and abs(h-b) < t) or (abs(w-b) < t and abs(h-a) < t)

def _compare(w, h, t, out):
    if not t: out.append("ПИТАННЯ: не знаю потрібного розміру, порівняти немає з чим."); return
    a, b, A, B = t
    if _near(w, h, A, B): out.append(f"ДОБРЕ: розмір збігається з потрібним разом із вильотами ({_size(A, B)}).")
    elif _near(w, h, a, b) and A != a: out.append(f"ПРОБЛЕМА: файл рівно в розмір виробу, вильотів немає. Має бути {_size(A, B)}.")
    elif _near(w, h, A*.75, B*.75) or _near(w, h, a*.75, b*.75): out.append(f"ПРОБЛЕМА: файл становить 75 % потрібного. Це схоже на плутанину 72 і 96 пікселів на дюйм. Має бути {_size(A, B)}.")
    elif abs(max(w, h)/min(w, h) - max(A, B)/min(A, B)) < .02: out.append(f"УВАГА: пропорції ті самі, а розмір інший ({_size(w, h)} замість {_size(A, B)}). Можливо, макет у масштабі, спитати дизайнера.")
    else: out.append(f"ПРОБЛЕМА: розмір {_size(w, h)}, а потрібно {_size(A, B)}.")

def _mul(m, n):
    a, b, c, d, e, f = m; A, B, C, D, E, F = n
    return (a*A+b*C, a*B+b*D, c*A+d*C, c*B+d*D, e*A+f*C+E, e*B+f*D+F)

def _bez(p0, p1, p2, p3, n=12):
    return [tuple((1-k)**3*a + 3*(1-k)**2*k*b + 3*(1-k)*k*k*c + k**3*d for a, b, c, d in zip(p0, p1, p2, p3)) for k in [i/n for i in range(1, n+1)]]
def _corners(p): b = _bbox(p); return [(b[0], b[1]), (b[2], b[3])]
def _bbox(pts): return (min(x for x, _ in pts), min(y for _, y in pts), max(x for x, _ in pts), max(y for _, y in pts))
def _wh(b): return b[2]-b[0], b[3]-b[1]

def _color(space, v):
    v = [round(float(x)*100) for x in v]
    if space == "/DeviceCMYK" and len(v) == 4: return "C%d M%d Y%d K%d" % tuple(v)
    if space == "/DeviceRGB" and len(v) == 3: return "RGB"
    return "чорний або сірий" if space == "/DeviceGray" else str(space).strip("/")

def _pdf(path, t, out, info=None):
    try:
        from pypdf import PdfReader
        from pypdf.generic import ContentStream
    except ImportError:
        from PyPDF2 import PdfReader
        from PyPDF2.generic import ContentStream
    pdf = PdfReader(path)
    if pdf.is_encrypted: out.append("УВАГА: PDF захищений паролем, друкарня може його не відкрити.")
    if pdf.is_encrypted and not pdf.decrypt(""): return
    out.append(f"Версія {pdf.pdf_header.replace('%', '')}, сторінок: {len(pdf.pages)}.")
    pages = list(pdf.pages)
    if len(pages) > 12: out.append("Перевіряю перші 12 сторінок."); pages = pages[:12]
    spots, spaces, fonts, notemb, low, trans, n_img = set(), set(), set(), set(), [], False, 0
    broken, sizes, strokes, fills = False, [], {}, 0
    for i, p in enumerate(pages, 1):
        u = float(p.get("/UserUnit", 1)) * MM
        box = lambda b: (float(b.width)*u, float(b.height)*u)
        W, H = box(p.mediabox); sizes.append((round(W, 1), round(H, 1)))
        trim = box(p.trimbox) if "/TrimBox" in p else None
        if i == 1 or sizes[-1] != sizes[-2]:
            out.append(f"Стор. {i}: розмір файлу {_size(W, H)}" + (f", лінія обрізу всередині PDF {_size(*trim)}." if trim else ", лінію обрізу в PDF не позначено (не завжди помилка)."))
            if t and trim and _near(*trim, t[0], t[1]) and W > t[2]+1 and H > t[3]+1:
                out.append("ДОБРЕ: лінія обрізу правильна, а сторінка більша. Схоже, навколо є мітки різу. Спитати друкарню, чи вони їй потрібні.")
            else:
                _compare(W, H, t, out)
                if t and trim and not _near(*trim, t[0], t[1]): out.append(f"УВАГА: лінія обрізу всередині PDF {_size(*trim)}, а виріб має бути {_size(t[0], t[1])}. Нехай дизайнер перевірить вильоти в експорті.")
        def cs(o, depth=0):
            o = o.get_object() if hasattr(o, "get_object") else o
            if isinstance(o, str): return o
            if not isinstance(o, list) or not o or depth > 4: return "?"
            k = str(o[0])
            if k == "/Separation": spots.add(str(o[1])[1:]); return "/Separation"
            if k == "/DeviceN": spots.update(str(x)[1:] for x in o[1].get_object() if str(x) not in ("/Cyan", "/Magenta", "/Yellow", "/Black", "/None")); return "/DeviceN"
            if k == "/ICCBased": return {3: "/DeviceRGB", 4: "/DeviceCMYK", 1: "/DeviceGray"}.get(int(o[1].get_object().get("/N", 0)), "?")
            if k == "/Indexed": return cs(o[1], depth+1)
            if k in ("/CalRGB",): return "/DeviceRGB"
            if k == "/Pattern" and len(o) > 1: return cs(o[1], depth+1)
            return k
        def walk(stream, res, m, depth=0):
            nonlocal trans, n_img, broken, fills
            if depth > 6 or stream is None: return
            res = (res or {}); res = res.get_object() if hasattr(res, "get_object") else res
            get = lambda k: (res.get(k) or {}).get_object() if hasattr(res.get(k) or {}, "get_object") else (res.get(k) or {})
            for v in get("/ColorSpace").values(): cs(v)
            for v in get("/ExtGState").values():
                v = v.get_object(); sm = v.get("/SMask")
                if (sm is not None and str(sm) != "/None") or float(v.get("/ca", 1)) < 1 or float(v.get("/CA", 1)) < 1: trans = True
            for f in get("/Font").values():
                f = f.get_object(); name = str(f.get("/BaseFont", "?"))[1:]; fonts.add(name.split("+")[-1] or "без назви")
                d = f["/DescendantFonts"][0].get_object() if "/DescendantFonts" in f else f
                fd = d.get("/FontDescriptor"); fd = fd.get_object() if fd else {}
                if not any(k in fd for k in ("/FontFile", "/FontFile2", "/FontFile3")) and f.get("/Subtype") != "/Type3": notemb.add(name)
            try: ops = ContentStream(stream, pdf).operations
            except Exception: broken = True; return
            xo, st = get("/XObject"), []; g = {"sp": "/DeviceGray", "col": "чорний або сірий", "w": 1.0}; path_, subs, cur, closed = [], 0, (0, 0), 0
            pt = lambda x, y: (m[0]*float(x)+m[2]*float(y)+m[4], m[1]*float(x)+m[3]*float(y)+m[5])
            for a, op in ops:
                if op == b"q": st.append((m, dict(g)))
                elif op == b"Q" and st: m, g = st.pop()
                elif op == b"cm": m = _mul([float(x) for x in a], m)
                elif op == b"w": g["w"] = float(a[0])
                elif op == b"m": cur = pt(*a); path_.append(cur); subs += 1
                elif op == b"l": cur = pt(*a); path_.append(cur)
                elif op == b"c": q = [pt(*a[k:k+2]) for k in (0, 2, 4)]; path_ += _bez(cur, *q); cur = q[2]
                elif op == b"v": q = [pt(*a[k:k+2]) for k in (0, 2)]; path_ += _bez(cur, cur, *q); cur = q[1]
                elif op == b"y": q = [pt(*a[k:k+2]) for k in (0, 2)]; path_ += _bez(cur, q[0], q[1], q[1]); cur = q[1]
                elif op == b"h": closed += 1
                elif op == b"re": x, y, w, h = map(float, a); path_ += [pt(x, y), pt(x+w, y), pt(x+w, y+h), pt(x, y+h)]; subs += 1; closed += 1
                elif op in (b"S", b"s", b"f", b"F", b"f*", b"B", b"B*", b"b", b"b*", b"n"):
                    if op in (b"S", b"s") and path_:
                        if op == b"s": closed += 1
                        d = strokes.setdefault((g["col"], g["sp"], round(g["w"]*math.hypot(m[0], m[1]), 2)), [0, 0, []]); d[0] += subs; d[1] += min(closed, subs); d[2] += [(x*u, y*u) for x, y in _corners(path_)]
                    elif op != b"n" and path_: fills += 1
                    path_, subs, closed = [], 0, 0
                if op in (b"RG", b"K", b"G"): g["sp"] = {b"RG": "/DeviceRGB", b"K": "/DeviceCMYK", b"G": "/DeviceGray"}[op]; g["col"] = _color(g["sp"], a)
                elif op in (b"SC", b"SCN") and g["sp"] not in ("/Separation", "/DeviceN"):
                    try: g["col"] = _color(g["sp"], a)
                    except Exception: g["col"] = "?"
                if op in (b"rg", b"RG"): spaces.add("/DeviceRGB")
                elif op in (b"k", b"K"): spaces.add("/DeviceCMYK")
                elif op in (b"g", b"G"): spaces.add("/DeviceGray")
                elif op in (b"cs", b"CS"):
                    c = get("/ColorSpace").get(a[0], a[0]); nm = c.get_object() if hasattr(c, "get_object") else c; c = cs(c); spaces.add(c)
                    if op == b"CS": g["sp"] = c; g["col"] = str(nm[1])[1:] if c == "/Separation" else c.strip("/")
                elif op == b"Do" and a and a[0] in xo:
                    x = xo[a[0]].get_object()
                    if x.get("/Subtype") == "/Image":
                        n_img += 1; w, h = int(x["/Width"]), int(x["/Height"])
                        if "/SMask" in x: trans = True
                        if x.get("/ImageMask"): continue
                        if x.get("/ColorSpace") is not None: spaces.add(cs(x["/ColorSpace"]))
                        iw, ih = math.hypot(m[0], m[1])*u/25.4, math.hypot(m[2], m[3])*u/25.4
                        if iw > .1 and ih > .1:
                            dpi = min(w/iw, h/ih); low.append((dpi, i, iw*25.4, ih*25.4))
                    elif x.get("/Subtype") == "/Form":
                        walk(x, x.get("/Resources", res), _mul([float(v) for v in x.get("/Matrix", [1, 0, 0, 1, 0, 0])], m), depth+1)
        walk(p.get_contents(), p.get("/Resources"), (1, 0, 0, 1, 0, 0))
    if len(set(sizes)) > 1: out.append("УВАГА: сторінки мають різний розмір.")
    if broken: out.append("УВАГА: частину вмісту прочитати не вдалося, звіт може бути неповним.")
    if "/DeviceRGB" in spaces: out.append("УВАГА: у файлі є RGB. Для паперу й наліпок зазвичай просять CMYK, для DTF на одязі RGB часто нормальний. Спитати друкарню.")
    if "/DeviceCMYK" in spaces: out.append("Є CMYK.")
    real = {s for s in spots if s not in ("All", "None")}
    if real: out.append("Окремі (spot) кольори: " + ", ".join(sorted(real)) + ".")
    lines = sorted(((k, v) for k, v in strokes.items() if v[1]), key=lambda x: -x[1][1])[:2]
    for (col, sp, w), (n, cl, pts) in lines:
        W, H = _wh(_bbox(pts)); th = ("%.2f" % w).replace(".", ","); pr = f"замкнених фігур {cl}, колір {col}, товщина {th} pt, усі разом займають {_size(W, H)}"
        if sp in ("/Separation", "/DeviceN"): out.append(f"Векторні лінії spot-кольором: {pr}. Звірити назву кольору з вимогою друкарні.")
        elif cl >= 2 or not real: out.append(f"УВАГА: є векторні лінії ЗВИЧАЙНИМ кольором: {pr}. Якщо це контур різу, він надрукується. Його треба зробити spot-кольором із назвою від друкарні.")
    if info is not None and lines: info["bbox"] = _wh(_bbox([p for _, v in lines[:1] for p in v[2]])); info["n"] = lines[0][1][1]
    if not real and not lines: out.append("Ні spot-кольорів, ні векторного контуру не знайдено. Якщо потрібні різ за контуром, білило, лак або фольга, їх треба додати.")
    elif not real: out.append("Spot-кольорів у файлі немає.")
    if n_img and not fills and not fonts: out.append("Уся графіка це растрова картинка, векторних логотипів чи тексту немає. Для дрібного тексту вектор був би чіткіший.")
    if fonts: out.append("Шрифти живим текстом: " + ", ".join(sorted(fonts)[:8]) + ". Багато друкарень просять перевести їх у криві.")
    else: out.append("ДОБРЕ: живих шрифтів немає.")
    if notemb: out.append("ПРОБЛЕМА: не вбудовані шрифти: " + ", ".join(sorted(notemb)[:8]) + ". Текст може замінитися на інший.")
    if low:
        d, pg, w, h = min(low); word = "ДОБРЕ" if d >= 280 else "УВАГА" if d >= 150 else "ПРОБЛЕМА"
        out.append(f"{word}: найнижча роздільність картинки {d:.0f} dpi (стор. {pg}, {_size(w, h)}). Для дрібного друку треба близько 300, для великих банерів вистачає менше.")
    elif n_img == 0: out.append("Растрових картинок не знайдено, усе у векторі.")
    if trans: out.append("УВАГА: є прозорість. Якщо друкарня відкриває файл у CorelDRAW або просить PDF без прозорості, її треба звести.")

def _svgpath(d):
    tok = re.findall(r"[A-Za-z]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?", d); P, i, c, cur, st, last = [], 0, "", (0.0, 0.0), (0.0, 0.0), None
    def n():
        nonlocal i; i += 1; return float(tok[i-1])
    while i < len(tok):
        if tok[i].isalpha(): c = tok[i]; i += 1
        if c in "Zz": cur = st; last = None; continue
        rel = c.islower(); C = c.upper(); xy = lambda: (n()+(cur[0] if rel else 0), n()+(cur[1] if rel else 0))
        if C == "M": cur = st = xy(); P.append(cur); c = "l" if rel else "L"; last = None
        elif C in "LT": cur = xy(); P.append(cur); last = None
        elif C == "H": cur = (n()+(cur[0] if rel else 0), cur[1]); P.append(cur); last = None
        elif C == "V": cur = (cur[0], n()+(cur[1] if rel else 0)); P.append(cur); last = None
        elif C in "CS":
            a = xy() if C == "C" else ((2*cur[0]-last[0], 2*cur[1]-last[1]) if last else cur); b = xy(); e = xy(); P += _bez(cur, a, b, e); cur, last = e, b
        elif C == "Q": a = xy(); e = xy(); P += _bez(cur, a, a, e); cur, last = e, None
        elif C == "A": [n() for _ in range(5)]; cur = xy(); P.append(cur); last = None
        else: break
    return P

def _svg(path, t, out, info=None):
    s = open(path, encoding="utf8", errors="replace").read(); tag = re.search(r"<svg[^>]*>", s, re.S)
    if not tag: out.append("ПРОБЛЕМА: це не схоже на SVG."); return
    g = lambda k: (re.search(rf'\b{k}="([^"]+)"', tag[0]) or [None, None])[1]
    w, h, vb = g("width"), g("height"), g("viewBox"); out.append(f"У файлі записано: width={w}, height={h}, viewBox={vb}.")
    num = lambda v: re.match(r"([\d.]+)\s*([a-z%]*)", v or "")
    mw, mh = num(w), num(h)
    vbn = [float(x) for x in re.split(r"[\s,]+", vb.strip())] if vb else None; k = None
    if not mw or not mh or mw[2] in ("", "px", "%"):
        src = [float(mw[1]), float(mh[1])] if mw and mh and mw[2] != "%" else vbn[2:4] if vbn else None
        k = 25.4/72 * (src[0]/vbn[2] if src and vbn else 1)
        if src:
            a72 = _size(src[0]*25.4/72, src[1]*25.4/72); a96 = _size(src[0]*25.4/96, src[1]*25.4/96); fit = t and any(_near(src[0]*25.4/72, src[1]*25.4/72, *q) for q in (t[:2], t[2:]))
            out.append(f"ПРОБЛЕМА: розмір записано в пікселях, а не в міліметрах. Одна програма прочитає {a72}, інша (наприклад CorelDRAW) {a96}, на 25 % менше." + (" Правильний лише перший варіант." if fit else "") + " Просити PDF або SVG у міліметрах.")
        else: out.append("ПРОБЛЕМА: у файлі не записано розміру.")
    else:
        q = {"mm": 1, "cm": 10, "in": 25.4, "pt": 25.4/72}.get(mw[2], 1); W, H = float(mw[1])*q, float(mh[1])*q
        k = W/vbn[2] if vbn else q; out.append(f"Розмір {_size(W, H)}."); _compare(W, H, t, out)
    if "<image" in s: out.append("УВАГА: усередині SVG є картинка з пікселів, різати за нею не можна.")
    if "<text" in s: out.append("УВАГА: є живий текст, його треба перевести в криві.")
    ds = re.findall(r'<path\b[^>]*?\sd="([^"]+)"', s, re.S); sub = sum(len(re.findall("[Mm]", d)) for d in ds); cl = sum(len(re.findall("[Zz]", d)) for d in ds)
    if ds: out.append(f"Контурів: {sub}, замкнених: {cl}." + ("" if cl >= sub else " УВАГА: є незамкнені, вони не вирізаються до кінця."))
    pts = []
    for d in ds:
        try: pts += _svgpath(d)
        except Exception: pts = []; break
    if pts and k and "transform=" not in s:
        W, H = _wh(_bbox(pts)); W, H = W*k, H*k; out.append(f"Самі контури разом займають {_size(W, H)} (без порожніх полів). Цю цифру варто написати друкарні для звірки.")
        if info is not None: info["bbox"] = (W, H); info["n"] = cl
    out.append("SVG не зберігає spot-кольорів і може втратити місце на аркуші. Надійніше просити один PDF із графікою й контуром.")

def _img(path, t, out):
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None; im = Image.open(path); w, h = im.size
    d = im.info.get("dpi"); d = tuple(float(x) for x in d) if d and float(d[0]) > 1 else None
    out.append(f"{im.format}, {w} × {h} px, колір {im.mode}, " + (f"записано {d[0]:.0f} dpi." if d else "роздільність не записана."))
    if d: W, H = w/d[0]*25.4, h/d[1]*25.4; out.append(f"При цій роздільності це {_size(W, H)}."); _compare(W, H, t, out)
    if t:
        real = min(max(w, h)/(max(t[2:])/25.4), min(w, h)/(min(t[2:])/25.4)); out.append(f"{'ДОБРЕ' if real >= 280 else 'УВАГА' if real >= 150 else 'ПРОБЛЕМА'}: на потрібному розмірі вийде {real:.0f} dpi.")
    if im.mode == "CMYK":
        try:
            import numpy as np
            sm = im.copy(); sm.thumbnail((3000, 3000), Image.NEAREST); tac = float(np.percentile(np.asarray(sm).astype("uint16").sum(2), 99.9))/2.55
            out.append(f"{'УВАГА' if tac > 300 else 'ДОБРЕ'}: сума фарб у найтемніших місцях близько {tac:.0f} %. Звірити з межею друкарні, часто це 300 %, для вінілу буває 280 %.")
        except ImportError: pass
    if im.mode in ("RGB", "RGBA", "P"): out.append("Це RGB. Для паперу й наліпок просити CMYK, для DTF на одязі зазвичай підходить.")
    if "A" in im.getbands() or "transparency" in im.info: 
        a = im.convert("RGBA").getchannel("A"); hist = a.histogram(); tot = w*h
        out.append("Фон прозорий." if hist[0] > 0 else "Прозорий канал є, але прозорих місць немає.")
        if sum(hist[1:255])/tot > .02: out.append("УВАГА: багато напівпрозорих пікселів (тіні, світіння). На одязі під ними може бути видно білу підкладку.")
    elif im.format == "PNG": out.append("Прозорого фону немає. Для принта на одяг навколо малюнка надрукується прямокутник.")
    if getattr(im, "n_frames", 1) > 1: out.append("УВАГА: у файлі кілька шарів або сторінок.")

def zvit(path, size=None, bleed=2):
    out = [f"Файл: {os.path.basename(path)}, {os.path.getsize(path)/1e6:.1f} МБ"]; ext = path.lower().rsplit(".", 1)[-1]
    try:
        t = _target(size, float(bleed))
        {"pdf": _pdf, "ai": _pdf, "svg": _svg}.get(ext, _img)(path, t, out)
    except Exception as e: out.append(f"Не вдалося перевірити до кінця: {type(e).__name__}: {e}")
    out.append("Чого скрипт не бачить: відступи тексту від краю, помилки в тексті, чи дійсно фон доходить до краю, суму фарб у PDF. Це дивитися очима й питати друкарню.")
    return "\n".join(out)

def porivnyaty(pdf, svg):
    """Чи той самий контур у PDF і в окремому SVG: порівнює розмір і кількість фігур."""
    a, b = {}, {}; _pdf(pdf, None, [], a); _svg(svg, None, [], b)
    if "bbox" not in a: return "У PDF векторного контуру не знайдено, порівнювати немає з чим."
    if "bbox" not in b: return "Контур у SVG прочитати не вдалося."
    q = b["bbox"][0]/a["bbox"][0]; txt = f"Контур у PDF: {_size(*a['bbox'])}, фігур {a['n']}. Контур у SVG: {_size(*b['bbox'])} (якщо рахувати 72 px на дюйм), фігур {b['n']}. "
    if abs(q-1) < .01 and a["n"] == b["n"]: return txt + "Розмір і кількість збігаються, тож окремий SVG зайвий: достатньо одного PDF."
    return txt + f"НЕ ЗБІГАЮТЬСЯ: масштаб {q*100:.0f} %. З'ясувати в дизайнера, який правильний."
