#!/usr/bin/env python3
"""Builds the Fort Lee service and condition pages from content.py.

  python3 -I tools/service-pages/build.py            confirmed pages only
  python3 -I tools/service-pages/build.py --all      also the pages that still need the clinic's OK

It reuses the nav, footer and tracking tags of insurance.html, writes <slug>.html at the
repo root, points nav / footer / services.js / _redirects / redirect-map.js at the new pages
and adds them to sitemap.xml. Afterwards run:  node tools/seo-guard.mjs update
"""
import html, json, os, re, sys, datetime
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import content
ALL = '--all' in sys.argv
BASE = 'https://www.elitespine-nj.com'
BOOK = 'https://www.zocdoc.com/practice/elite-spine-and-sports-care-60454'
S = '-fort-lee-nj'
PAGES = [p for p in content.PAGES if ALL or p['group'] == 'confirmed']
BY = {p['slug']: p for p in PAGES}
e = lambda s: html.escape(s, quote=True)
rd = lambda f: open(os.path.join(ROOT, f), encoding='utf-8').read()
def wr(f, s):
    open(os.path.join(ROOT, f), 'w', encoding='utf-8').write(s)

CHECK = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg>'
ARROW = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
PLUS = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg>'

shell = rd('insurance.html')
clinic = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', rd('index.html'), re.S).group(1))['@graph'][0]
assert clinic['@type'] == 'MedicalClinic'
head_keep = shell[shell.index('<meta charset'):shell.index('<title>')]          # viewport, verification, GA4
head_assets = shell[shell.index('<link rel="preconnect"'):shell.index('<script type="application/ld+json">')]
body_top = shell[shell.index('<body>'):shell.index('<main')]
body_end = shell[shell.index('</main>') + len('</main>'):]

def h1_of(p): return p.get('h1', p['name'])
def title_of(p): return f"{h1_of(p)} in Fort Lee, NJ | Elite Spine"
def desc_of(p):
    d = p['sub']
    assert len(d) <= 160, (p['slug'], len(d))
    return d
def url_of(slug): return f"{BASE}/{slug}"

def page(p):
    url, title, desc = url_of(p['slug']), title_of(p), desc_of(p)
    assert len(title) <= 62, (title, len(title))
    crumb_mid = ('Treatments', '/conditions-services#services') if p['kind'] == 'treatment' else ('Conditions', '/conditions-services#conditions')
    about = {'@type': 'MedicalTherapy' if p['kind'] == 'treatment' else 'MedicalCondition', 'name': p['name']}
    graph = [
      {'@type': 'MedicalWebPage', '@id': url, 'url': url, 'name': title, 'description': desc, 'about': about,
       'provider': {'@id': BASE + '/#clinic'}, 'isPartOf': {'@id': BASE + '/#website'}},
      {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': BASE + '/'},
        {'@type': 'ListItem', 'position': 2, 'name': crumb_mid[0], 'item': BASE + '/conditions-services'},
        {'@type': 'ListItem', 'position': 3, 'name': p['name'], 'item': url}]},
      {'@type': 'FAQPage', '@id': url + '#faq', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in p['faqs']]},
      clinic]
    ld = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, separators=(',', ':'))
    head = f'''<!DOCTYPE html>
<html lang="en">
<head>
{head_keep}<title>{e(title)}</title>
<meta name="description" content="{e(desc)}" />
<meta property="og:type" content="website" />
<meta property="og:site_name" content="Elite Spine &amp; Sports Care" />
<meta property="og:url" content="{url}" />
<meta property="og:title" content="{e(title)}" />
<meta property="og:description" content="{e(desc)}" />
<meta property="og:image" content="{BASE}/images/og-image.jpg" />
<meta property="og:image:width" content="1200" />
<meta property="og:image:height" content="630" />
<meta property="og:locale" content="en_US" />
<meta name="twitter:card" content="summary_large_image" />
<meta name="twitter:title" content="{e(title)}" />
<meta name="twitter:description" content="{e(desc)}" />
<meta name="twitter:image" content="{BASE}/images/og-image.jpg" />
<link rel="canonical" href="{url}" />

{head_assets}<link rel="stylesheet" href="services.css" />
<script type="application/ld+json">{ld}</script>
</head>
'''
    intro = '\n      '.join(f'<p>{e(t)}</p>' for t in p['intro'])
    signs = ''.join(f'<li>{CHECK}{e(t)}</li>' for t in p['signs'])
    steps = '\n      '.join(f'''<div class="svc-step">
        <span class="svc-step__n">{i}</span>
        <h3>{e(t)}</h3>
        <p>{e(x)}</p>
      </div>''' for i, (t, x) in enumerate(p['steps'], 1))
    faqs = '\n      '.join(f'''<details class="faq__item"{' open' if i == 0 else ''}>
        <summary>
          <span>{e(q)}</span>
          <span class="faq__icon" aria-hidden="true"></span>
        </summary>
        <div class="faq__body">
          <p>{e(a)}</p>
        </div>
      </details>''' for i, (q, a) in enumerate(p['faqs']))
    pt = p.get('partner'); partner = ''
    if pt:
        partner = f'''<section class="psec psec--light svc-partner" id="online">
  <div class="psec__inner">
    <div class="psec__head">
      <span class="eyebrow eyebrow--dark">Online Option</span>
      <h2 class="h2 h2--dark">{e(pt['title'])}</h2>
      <p class="lede lede--dark">{e(pt['text'])}</p>
      <p class="svc-partner__cta"><a class="btn btn--primary btn--lg" href="{e(pt['url'])}" target="_blank" rel="sponsored nofollow noopener">{e(pt['cta'])}</a></p>
      <p class="svc-partner__note">{e(pt['name'])} is a separate company. Elite Spine may receive a referral fee if you sign up through this link.</p>
    </div>
  </div>
</section>

'''

    rel = []
    for r in p['related']:
        q = BY.get(r + S)
        if not q: continue
        rel.append(f'''<a class="ccard" href="/{q['slug']}">
        <span class="ccard__icon">{PLUS}</span>
        <h3>{e(q['name'])}</h3>
        <p>{e(q['sub'])}</p>
        <span class="ccard__more">Learn More {ARROW}</span>
      </a>''')
    rel = '\n      '.join(rel)
    lower = p['name'].lower() if p['kind'] == 'treatment' else p['name'].lower()
    about_h2 = f"How {lower} works at our Fort Lee office" if p['kind'] == 'treatment' else f"Understanding {lower}"
    main = f'''<main id="top">

<section class="subhero">
  <div class="subhero__media" aria-hidden="true">
    <img src="images/{p['img']}" alt="" />
    <div class="subhero__shade"></div>
  </div>
  <div class="subhero__inner">
    <nav class="crumbs" aria-label="Breadcrumb">
      <a href="/">Home</a>
      <span>/</span>
      <a href="{crumb_mid[1]}">{crumb_mid[0]}</a>
      <span>/</span>
      <strong>{e(p['name'])}</strong>
    </nav>
    <h1>{e(h1_of(p))} in <span class="accent">Fort Lee, NJ</span></h1>
    <p class="subhero__sub">{e(p['sub'])}</p>
    <div class="subhero__ctas">
      <a class="btn btn--primary btn--lg" href="{BOOK}" target="_blank" rel="noopener">Book Appointment</a>
      <a class="btn btn--ghost btn--lg" href="tel:+12015920800">Call (201) 592-0800</a>
    </div>
  </div>
</section>

<section class="psec psec--light" id="about">
  <div class="psec__inner">
    <div class="svc-prose">
      <span class="eyebrow eyebrow--dark">{e(p['name'])} in Fort Lee</span>
      <h2 class="h2 h2--dark">{e(about_h2)}</h2>
      {intro}
    </div>
  </div>
</section>

<section class="symptoms">
  <div class="symptoms__inner">
    <div class="symptoms__head">
      <span class="eyebrow eyebrow--dark">Is this you?</span>
      <h2 class="h2 h2--dark">{e(p['signs_title'])}</h2>
    </div>
    <ul class="symptoms__list">{signs}</ul>
  </div>
</section>

<section class="psec psec--light" id="visit">
  <div class="psec__inner">
    <div class="psec__head">
      <span class="eyebrow eyebrow--dark">Your Visit</span>
      <h2 class="h2 h2--dark">What to expect</h2>
    </div>
    <div class="svc-steps">
      {steps}
    </div>
  </div>
</section>

<section class="faq" id="faq">
  <div class="faq__inner">
    <div class="faq__head">
      <span class="eyebrow eyebrow--accent">Questions</span>
      <h2 class="h2">{e(p['name'])}: common questions</h2>
    </div>
    <div class="faq__list">
      {faqs}
    </div>
  </div>
</section>

<section class="symptoms svc-local">
  <div class="symptoms__inner">
    <div class="symptoms__head">
      <span class="eyebrow eyebrow--dark">Fort Lee Office</span>
      <h2 class="h2 h2--dark">1622 Parker Ave, Suite 2B</h2>
      <p class="lede lede--dark">{e(p['local'])} We are a short drive from the George Washington Bridge. Call <a href="tel:+12015920800">(201) 592-0800</a> or <a href="/#request">send a request</a>, and we will check your <a href="/insurance">insurance</a> before your first visit.</p>
    </div>
    <ul class="symptoms__list"><li>{CHECK}Fort Lee</li><li>{CHECK}Edgewater</li><li>{CHECK}Cliffside Park</li><li>{CHECK}Leonia</li><li>{CHECK}Palisades Park</li><li>{CHECK}Englewood</li><li>{CHECK}Englewood Cliffs</li></ul>
  </div>
</section>

{partner}<section class="cindex" id="related">
  <div class="cindex__inner">
    <div class="cindex__head">
      <span class="eyebrow eyebrow--dark">Related Care</span>
      <h2 class="h2 h2--dark">Often paired with {e(lower)}</h2>
    </div>
    <div class="cgrid">
      {rel}
    </div>
  </div>
</section>

<section class="finalcta" id="book">
  <div class="finalcta__bg" aria-hidden="true">
    <div class="finalcta__col finalcta__col--l" style="background-image:url('images/cta-left-opt.jpg')"></div>
    <div class="finalcta__col finalcta__col--r" style="background-image:url('images/cta-right-opt.jpg')"></div>
    <div class="finalcta__center"></div>
  </div>
  <div class="finalcta__content">
    <h2 class="finalcta__title">Ready to get this looked at?</h2>
    <p class="finalcta__sub">Book an evaluation at our Fort Lee office. You will leave the first visit knowing what is going on and what the plan is.</p>
    <div class="finalcta__ctas">
      <a class="btn btn--primary btn--lg" href="{BOOK}" target="_blank" rel="noopener">Book Appointment</a>
      <a class="btn btn--ghost btn--lg" href="tel:+12015920800">Call (201) 592-0800</a>
    </div>
  </div>
</section>

</main>'''
    return head + body_top + main + body_end

# ---------- write pages ----------
for p in PAGES:
    wr(p['slug'] + '.html', page(p))

# ---------- links in nav, mobile menu, footer of every page ----------
LABEL = {}
for p in PAGES:
    LABEL[e(p['name'])] = '/' + p['slug']
LABEL.update({k: v for k, v in {'Headaches': '/headache-migraine-treatment' + S, 'Post-Op Recovery': '/pre-post-op-rehab' + S}.items()})
def relink(doc):
    def sub(m):
        label = m.group(3).strip()
        return f'<a href="{LABEL[label]}"{m.group(2)}>{m.group(3)}</a>' if label in LABEL else m.group(0)
    return re.sub(r'<a href="(/?conditions-services(?:\.html)?(?:#[a-z]+)?|/[a-z-]+-fort-lee-nj)"([^>]*)>([^<]+)</a>', sub, doc)
for f in sorted(os.listdir(ROOT)):
    if f.endswith('.html'):
        s = rd(f); t = relink(s)
        if t != s: wr(f, t)

# ---------- services.js: modal "learn more" + chips go to the new pages ----------
js = rd('services.js')
def js_map(m):
    name = m.group(1); p = next((x for x in PAGES if x['name'] == name), None)
    return f'"{name}": "/{p["slug"]}"' if p else m.group(0)
js = re.sub(r'"([A-Za-z &]+)": (?:SERVICES|"/[a-z-]+")(?=,|\n)', js_map, js)
wr('services.js', js)

# ---------- redirects: old Wix URLs -> matching new page ----------
OLD = {'/physical-therapy': 'physical-therapy', '/chiropractic-care': 'chiropractic-care',
       '/extracorporeal-shockwave-therapy': 'shockwave-therapy', '/active-release-technique-art': 'active-release-technique',
       '/copy-of-pre-post-operation': 'dry-needling', '/dry-needling': 'dry-needling',
       '/pre-post-operation': 'pre-post-op-rehab', '/deep-tissue-laser-therapy': 'deep-tissue-laser-therapy',
       '/graston-technique': 'graston-technique', '/massage-therapy': 'massage-therapy',
       '/occupational-therapy': 'hand-therapy'}
red = rd('_redirects').rstrip('\n').split('\n'); rmap = rd('redirect-map.js')
have = {l.split()[0]: i for i, l in enumerate(red) if l and not l.startswith('#') and len(l.split()) >= 2}
extra = []
for old, stem in OLD.items():
    if stem + S not in BY: continue
    new = '/' + stem + S
    line = f"{old:<37} {new:<40} 301"
    if old in have: red[have[old]] = line
    else: extra.append(line)
    if re.search(r'"%s":' % re.escape(old), rmap): rmap = re.sub(r'("%s":\s*)"[^"]*"' % re.escape(old), r'\1"%s"' % new, rmap)
    else: rmap = rmap.replace('  // About / team', f'  "{old}": "{new}",\n\n  // About / team', 1)
if '/insurance-1' not in have: extra.append(f"{'/insurance-1':<37} {'/insurance':<40} 301")
if extra:
    i = next(i for i, l in enumerate(red) if l.startswith('# About'))
    red[i:i] = extra + ['']
if '"/insurance-1"' not in rmap: rmap = rmap.replace('"/insurance": "/insurance",', '"/insurance": "/insurance",\n  "/insurance-1": "/insurance",')
wr('_redirects', '\n'.join(red) + '\n'); wr('redirect-map.js', rmap)

# ---------- sitemap ----------
sm = rd('sitemap.xml'); today = datetime.date.today().isoformat(); add = ''
for p in PAGES:
    if url_of(p['slug']) + '<' not in sm:
        add += f"  <url>\n    <loc>{url_of(p['slug'])}</loc>\n    <lastmod>{today}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.8</priority>\n  </url>\n"
wr('sitemap.xml', sm.replace('</urlset>', add + '</urlset>'))
print('built', len(PAGES), 'pages')
