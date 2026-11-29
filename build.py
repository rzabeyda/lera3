# -*- coding: utf-8 -*-
"""Build the Antire Õpe static site: python build.py  ->  ./site"""
import os, re, html, shutil
from splitlang import split_lang

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'site')
E = html.escape

# ---------------------------------------------------------------- data
COURSES = [
 dict(slug='nanny', src='nanny', dir='kids', img='kids.jpg', hours=326, price=2450,
      place='Liimi 1, Tallinn / Zoom', dates='', job=False,
      et='Lapsehoidja / lasteaia õpetaja assistent', ru='Помощник воспитателя / Няня',
      d_et='Lapse hooldus ja töö lasteaias: teooria, praktika lasteaias ning abi töölesaamisel.',
      d_ru='Уход за ребёнком и работа в детском саду: теория, практика в детском саду и помощь в трудоустройстве.'),
 dict(slug='tugiisik', src='tugiisik', dir='care', img='care-child.jpg', hours=310, price=2450,
      place='Liimi 1, Tallinn / Zoom', dates='', job=True,
      et='Tugiisik', ru='Опорное лицо',
      d_et='Toetus kriisis ja psühholoogiliselt raskes olukorras olevatele lastele, täiskasvanutele ja erivajadustega inimestele.',
      d_ru='Поддержка детей, взрослых и людей с особыми потребностями в кризисной и психологически сложной ситуации.'),
 dict(slug='hooldustootaja', src='hooldustootaja', dir='care', img='care.jpg', hours=355, price=2490,
      place='Liimi 1, Tallinn / Zoom', dates='', job=False,
      et='Hooldustöötaja', ru='Работник по уходу',
      d_et='Eakate ja puudega täiskasvanute hooldamine hooldusplaani alusel.',
      d_ru='Уход за пожилыми людьми и взрослыми с ограничениями по плану ухода.'),
 dict(slug='abikokk', src='abikokk', dir='cook', img='cook.jpg', hours=200, price=2400,
      place='Liimi 1, Tallinn', dates='', job=True,
      et='Abikokk', ru='Помощник повара',
      d_et='Töö suurköögis ja restoranis, praktika Tallinna restoranides.',
      d_ru='Работа на большой кухне и в ресторане, практика в ресторанах Таллинна.'),
 dict(slug='puhastusteenindaja', src='puhastus', dir='clean', img='clean.jpg', hours=140, price=2300,
      place='Liimi 1, Tallinn / Zoom', dates='', job=False,
      et='Puhastusteenindaja, tase 3', ru='Специалист по уборке, уровень 3',
      d_et='Professionaalne puhastustöö erinevates keskkondades: vahendid, seadmed, ohutus ja hügieen.',
      d_ru='Профессиональная уборка в разных средах: средства, оборудование, безопасность и гигиена.'),
 dict(slug='automehhaanik', src='automehhaanik', dir='auto', img='auto.jpg', hours=270, price=2400,
      place='Maleva 2C, boks 121, Tallinn', dates='07.12.2026 – 07.04.2027', job=False,
      et='Automehhaanik', ru='Автомеханик',
      d_et='Mootori, käiguosa ja pidurisüsteemi töö ning remont, diagnostika.',
      d_ru='Устройство и ремонт двигателя, ходовой части и тормозной системы, диагностика.'),
 dict(slug='rehvipaigaldaja', src='rehvipaigaldaja', dir='auto', img='tyres.jpg', hours=210, price=2200,
      place='Maleva 2C, boks 121, Tallinn', dates='07.12.2026 – 28.02.2027', job=False,
      et='Rehvipaigaldaja', ru='Шиномонтажник',
      d_et='Rehvimontaažiteenuse osutamise õpe.',
      d_ru='Обучение оказанию услуг шиномонтажа.'),
]
DIRS = [('all', 'Kõik', 'Все'), ('kids', 'Lapsed', 'Дети'), ('care', 'Hooldus', 'Уход'),
        ('cook', 'Köök', 'Кухня'), ('clean', 'Puhastus', 'Уборка'), ('auto', 'Auto', 'Авто')]
DOCS = [
 dict(slug='oppetasu', f='d-tuition', et_short='Õppetasu ja tagastamine', ru_short='Оплата и возврат'),
 dict(slug='oppekavade-kvaliteet', f='d-programs', et_short='Õppekavade kvaliteet', ru_short='Качество программ'),
 dict(slug='oppekeskkond', f='d-environment', et_short='Õppekeskkonna kirjeldus', ru_short='Учебная среда'),
 dict(slug='valjaarvamine', f='d-expulsion', et_short='Väljaarvamine', ru_short='Отчисление'),
 dict(slug='kvaliteet-oppekeskkond', f='d-envquality', et_short='Kvaliteedi tagamine', ru_short='Обеспечение качества'),
]
OLD_ORG = 'MTÜ Nagu Sina'
NEW_ORG = 'ANTIRE GRUPP OÜ'
PHONE = '+372 5590 7554'; PHONE_HREF = '+37255907554'; MAIL = 'antireope@gmail.com'

# ---------------------------------------------------------------- text -> html
BUL = re.compile(r'^\s*[●•▪]\s*(.*)|^\s*[-–—]\s*(\S.*)')
NUM = re.compile(r'^\s*(\d+)\.\s+(\S.*)')
CLAUSE = re.compile(r'^\s*(\d+\.\d+(?:\.\d+)?\.?)\s+(\S.*)')
HOURS = re.compile(r'\s[—–-]\s(?=\d+\s*(?:ак|akad|tund|ч\b|h\b))|\s(?=\d+\s*(?:ак\.?\s*час\w*|akad\w*\.?\s*tund\w*|tundi|ч\.?)\s*$)')
TERM = '.;:!?'

def letters(s): return [c for c in s if c.isalpha()]
def is_caps(s):
    l = letters(s)
    return len(l) >= 4 and sum(c.isupper() for c in l) / len(l) > .8
def sentence(s): return s[:1] + s[1:].lower() if is_caps(s) else s

def parse(lines, drop_title=True):
    ls = [x.strip() for x in lines if x.strip()]
    if drop_title and ls and ':' not in ls[0] and len(ls[0]) < 70 and not NUM.match(ls[0]):
        ls = ls[1:]
    blocks = []   # [type, text, extra]
    def cont(text, strict=False):
        b = blocks[-1] if blocks else None
        if b and b[0] in ('p', 'li', 'kv', 'ni', 'cl'):
            if not b[1] and b[0] == 'kv': b[1] = text; return True
            if b[0] == 'kv' and b[1] and not (text[:1].islower() or text[:1] in '(«"„'):
                return False
            if b[1] and (text[:1].islower() or text[:1] in '(«"„' or b[1][-1] not in TERM):
                b[1] += ' ' + text; return True
        return False
    i = 0
    while i < len(ls):
        s = ls[i]; i += 1
        m = BUL.match(s)
        if m:
            blocks.append(['li', (m.group(1) or m.group(2)).strip(), '']); continue
        m = CLAUSE.match(s)
        if m:
            blocks.append(['cl', m.group(2), m.group(1)]); continue
        m = NUM.match(s)
        if m:
            t = m.group(2)
            if HOURS.search(t) or re.search(r'\d+\s*(?:ак|akad|tund|ч\b)', t):
                blocks.append(['ni', t, m.group(1)])
            elif len(t) <= 60 and t[-1] not in TERM + ',':
                blocks.append(['h3', t, m.group(1)])
            else:
                blocks.append(['cl', t, m.group(1) + '.'])
            continue
        if is_caps(s):
            if re.search(r'ТРУДОУСТРОЙСТВ|TÖÖLEVÕTUVÕIMALUS', s): blocks.append(['tag', sentence(s), '']); continue
            if ':' in s and s.split(':', 1)[1].strip():
                a, b2 = s.split(':', 1)
                if len(a) > 45:
                    blocks.append(['h2', sentence(a.strip()), '']); blocks.append(['p', b2.strip(), ''])
                else:
                    blocks.append(['kv', b2.strip(), sentence(a.strip())])
                continue
            if s.endswith(':'):
                nxt = ls[i] if i < len(ls) else ''
                if nxt and not BUL.match(nxt) and not NUM.match(nxt) and not is_caps(nxt) and len(nxt) < 120 and not nxt.endswith(':'):
                    blocks.append(['kv', '', sentence(s[:-1])])
                else:
                    blocks.append(['h2', sentence(s.rstrip(':')), ''])
                continue
            if re.search(r'\d', s): blocks.append(['p', s, '']); continue
            blocks.append(['h2', sentence(s), '']); continue
        m = re.match(r'^([^:]{3,45}):\s*(.*)$', s)
        if m and len(m.group(1).split()) <= 5 and not re.search(r'[.;]', m.group(1)) and not m.group(1)[0].islower():
            a, b2 = sentence(m.group(1)), m.group(2)
            if b2:
                blocks.append(['kv', b2, a]); continue
            nxt = ls[i] if i < len(ls) else ''
            if nxt and not BUL.match(nxt) and not NUM.match(nxt) and len(nxt) < 120 and not is_caps(nxt):
                blocks.append(['kv', '', a])
            else:
                blocks.append(['lbl', a, ''])
            continue
        nxt = ls[i] if i < len(ls) else ''
        prevb = blocks[-1] if blocks else None
        if (len(s) <= 40 and len(s.split()) <= 4 and s[0].isupper() and s[-1] not in TERM + ',' and not re.search(r'\d', s)
                and nxt[:1].isupper() and not (prevb and prevb[0] == 'kv' and not prevb[1]) and (prevb is None or prevb[0] == 'kv' or prevb[1][-1:] in TERM or prevb[0] in ('h2', 'h3', 'lbl'))):
            blocks.append(['h2', s, '']); continue
        if cont(s): continue
        blocks.append(['p', s, ''])
    for j, b in enumerate(blocks):
        if b[0] == 'cl' and j and blocks[j-1][0] == 'ni' and re.fullmatch(r'\d{1,2}\.?', b[2]) and HOURS.search(b[1]):
            b[0] = 'ni'; b[2] = b[2].rstrip('.')
    return blocks

QUAL = re.compile(r'квалификац|kvalifikatsioon', re.I)
TEACHER = re.compile(r'^([A-ZÕÄÖÜА-ЯЁ][\w\-]+(?:\s[A-ZÕÄÖÜА-ЯЁ][\w\-]+){1,2})(?=\s(?:[–—-]\s|[a-zõäöüа-яё]))')

def render_quals(label, texts):
    intro = []; cards = []
    merged = []
    for t in texts:   # glue lines that were wrapped mid-sentence in the PDF
        if merged and merged[-1][-1:] not in '.;:!?':
            merged[-1] += ' ' + t
        else:
            merged.append(t)
    for t in merged:
        m = TEACHER.match(t)
        if m:
            cards.append([m.group(1), [t[m.end():].lstrip(' –—-').strip()]])
        elif cards:
            cards[-1][1].append(t)
        else:
            intro.append(t)
    h = f'<section class="quals"><h2>{E(label)}</h2>'
    h += ''.join(f'<p>{E(t)}</p>' for t in intro)
    h += '<div class="teachers">'
    for name, ps in cards:
        h += f'<article class="teacher"><h3>{E(name)}</h3>' + ''.join(f'<p>{E(p)}</p>' for p in ps if p) + '</article>'
    return h + '</div></section>'

def render(blocks, quals=False):
    if quals:
        qi = next((i for i, b in enumerate(blocks)
                   if b[0] in ('kv', 'h2', 'h3', 'lbl') and QUAL.search(b[2] if b[0] == 'kv' else b[1])), None)
        if qi is not None:
            b = blocks[qi]
            label = b[2] if b[0] == 'kv' else b[1]
            texts = [b[1]] if b[0] == 'kv' and b[1] else []
            j = qi + 1
            while j < len(blocks) and blocks[j][0] in ('p', 'li', 'cl'):
                texts.append((blocks[j][2] + ' ' + blocks[j][1]) if blocks[j][0] == 'cl' else blocks[j][1]); j += 1
            return render_blocks(blocks[:qi]) + '\n' + render_quals(label, texts) + '\n' + render_blocks(blocks[j:])
    return render_blocks(blocks)

def render_blocks(blocks):
    out = []; i = 0; n = len(blocks)
    while i < n:
        t, x, ex = blocks[i]
        if t == 'kv':
            out.append('<dl class="kv">')
            while i < n and blocks[i][0] == 'kv':
                out.append(f'<div><dt>{E(blocks[i][2])}</dt><dd>{E(blocks[i][1])}</dd></div>'); i += 1
            out.append('</dl>'); continue
        if t == 'li':
            out.append('<ul>')
            while i < n and blocks[i][0] == 'li':
                out.append(f'<li>{E(blocks[i][1])}</li>'); i += 1
            out.append('</ul>'); continue
        if t == 'ni':
            out.append('<ol class="prog">')
            while i < n and blocks[i][0] == 'ni':
                txt, num = blocks[i][1], blocks[i][2]
                parts = HOURS.split(txt, maxsplit=1)
                name, hrs = (parts[0], parts[1]) if len(parts) == 2 else (txt, '')
                out.append(f'<li><span class="n">{E(num)}</span><span class="t">{E(name)}</span><span class="h">{E(hrs)}</span></li>'); i += 1
            out.append('</ol>'); continue
        if t == 'cl':
            out.append(f'<p class="cl"><b>{E(ex)}</b> {E(x)}</p>')
        elif t == 'h2': out.append(f'<h2>{E(x)}</h2>')
        elif t == 'lbl': out.append(f'<p class="lbl"><b>{E(x)}</b></p>')
        elif t == 'h3': out.append(f'<h3>{E(ex)}. {E(x)}</h3>')
        elif t == 'tag': out.append(f'<p class="jobtag">{E(x)}</p>')
        else:
            items = re.split(r'(?<=\d\sak\.\st)\s+(?=[A-ZÕÄÖÜ])|(?<=\d\sak\.t)\s+(?=[A-ZÕÄÖÜ])', x) if len(re.findall(r'[–—-]\s*\d+\s*ak\.\s?t\b', x)) >= 3 else [x]
            if len(items) >= 3:
                out.append('<ul>' + ''.join(f'<li>{E(it)}</li>' for it in items) + '</ul>')
            else:
                out.append(f'<p>{E(x)}</p>')
        i += 1
    return '\n'.join(out)

def read(name):
    t = open(os.path.join(ROOT, 'source', name), encoding='utf-8').read()
    t = re.sub(r'(\d{3}) (\d) €', lambda m: m.group(1) + m.group(2) + ' €', t)
    return t.replace(OLD_ORG, NEW_ORG)

def course_langs(c):
    t = read(c['src'] + '.txt')
    if c['slug'] == 'nanny':
        L = t.split('\n'); k = next(i for i, x in enumerate(L) if x.startswith('Lapsehoidja/ lasteaia'))
        ru_l, et_l = L[:k], L[k:]
    else:
        et_l, ru_l, _ = split_lang(t)
    return et_l, ru_l

def doc_langs(d):
    res = {}
    for lang in ('et', 'ru'):
        L = read(f"{d['f']}.{lang}.txt").split('\n')
        # title = lines before the first "1." heading
        k = next(i for i, x in enumerate(L) if NUM.match(x))
        title = ' '.join(x.strip() for x in L[:k] if x.strip())
        res[lang] = (sentence(title), parse(L[k:], drop_title=False))
    return res

# ---------------------------------------------------------------- layout
def sp(et, ru, tag='span'):
    return f'<{tag} class="et">{et}</{tag}><{tag} class="ru">{ru}</{tag}>'

def head(title_et, title_ru, desc, depth=0):
    return f'''<!DOCTYPE html>
<html lang="et" data-l="et" data-t-et="{E(title_et)}" data-t-ru="{E(title_ru)}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title_et)}</title>
<meta name="description" content="{E(desc)}">
<meta name="theme-color" content="#dcf3e6">
<meta name="color-scheme" content="light only">
<meta name="supported-color-schemes" content="light">
<link rel="icon" href="/favicon.ico?v=3" sizes="any">
<link rel="icon" href="/img/favicon-64.png?v=3" type="image/png">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png?v=2">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/css/style.css?v=19">
</head>
<body>
<header>
 <div class="bar">
  <a class="logo" href="/"><img src="/img/logo-mark.png?v=2" alt=""><span>Antire Õpe</span></a>
  <nav id="nav">
   <a href="/#kursused">{sp('Koolitused','Программы')}</a>
   <a href="/#algus">{sp('Õppimine','Как учимся')}</a>
   <a href="/dokumendid/">{sp('Dokumendid','Документы')}</a>
   <a href="/#kontakt">{sp('Kontakt','Контакты')}</a>
  </nav>
  <div class="lang"><button class="b-et" data-set="et">ET</button><button class="b-ru" data-set="ru">RU</button></div>
  <a class="user" href="/#registreeru" aria-label="Registreeru / Записаться"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="8" r="4"/><path d="M4 21c0-4.4 3.6-7 8-7s8 2.6 8 7"/></svg></a>
  <button class="burger" id="burger" aria-label="Menu"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M5 7h14M5 12h14M5 17h14"/></svg></button>
 </div>
</header>
'''

def foot():
    docs = ''.join(f'<a href="/dokumendid/{d["slug"]}">{sp(d["et_short"], d["ru_short"])}</a>' for d in DOCS)
    return f'''
<footer>
 <div class="wrap fgrid">
  <div><img src="/img/logo.png?v=2" alt="Antire Õpe"><p>ANTIRE GRUPP OÜ<br>{sp('Registrikood','Рег. код')}: 14686350<br>{sp('Majandustegevusteade nr','Уведомление о хозяйственной деятельности №')} 262867<br>Maleva 2C, Tallinn</p></div>
  <div><h4>{sp('Koolitused','Программы')}</h4>{''.join(f'<a href="/programm/{c["slug"]}">{sp(c["et"], c["ru"])}</a>' for c in COURSES)}</div>
  <div><h4>{sp('Dokumendid','Документы')}</h4>{docs}</div>
  <div><h4>{sp('Kontakt','Контакты')}</h4><a href="tel:{PHONE_HREF}">{PHONE}</a><a href="mailto:{MAIL}">{MAIL}</a></div>
 </div>
 <div class="wrap copy">© <span id="y"></span> ANTIRE GRUPP OÜ</div>
</footer>
<script src="/js/app.js?v=5"></script>
</body>
</html>
'''

def write(path, s):
    p = os.path.join(OUT, path); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(s)

def eur(n): return f'{n} €'

# ---------------------------------------------------------------- pages
def page_index():
    rows = ''
    for c in COURSES:
        tag = f'<span class="tag job">{sp("Töövõimalusega","С трудоустройством")}</span>' if c['job'] else ''
        dt = f'<span class="tag">{E(c["dates"])}</span>' if c['dates'] else ''
        rows += f'''<a class="crow" href="/programm/{c['slug']}" data-dir="{c['dir']}">
 <img src="/img/{c['img']}" alt="" loading="lazy">
 <div class="cb"><div class="tags"><span class="tag">{c['hours']} {sp('ak. tundi','ак. часов')}</span>{dt}{tag}</div>
 <h3>{sp(E(c['et']), E(c['ru']))}</h3><p>{sp(E(c['d_et']), E(c['d_ru']))}</p></div>
 <div class="cp"><b>{eur(c['price'])}</b><span class="go">{sp('Programm','Программа')} →</span></div></a>
'''
    chips = ''.join(f'<button class="chipf{" on" if k=="all" else ""}" data-f="{k}">{sp(e, r)}</button>' for k, e, r in DIRS)
    docs = ''.join(f'<a class="dcard" href="/dokumendid/{d["slug"]}"><span class="di">§</span>{sp(d["et_short"], d["ru_short"])}<i>→</i></a>' for d in DOCS)
    mn, mx = min(c['hours'] for c in COURSES), max(c['hours'] for c in COURSES)
    pmin, pmax = min(c['price'] for c in COURSES), max(c['price'] for c in COURSES)
    s = head('Antire Õpe — koolitus, areng, uued võimalused', 'Antire Õpe — обучение, развитие, новые возможности',
             'Antire Õpe (ANTIRE GRUPP OÜ): täienduskoolitused Tallinnas / курсы дополнительного обучения в Таллине.')
    s = s.replace('<body>', '<body class="home">', 1)
    s += f'''
<main>
<section class="hero">
 <div class="wrap hgrid">
  <div>
   <h1>{sp('Koolitus, areng, uued võimalused','Обучение, развитие, новые возможности')}</h1>
   <p>{sp('Täienduskoolitused Tallinnas: hooldus, lapsed, toitlustus, puhastus ja autotööd. Teooria ja praktika ühes programmis.',
          'Курсы дополнительного обучения в Таллине: уход, дети, кухня, уборка и автодело. Теория и практика в одной программе.')}</p>
   <div class="ctarow"><a class="btn" href="#registreeru">{sp('Registreeru koolitusele','Записаться на курс')}</a></div>
  </div>
  <div class="himg"><div class="logobox"><img src="/img/logo.png?v=2" alt="ANTIRE GRUPP OÜ — Antire Õpe"></div></div>
 </div>
</section>

<section id="kursused" class="sec">
 <div class="wrap">
  <h2>{sp('Vali elukutse','Выбери профессию')}</h2>
  <div class="filters">{chips}</div>
  <div class="clist">{rows}</div>
 </div>
</section>

<section class="band">
 <div class="wrap bgrid">
  <div><b>{len(COURSES)}</b><span>{sp('õppekava','учебных программ')}</span></div>
  <div><b>{mn}–{mx}</b><span>{sp('akadeemilist tundi','академических часов')}</span></div>
  <div><b>{pmin}–{pmax} €</b><span>{sp('koolituse maksumus','стоимость обучения')}</span></div>
 </div>
</section>

<section id="algus" class="sec">
 <div class="wrap">
  <h2>{sp('Kuidas õppimine käib','Как проходит обучение')}</h2>
  <div class="path">
   <div class="pstep"><i>1</i><h3>{sp('Avaldus','Заявка')}</h3><p>{sp('Registreeru vormi kaudu. Alustamiseks on vaja avaldust ja isikut tõendavat dokumenti.','Оставь заявку в форме. Для начала обучения нужны заявление и документ, удостоверяющий личность.')}</p></div>
   <div class="pstep"><i>2</i><h3>{sp('Teooria','Теория')}</h3><p>{sp('Loengud ja õppematerjalid paberkandjal, internetiühendus igale õppijale.','Занятия и раздаточные материалы на бумаге, доступ в интернет для каждого учащегося.')}</p></div>
   <div class="pstep"><i>3</i><h3>{sp('Praktika','Практика')}</h3><p>{sp('Praktilised tunnid töövahenditega, mõne koolituse puhul praktika töökohal.','Практические занятия с рабочим оборудованием, на некоторых курсах — практика на рабочем месте.')}</p></div>
   <div class="pstep"><i>4</i><h3>{sp('Tunnistus','Свидетельство')}</h3><p>{sp('Kui õppekava on täidetud vähemalt 75% ja test sooritatud, väljastatakse tunnistus, muul juhul tõend.','При выполнении программы минимум на 75% и сданном зачёте выдаётся свидетельство, иначе — справка.')}</p></div>
  </div>
 </div>
</section>

<section class="sec" style="padding-top:0">
 <div class="wrap">
  <h2>{sp('Dokumendid ja kord','Документы и правила')}</h2>
  <div class="dgrid">{docs}</div>
 </div>
</section>

<section id="registreeru" class="sec">
 <div class="wrap">
  <div class="reg">
   <div>
    <h2>{sp('Registreeru koolitusele','Запишись на обучение')}</h2>
    <p class="lead">{sp('Täida vorm ja võtame sinuga ühendust.','Заполни форму, и мы свяжемся с тобой.')}</p>
    <p><a class="phone" href="tel:{PHONE_HREF}">{PHONE}</a><br><a href="mailto:{MAIL}">{MAIL}</a></p>
   </div>
   <form id="f">
    <div class="row">
     <label>{sp('Nimi','Имя')}<input name="name" required minlength="2" maxlength="100" autocomplete="name"></label>
     <label>{sp('Telefon','Телефон')}<input name="phone" type="tel" required minlength="5" maxlength="30" autocomplete="tel"></label>
    </div>
    <label>{sp('E-post','E-mail')}<input name="email" type="email" required autocomplete="email"></label>
    <label>{sp('Koolitus','Программа')}<select name="course" id="course" required></select></label>
    <label>{sp('Kommentaar','Комментарий')}<textarea name="msg" maxlength="1000"></textarea></label>
    <input class="hp" name="website" tabindex="-1" autocomplete="off">
    <label class="chk"><input type="checkbox" required>{sp('Nõustun andmete töötlemisega registreerimise eesmärgil.','Согласен на обработку данных для целей регистрации.')}</label>
    <button class="btn" type="submit">{sp('Saada','Отправить')}</button>
    <div class="ok" id="ok">{sp('Aitäh! Võtame peagi ühendust.','Спасибо! Мы скоро свяжемся с тобой.')}</div>
    <div class="err" id="err">{sp('Midagi läks valesti. Proovi uuesti või helista.','Что-то пошло не так. Попробуй ещё раз или позвони.')}</div>
   </form>
  </div>
 </div>
</section>

<section id="kontakt" class="sec" style="padding-top:0">
 <div class="wrap">
  <h2>{sp('Kontakt','Контакты')}</h2>
  <div class="contacts">
   <div><small>{sp('Ettevõte','Компания')}</small><b>ANTIRE GRUPP OÜ</b><br>{sp('Registrikood','Рег. код')}: 14686350<br>{sp('Majandustegevusteade nr','Уведомление о хозяйственной деятельности №')} 262867</div>
   <div><small>{sp('Aadress','Адрес')}</small><b>Maleva 2C, Tallinn</b></div>
   <div><small>{sp('E-post','E-mail')}</small><a href="mailto:{MAIL}">{MAIL}</a></div>
   <div><small>{sp('Telefon','Телефон')}</small><a href="tel:{PHONE_HREF}">{PHONE}</a></div>
  </div>
 </div>
</section>
</main>
'''
    s += foot()
    write('index.html', s)

def page_course(c):
    et_l, ru_l = course_langs(c)
    body = {'et': render(parse(et_l), True), 'ru': render(parse(ru_l), True)}
    job = f'<span class="tag job">{sp("Töövõimalusega","С трудоустройством")}</span>' if c['job'] else ''
    dates = f'<div><small>{sp("Toimumise aeg","Сроки")}</small><b>{E(c["dates"])}</b></div>' if c['dates'] else ''
    s = head(f"{c['et']} — Antire Õpe", f"{c['ru']} — Antire Õpe", c['d_et'])
    s += f'''
<main>
<section class="chead">
 <div class="wrap cgrid">
  <div>
   <a class="crumb" href="/#kursused">← {sp('Kõik koolitused','Все программы')}</a>
   <h1>{sp(E(c['et']), E(c['ru']))}</h1>
   <p class="lead">{sp(E(c['d_et']), E(c['d_ru']))}</p>
   <div class="tags"><span class="tag">{c['hours']} {sp('ak. tundi','ак. часов')}</span><span class="tag">{sp('Õppekeel: vene','Язык обучения: русский')}</span>{job}</div>
  </div>
  <img class="cimg" src="/img/{c['img']}" alt="">
 </div>
</section>
<section class="sec" style="padding-top:30px">
 <div class="wrap layout">
  <article class="doc">
   <div class="et">{body['et']}</div>
   <div class="ru">{body['ru']}</div>
  </article>
  <aside class="side">
   <div class="sidecard">
    <div class="price">{eur(c['price'])}</div>
    <div><small>{sp('Maht','Объём')}</small><b>{c['hours']} {sp('ak. tundi','ак. часов')}</b></div>
    <div><small>{sp('Asukoht','Место')}</small><b>{E(c['place'])}</b></div>
    {dates}
    <div><small>{sp('Õppekeel','Язык обучения')}</small><b>{sp('Vene keel','Русский')}</b></div>
    <a class="btn" href="/?k={c['slug']}#registreeru">{sp('Registreeru','Записаться')}</a>
    <a class="phone2" href="tel:{PHONE_HREF}">{PHONE}</a>
   </div>
  </aside>
 </div>
</section>
</main>
'''
    s += foot()
    write(f'programm/{c["slug"]}.html', s)

def page_doc(d):
    r = doc_langs(d)
    t_et, b_et = r['et']; t_ru, b_ru = r['ru']
    s = head(f'{t_et} — Antire Õpe', f'{t_ru} — Antire Õpe', t_et)
    s += f'''
<main>
<section class="chead">
 <div class="wrap">
  <a class="crumb" href="/dokumendid/">← {sp('Dokumendid','Документы')}</a>
  <h1 class="dt">{sp(E(t_et), E(t_ru))}</h1>
 </div>
</section>
<section class="sec" style="padding-top:30px">
 <div class="wrap narrow">
  <article class="doc">
   <div class="et">{render(b_et)}</div>
   <div class="ru">{render(b_ru)}</div>
  </article>
 </div>
</section>
</main>
'''
    s += foot()
    write(f'dokumendid/{d["slug"]}.html', s)

def page_docs_index():
    items = ''
    for d in DOCS:
        r = doc_langs(d)
        items += f'<a class="dcard big" href="/dokumendid/{d["slug"]}"><span class="di">§</span><span>{sp(E(r["et"][0]), E(r["ru"][0]))}</span><i>→</i></a>'
    s = head('Dokumendid — Antire Õpe', 'Документы — Antire Õpe', 'Õppekorraldus / учебные правила')
    s += f'''
<main>
<section class="chead"><div class="wrap"><h1>{sp('Dokumendid ja kord','Документы и правила')}</h1>
<p class="lead">{sp('Õppekorraldus, õppetasu, väljaarvamine ja kvaliteedi tagamine.','Организация обучения, оплата, отчисление и обеспечение качества.')}</p></div></section>
<section class="sec" style="padding-top:30px"><div class="wrap narrow"><div class="dgrid one">{items}</div></div></section>
</main>
'''
    s += foot()
    write('dokumendid/index.html', s)

def js_data():
    items = ','.join(f'{{slug:"{c["slug"]}",et:"{c["et"]}",ru:"{c["ru"]}",p:{c["price"]}}}' for c in COURSES)
    return 'window.COURSES=[' + items + '];\n'

def main():
    if os.path.isdir(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copytree(os.path.join(ROOT, 'img'), os.path.join(OUT, 'img'))
    shutil.copy(os.path.join(ROOT, 'favicon.ico'), os.path.join(OUT, 'favicon.ico'))
    shutil.copytree(os.path.join(ROOT, 'assets', 'css'), os.path.join(OUT, 'css'))
    os.makedirs(os.path.join(OUT, 'js'))
    app = open(os.path.join(ROOT, 'assets', 'js', 'app.js'), encoding='utf-8').read()
    write('js/app.js', js_data() + app)
    page_index()
    for c in COURSES: page_course(c)
    for d in DOCS: page_doc(d)
    page_docs_index()
    print('built', sum(len(f) for _, _, f in os.walk(OUT)), 'files')

if __name__ == '__main__':
    main()
