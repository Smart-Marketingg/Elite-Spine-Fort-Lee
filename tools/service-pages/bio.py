#!/usr/bin/env python3
"""Builds michael-yarish-dpt.html for Fort Lee. Facts come from his bio on the Paramus site
(degrees, years, certifications, interests); the wording is Fort Lee's own.
Run:  python3 -I tools/service-pages/bio.py   then   node tools/seo-guard.mjs update"""
import html, json, os, re, datetime
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
rd = lambda f: open(os.path.join(ROOT, f), encoding='utf-8').read()
def wr(f, s): open(os.path.join(ROOT, f), 'w', encoding='utf-8').write(s)
e = lambda s: html.escape(s, quote=True)
BASE = 'https://www.elitespine-nj.com'; BOOK = 'https://www.zocdoc.com/practice/elite-spine-and-sports-care-60454'
SLUG = 'michael-yarish-dpt'; URL = f'{BASE}/{SLUG}'
PHOTO = 'https://static.wixstatic.com/media/6515c6_5ed27acc026c40bfa11862df5bb06691~mv2.webp/v1/fill/w_700,h_900,al_c,q_85,enc_avif,quality_auto/team.webp'
TITLE = 'Michael Yarish, DPT | Physical Therapist in Fort Lee, NJ'
DESC = 'Meet Michael Yarish, DPT, Clinic Director at Elite Spine in Fort Lee, NJ. Doctor of Physical Therapy certified in Graston, dry needling and the McKenzie Method.'
assert len(TITLE) <= 60 and len(DESC) <= 160, (len(TITLE), len(DESC))
SECTIONS = [
 ('How he works with patients', [
  "Michael Yarish has practiced physical therapy for more than seven years, and his first appointment with a new patient is mostly a conversation. He wants to know what hurts, but also what your days look like: the job, the commute, the sport or the grandchild you want to keep up with. Pain rarely has a single cause, and he treats the person as well as the joint.",
  "From there he builds a program for you alone. Two people with the same sore back can leave his office with very different plans, because their bodies, schedules and goals are different. He explains what he is doing and why, so you know how to look after yourself once you are discharged."]),
 ('Training and certifications', [
  "Michael grew up professionally in New Jersey. He completed his bachelor's degree at The College of New Jersey in 2014, then moved to Los Angeles to earn his Doctor of Physical Therapy at West Coast University in 2017 before coming home to practice.",
  "Since then he has added three advanced certifications. He is a Graston Technique Specialist, which he uses for scar tissue and long-irritated tendons. He is certified in dry needling for stubborn muscle trigger points. And he is certified in the McKenzie Method, a system for assessing and treating back, neck and joint pain that leans on specific movements you can repeat on your own."]),
 ('Away from the clinic', [
  "He knows what it is like to be kept from the things you enjoy. Outside work he lifts on a structured strength program, plays golf whenever the weather allows and rides his motorcycle. He and his wife, Annalisse, are active in the community."]),
]
CREDS = ['Doctor of Physical Therapy (DPT), West Coast University, 2017', 'B.S., The College of New Jersey, 2014',
         'Graston Technique Specialist (GTS)', 'Certified in Dry Needling (Cert. DN)', 'McKenzie Method certified']
CARE = [('Physical Therapy', 'physical-therapy'), ('Dry Needling', 'dry-needling'), ('Graston Technique', 'graston-technique'),
        ('Lower Back Pain', 'lower-back-pain-treatment'), ('Sports Injuries', 'sports-injury-treatment'), ('Pre & Post-Op Rehab', 'pre-post-op-rehab')]
CHECK = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg>'

shell = rd('insurance.html')
clinic = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', rd('index.html'), re.S).group(1))['@graph'][0]
person = {'@type': 'Person', '@id': URL + '#person', 'name': 'Michael Yarish', 'honorificSuffix': 'DPT, GTS, Cert. DN',
          'jobTitle': 'Clinic Director', 'image': PHOTO, 'url': URL, 'worksFor': {'@id': BASE + '/#clinic'},
          'alumniOf': ['The College of New Jersey', 'West Coast University'],
          'knowsAbout': ['Physical therapy', 'Graston Technique', 'Dry needling', 'McKenzie Method']}
graph = [{'@type': 'ProfilePage', '@id': URL, 'url': URL, 'name': TITLE, 'description': DESC, 'mainEntity': {'@id': URL + '#person'},
          'isPartOf': {'@id': BASE + '/#website'}}, person,
         {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': BASE + '/'},
            {'@type': 'ListItem', 'position': 2, 'name': 'Our Team', 'item': BASE + '/team'},
            {'@type': 'ListItem', 'position': 3, 'name': 'Michael Yarish, DPT', 'item': URL}]}, clinic]
ld = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, separators=(',', ':'))
head = f'''<!DOCTYPE html>
<html lang="en">
<head>
{shell[shell.index('<meta charset'):shell.index('<title>')]}<title>{e(TITLE)}</title>
<meta name="description" content="{e(DESC)}" />
<meta property="og:type" content="profile" />
<meta property="og:site_name" content="Elite Spine &amp; Sports Care" />
<meta property="og:url" content="{URL}" />
<meta property="og:title" content="{e(TITLE)}" />
<meta property="og:description" content="{e(DESC)}" />
<meta property="og:image" content="{BASE}/images/og-image.jpg" />
<meta property="og:locale" content="en_US" />
<meta name="twitter:card" content="summary_large_image" />
<meta name="twitter:title" content="{e(TITLE)}" />
<meta name="twitter:description" content="{e(DESC)}" />
<meta name="twitter:image" content="{BASE}/images/og-image.jpg" />
<link rel="canonical" href="{URL}" />

{shell[shell.index('<link rel="preconnect"'):shell.index('<script type="application/ld+json">')]}<link rel="stylesheet" href="services.css" />
<script type="application/ld+json">{ld}</script>
</head>
'''
prose = '\n      '.join(f'<h2 class="h2 h2--dark">{e(h)}</h2>\n      ' + '\n      '.join(f'<p>{e(p)}</p>' for p in ps) for h, ps in SECTIONS)
main = f'''<main id="top">

<section class="subhero">
  <div class="subhero__media" aria-hidden="true">
    <img src="images/team-hero-opt.jpg" alt="" />
    <div class="subhero__shade"></div>
  </div>
  <div class="subhero__inner">
    <nav class="crumbs" aria-label="Breadcrumb">
      <a href="/">Home</a>
      <span>/</span>
      <a href="/team">Our Team</a>
      <span>/</span>
      <strong>Michael Yarish</strong>
    </nav>
    <h1>Michael Yarish, <span class="accent">DPT</span></h1>
    <p class="subhero__sub">Clinic Director at our Fort Lee office. Doctor of Physical Therapy, Graston Technique Specialist, and certified in dry needling and the McKenzie Method.</p>
    <div class="subhero__ctas">
      <a class="btn btn--primary btn--lg" href="{BOOK}" target="_blank" rel="noopener">Book Appointment</a>
      <a class="btn btn--ghost btn--lg" href="tel:+12015920800">Call (201) 592-0800</a>
    </div>
  </div>
</section>

<section class="psec psec--light" id="bio">
  <div class="psec__inner svc-bio">
    <img class="svc-bio__photo" src="{PHOTO}" alt="Michael Yarish, DPT, Clinic Director at Elite Spine in Fort Lee, NJ" width="700" height="900" />
    <div class="svc-prose">
      <span class="eyebrow eyebrow--dark">Clinic Director</span>
      {prose}
    </div>
  </div>
</section>

<section class="symptoms">
  <div class="symptoms__inner">
    <div class="symptoms__head">
      <span class="eyebrow eyebrow--dark">Credentials</span>
      <h2 class="h2 h2--dark">Education and certifications</h2>
    </div>
    <ul class="symptoms__list">{''.join(f'<li>{CHECK}{e(c)}</li>' for c in CREDS)}</ul>
  </div>
</section>

<section class="symptoms svc-local">
  <div class="symptoms__inner">
    <div class="symptoms__head">
      <span class="eyebrow eyebrow--dark">Care He Provides</span>
      <h2 class="h2 h2--dark">See Michael in Fort Lee for</h2>
      <p class="lede lede--dark">Appointments are at 1622 Parker Ave, Suite 2B. Call <a href="tel:+12015920800">(201) 592-0800</a> or <a href="/#request">send a request</a>.</p>
    </div>
    <ul class="symptoms__list">{''.join(f'<li>{CHECK}<a href="/{s}-fort-lee-nj">{e(n)}</a></li>' for n, s in CARE)}</ul>
  </div>
</section>

</main>'''
wr(SLUG + '.html', head + shell[shell.index('<body>'):shell.index('<main')] + main + shell[shell.index('</main>') + 7:])

# team page: link the card to the bio
for f in ('team.html',):
    t = rd(f)
    if '/michael-yarish-dpt' not in t:
        old = '<h3 class="tcard__name">Michael Yarish, DPT</h3>\n          <p class="tcard__role">Clinic Director</p>'
        assert old in t
        t = t.replace(old, '<h3 class="tcard__name"><a href="/michael-yarish-dpt">Michael Yarish, DPT</a></h3>\n          <p class="tcard__role">Clinic Director</p>\n          <p class="tcard__more"><a href="/michael-yarish-dpt">Read full bio</a></p>')
        wr(f, t)
sm = rd('sitemap.xml')
if URL + '<' not in sm:
    wr('sitemap.xml', sm.replace('</urlset>', f"  <url>\n    <loc>{URL}</loc>\n    <lastmod>{datetime.date.today().isoformat()}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.7</priority>\n  </url>\n</urlset>"))
print('built', SLUG)
