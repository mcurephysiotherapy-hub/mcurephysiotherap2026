#!/usr/bin/env python3
"""M-CURE static site generator. Usage: python3 build.py  ->  dist/"""
import json, re, shutil, html, os
from pathlib import Path
from urllib.parse import quote
R = Path(__file__).parent; D = R / 'dist'
CFG = dict(
 site='https://mcurephysiotherapy.in',
 name='M-CURE Physiotherapy and Rehab Clinic',
 phone='+919284133562', phone_disp='+91 92841 33562',
 wa='919284133562',
 clinic_email='Mcurephysiotherapy@gmail.com',
 doctor='Dr.Ashwinie P Kashid', quals='BPTH, MOTPT, MIAP', role='Consultant Physiotherapist',  # name/quals per clinic signage - confirm
 form_endpoint='',  # e.g. a Formspree URL; empty = enquiry opens WhatsApp pre-filled
 addr='Rama Heights, Plot No. 278, Nashik - Pune Highway, Near Aahar Veg Restaurant, PCNTDA, Sector Number 4, Moshi, Pimpri-Chinchwad, Maharashtra 411070',
 areas=['Moshi','Spine Road','Bhosari','Chikhali','Charholi','Alandi','Dighi','Talawade','Sector 4 PCNTDA'])
MAPQ = 'M-CURE Physiotherapy and Rehab Clinic, Rama Heights, Nashik Pune Highway, Sector 4 PCNTDA, Moshi, Pimpri-Chinchwad 411070'
GOOGLE_REVIEW_URL = 'https://www.google.com/maps/search/?api=1&query=' + quote(MAPQ, safe='')
S = json.load(open(R / 'src/services.json', encoding='utf8'))
BLOGS = json.load(open(R / 'src/blog-posts.json', encoding='utf8'))
SHORT = ['Orthopedic Physiotherapy','Back Pain & Sciatica','Neck Pain & Cervical Spondylosis','Sports Injury Rehabilitation','Post-Surgical Rehabilitation','Joint & Arthritis Rehabilitation','Neurological Physiotherapy',"Women's Health & Pelvic Floor",'Manual Therapy','Home Physiotherapy']
NEW_SERVICE_SLUGS = [
    'orthopedic-physiotherapy',
    'back-pain-sciatica',
    'neck-pain-treatment',
    'sports-injury-rehabilitation',
    'post-surgical-rehabilitation',
    'joint-arthritis-rehabilitation',
    'neurological-physiotherapy',
    'womens-health-pelvic-floor',
    'manual-therapy',
    'home-physiotherapy',
]
OLD_SERVICE_SLUGS = [
    'orthopedic-physiotherapy-moshi',
    'back-pain-physiotherapy-moshi',
    'neck-pain-physiotherapy-moshi',
    'sports-injury-rehab-moshi',
    'post-surgical-rehabilitation-moshi',
    'joint-arthritis-rehabilitation-moshi',
    'neurological-physiotherapy-moshi',
    'womens-health-physiotherapy-moshi',
    'manual-therapy-moshi',
    'home-physiotherapy-moshi',
]
ALT = {'treatment-room-wide':'Treatment room with plinths and exercise equipment at M-CURE clinic, Moshi','treatment-room-brick-wall':'Treatment area with brick feature wall at M-CURE clinic, Moshi','exercise-corner-mirror':'Exercise corner with mirror, steps and weights at M-CURE clinic, Moshi','consultation-desk':'Consultation desk at M-CURE clinic, Moshi','treatment-room-entrance-view':'View of the M-CURE treatment room from the entrance, Moshi','clinic-entrance-signage':'Entrance and signage of M-CURE Physiotherapy Clinic, Moshi'}
for i, s in enumerate(S):
    s['old_slug'] = s['slug'].strip('/')
    s['slug'] = NEW_SERVICE_SLUGS[i]; s['short'] = SHORT[i]
e = lambda x: html.escape(x, quote=True)
CLARITY = '''<script type="text/javascript">
    (function(c,l,a,r,i,t,y){
        c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};
        t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;
        y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);
    })(window, document, "clarity", "script", "zi8cunnsw4");
</script>'''
def label(t):
    m = re.match(r'^([^:]{3,85}):\s+(.*)$', t)
    return f'<strong>{e(m.group(1))}.</strong> {e(m.group(2))}' if m and not t.startswith('Phase') else e(t)
def jd(o): return '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False) + '</script>'
BIZ = {'@type':['LocalBusiness','Physiotherapy'],'@id':CFG['site']+'/#clinic','name':CFG['name'],'url':CFG['site']+'/','telephone':CFG['phone'],
 'image':CFG['site']+'/assets/hero/mcure-clinic-treatment-room-wide.webp','logo':CFG['site']+'/assets/logo/m-cure-logo.png',
 'address':{'@type':'PostalAddress','streetAddress':'Rama Heights, Plot No. 278, Nashik - Pune Highway, Near Aahar Veg Restaurant, PCNTDA, Sector 4, Moshi','addressLocality':'Pimpri-Chinchwad','addressRegion':'Maharashtra','postalCode':'411070','addressCountry':'IN'},
 'areaServed':[{'@type':'Place','name':a} for a in CFG['areas']]}
def page(path, title, desc, body, depth=1, schema=(), img='hero/mcure-clinic-treatment-room-wide.webp', crumbs=None):
    P = '../' * depth; url = CFG['site'] + '/' + (path + '/' if path else '')
    sch = [dict(BIZ, **{'@context':'https://schema.org'})] + list(schema)
    if crumbs: sch.append({'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':n+1,'name':c[0],'item':CFG['site']+'/'+c[1]} for n,c in enumerate(crumbs)]})
    nav = ''.join(f'<li><a href="{P}{x[1]}">{x[0]}</a></li>' for x in [('About Us','about/')])
    sub = ''.join(f'<li><a href="{P}{s["slug"]}/">{e(s["short"])}</a></li>' for s in S)
    nav2 = ''.join(f'<li><a href="{P}{x[1]}">{x[0]}</a></li>' for x in [('Our Doctors','our-doctors/'),('Gallery','gallery/'),('Contact Us','contact/')])
    foot_s = ''.join(f'<li><a href="{P}{s["slug"]}/">{e(s["short"])}</a></li>' for s in S)
    h = f'''<!doctype html><html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{CFG['site']}/assets/{img}"><meta property="og:site_name" content="{CFG['name']}">
<link rel="icon" href="{P}assets/logo/m-cure-logo.png"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600;700&family=Fraunces:opsz,wght@9..144,500;9..144,600&display=swap"><link rel="stylesheet" href="{P}assets/style.css?v=20261208-3">
<style>
.service-layout{{display:grid;grid-template-columns:minmax(0,1fr) 300px;gap:28px;align-items:start;max-width:1200px;margin:0 auto;padding:0 20px 36px}}
.service-main{{min-width:0}}.service-sidebar{{position:sticky;top:96px;display:grid;gap:18px}}
.service-main>.service-intro,.service-main>.sec{{margin:0 0 24px;padding:28px 0;border:0;border-radius:0;background:transparent;box-shadow:none}}
.service-intro-copy{{text-align:center}}.service-intro h1{{max-width:24ch;margin:0 auto .5em}}.service-intro .lead{{margin:0 auto}}.service-intro .btns{{justify-content:center}}
.service-sidebar-card{{padding:22px;border:1px solid #dde6ec;border-radius:16px;background:#fff;box-sizing:border-box}}
.service-sidebar-card h2{{font-size:1.25rem;margin:0 0 14px}}
.service-sidebar-card p{{margin:0 0 14px;line-height:1.55}}
.service-book-card{{background:#12345a;color:#fff}}.service-book-card h2{{color:#fff}}
.service-sidebar-actions{{display:flex;flex-direction:column;align-items:flex-start;gap:10px}}
.service-book-button{{display:inline-block;padding:10px 24px;border-radius:999px;background:#fff;color:#12345a;font-weight:700;text-decoration:none}}
.service-contact-link{{display:block;color:#fff;font-weight:600;text-decoration:none}}
.service-links{{margin:0;padding-left:18px}}.service-links li{{margin:8px 0}}.service-links a{{color:#253347;text-decoration:none}}
.service-hours-note{{color:#506277;font-size:.92rem}}
@media(max-width:980px){{.service-layout{{grid-template-columns:1fr}}.service-sidebar{{position:static;grid-template-columns:repeat(2,minmax(0,1fr))}}.service-sidebar-card:last-child{{grid-column:1/-1}}}}
@media(max-width:700px){{.service-layout{{padding:0 16px 28px}}.service-main>.service-intro,.service-main>.sec{{padding:20px 0}}.service-sidebar{{grid-template-columns:1fr}}.service-sidebar-card:last-child{{grid-column:auto}}.crumb.wrap{{text-align:center}}}}
</style>
{''.join(jd(x) for x in sch)}{CLARITY}</head><body data-wa="{CFG['wa']}" data-email="{e(CFG['clinic_email'])}" data-endpoint="{e(CFG['form_endpoint'])}">
<a class="skip" href="#main">Skip to content</a>
<header class="hdr"><div class="wrap hdr-in"><a href="{P}" class="logo"><img src="{P}assets/logo/m-cure-logo.webp" width="171" height="50" alt="M-CURE Physiotherapy & Rehab Clinic logo"></a>
<button class="burger" aria-label="Menu" aria-expanded="false" aria-controls="nav">Menu</button>
<nav id="nav" aria-label="Main"><ul><li><a href="{P}">Home</a></li>{nav}<li class="has-sub"><a href="{P}services/">Services</a><button class="subtoggle" aria-label="Show services" aria-expanded="false"></button><ul class="sub">{sub}</ul></li>{nav2}</ul>
<a class="btn call" href="tel:{CFG['phone']}">Call Now</a><a class="btn pri" href="{P}contact/#book">Book Appointment</a></nav></div></header>
<main id="main">{body}</main>
<section class="google-review"><div class="wrap"><div><h2>Google Reviews</h2><p>Read patient reviews or share your experience with M-CURE.</p></div><a class="btn pri" href="{GOOGLE_REVIEW_URL}" target="_blank" rel="noopener noreferrer">View on Google</a></div></section>
<footer class="ftr"><div class="wrap fgrid"><div><img src="{P}assets/logo/m-cure-logo.webp" width="171" height="50" alt="M-CURE logo" class="flogo"><p>Physiotherapy and rehabilitation care in Moshi, Pimpri-Chinchwad, led by {e(CFG['doctor'])}.</p></div>
<div><h3>Quick links</h3><ul><li><a href="{P}">Home</a></li><li><a href="{P}about/">About Us</a></li><li><a href="{P}our-doctors/">Our Doctors</a></li><li><a href="{P}gallery/">Gallery</a></li><li><a href="{P}blog/">Blog</a></li><li><a href="{P}sitemap/">Sitemap</a></li><li><a href="{P}contact/">Contact Us</a></li></ul></div>
<div><h3>Our services</h3><ul>{foot_s}</ul></div>
<div><h3>Contact</h3><address>{e(CFG['addr'])}<br><a href="tel:{CFG['phone']}">{CFG['phone_disp']}</a><br><a href="https://wa.me/{CFG['wa']}">WhatsApp us</a></address></div></div>
<div class="wrap fbot"><span>Â© {CFG['name']}</span><span><a href="{P}privacy-policy/">Privacy Policy</a> Â· <a href="{P}terms-and-conditions/">Terms and Conditions</a></span><span>Developed by <a href="tel:+918197473097">Design By Faasadot (8197473097)</a></span></div></footer>
<a class="wafloat" href="https://wa.me/{CFG['wa']}" aria-label="Chat on WhatsApp">WhatsApp</a>
<div class="mbar"><a href="tel:{CFG['phone']}">Call</a><a href="https://wa.me/{CFG['wa']}">WhatsApp</a><a href="{P}contact/#book" class="hl">Book Appointment</a></div>
<div class="scroll-progress" aria-hidden="true"><span></span></div>
<button class="back-to-top" type="button" aria-label="Back to top">â†‘</button>
<script src="{P}assets/site.js?v=20261124" defer></script></body></html>'''
    out = D / path / 'index.html'; out.parent.mkdir(parents=True, exist_ok=True); out.write_text(h, encoding='utf8')
def crumb(P, trail):
    return '<nav class="crumb wrap" aria-label="Breadcrumb"><a href="%s">Home</a>' % P + ''.join(f' / <a href="{P}{u}">{e(t)}</a>' if u else f' / <span aria-current="page">{e(t)}</span>' for t, u in trail) + '</nav>'
def img(name, alt, folder='clinic', cls='', lazy=True, w=None):
    f = f'mcure-{name}.webp' if folder == 'clinic' else name
    return f'<img src="../assets/{folder}/{f}" alt="{e(alt)}" class="{cls}"{" loading=lazy" if lazy else ""}>'
def faqs(items, P=''):
    return '<div class="faq">' + ''.join(f'<details><summary>{e(f["q"])}</summary><p>{e(f["a"])}</p></details>' for f in items) + '</div>'
def faq_ld(items): return {'@context':'https://schema.org','@type':'FAQPage','mainEntity':[{'@type':'Question','name':f['q'],'acceptedAnswer':{'@type':'Answer','text':f['a']}} for f in items]}
def blog_section(section):
    out = f'<section class="blog-section"><h2>{e(section["heading"])}</h2>'
    out += ''.join(f'<p>{e(p)}</p>' for p in section.get('paragraphs', []))
    if section.get('bullets'):
        out += '<ul>' + ''.join(f'<li>{e(item)}</li>' for item in section['bullets']) + '</ul>'
    for subsection in section.get('subsections', []):
        out += f'<h3>{e(subsection["heading"])}</h3>'
        out += ''.join(f'<p>{e(p)}</p>' for p in subsection.get('paragraphs', []))
        if subsection.get('bullets'):
            out += '<ul>' + ''.join(f'<li>{e(item)}</li>' for item in subsection['bullets']) + '</ul>'
    if section.get('table'):
        table = section['table']
        out += '<div class="blog-table-wrap"><table class="blog-table"><thead><tr>'
        out += ''.join(f'<th scope="col">{e(h)}</th>' for h in table['headers'])
        out += '</tr></thead><tbody>'
        out += ''.join('<tr><th scope="row">{}</th>{}</tr>'.format(
            e(row[0]), ''.join(f'<td>{e(cell)}</td>' for cell in row[1:]))
            for row in table['rows'])
        out += '</tbody></table></div>'
    if section.get('faqs'):
        out += faqs(section['faqs'])
    return out + '</section>'
def cta(P, h='Ready to Take the First Step Towards Better Movement?'):
    return f'''<section class="cta"><div class="wrap"><h2>{h}</h2><p>Connect with M-CURE Physiotherapy and Rehab Clinic to discuss your physiotherapy and rehabilitation needs.</p>
<div class="btns"><a class="btn pri" href="tel:{CFG['phone']}">Call Now</a><a class="btn ghost" href="https://wa.me/{CFG['wa']}">WhatsApp Us</a><a class="btn ghost" href="https://www.google.com/maps/dir/?api=1&destination={html.escape(MAPQ.replace(' ','+'))}">Get Directions</a></div></div></section>'''
def loc(P):
    return f'''<section class="sec alt"><div class="wrap two"><div><h2>Visit M-CURE in Moshi</h2><p><strong>{CFG['name']}</strong><br>{e(CFG['addr'])}</p><p><a href="tel:{CFG['phone']}">{CFG['phone_disp']}</a></p><p>Serving {', '.join(CFG['areas'][:-1])} and nearby areas.</p><p class="note">Opening hours: [to be confirmed by the clinic]</p></div>
<iframe title="M-CURE clinic location map" loading="lazy" src="https://www.google.com/maps?q={MAPQ.replace(' ','+')}&output=embed" class="map"></iframe></div></section>'''
def card_services(P):
    return '<div class="grid3">' + ''.join(service_card(s, P) for s in S) + '</div>'
def service_image_url(s, P):
    return f'{P}assets/IMG/{quote(s["short"] + ".webp", safe="")}'
def service_image(s, P, cls, eager=False):
    loading = '' if eager else ' loading="lazy"'
    priority = ' fetchpriority="high"' if eager else ''
    return f'<img src="{service_image_url(s, P)}" alt="{e(s["short"])} physiotherapy service at M-CURE" class="{cls}" width="928" height="1152" decoding="async"{loading}{priority}>'
def service_card(s, P, description=True):
    desc = f'<p>{e(s["desc"].split(". ")[0].rstrip(".")+".")}</p>' if description else ''
    return f'<a class="scard" href="{P}{s["slug"]}/">{service_image(s, P, "scard-img")}<div class="scard-body"><h3>{e(s["short"])}</h3>{desc}<span>Read more</span></div></a>'
def render_items(items):
    o = ''; ul = False
    for it in items:
        if it[0] == 'li':
            if not ul: o += '<ul>'; ul = True
            o += f'<li class="{"subli" if it[2] else ""}">{label(it[1])}</li>'
        else:
            if ul: o += '</ul>'; ul = False
            o += f'<p>{e(it[1])}</p>'
    return o + ('</ul>' if ul else '')
def service_sidebar(P, current):
    links = ''.join(
        '<li><a href="{}{}/"{}>{}</a></li>'.format(
            P, item['slug'], ' aria-current="page"' if item is current else '', e(item['short']))
        for item in S)
    return f'''<aside class="service-sidebar" aria-label="Service information">
<section class="service-sidebar-card service-book-card"><h2>Book Appointment</h2><p>Talk with our team about your physiotherapy needs.</p><div class="service-sidebar-actions"><a class="service-book-button" href="{P}contact/#book">Book Now</a><a class="service-contact-link" href="tel:{CFG['phone']}">Call {CFG['phone_disp']}</a><a class="service-contact-link" href="https://wa.me/{CFG['wa']}">WhatsApp Us</a></div></section>
<section class="service-sidebar-card"><h2>Clinic Hours</h2><p><strong>Opening Hours</strong><br><span class="service-hours-note">Please call to confirm current hours.</span></p><p><strong>Clinic Address</strong><br>{e(CFG['addr'])}</p></section>
<section class="service-sidebar-card"><h2>Our Services</h2><ul class="service-links">{links}</ul></section>
</aside>'''
def service_page(i, s):
    P = '../'; body = crumb(P, [('Services', 'services/'), (s['short'], None)])
    body += '<div class="service-layout"><div class="service-main">'
    body += f'''<section class="service-intro"><div class="service-intro-copy"><h1>{e(s['h1'])}</h1><p class="lead">{e(s['sub'])}</p><div class="btns"><a class="btn pri" href="{P}contact/#book">{e(s['book'])}</a><a class="btn call" href="tel:{CFG['phone']}">Call {CFG['phone_disp']}</a></div></div></section>'''
    steps = False
    for sec in s['secs']:
        h = sec['h']; isstep = bool(h and re.match(r'(Phase|Stage) \d', h))
        if isstep:
            if not steps: body += '<section class="sec"><div class="wrap"><div class="steps">'; steps = True
            n = re.match(r'(?:Phase|Stage) (\d)', h).group(1)
            body += f'<article class="step"><span class="num">{n}</span><div><h3>{e(re.sub(r"^(Phase|Stage) \d:\s*", "", h))}</h3>{render_items(sec["items"])}</div></article>'; continue
        if steps: body += '</div></div></section>'; steps = False
        kind = 'cards' if h and 'Spectrum' in h else 'why' if h and h.startswith('Why') else ''
        body += f'<section class="{ {"cards": "sec alt", "why": "sec why"}.get(kind, "sec") }"><div class="wrap prose">' + (f'<h2>{e(h)}</h2>' if h else '')
        if kind:
            body += ''.join(f'<p>{e(x[1])}</p>' for x in sec['items'] if x[0] == 'p') + '<div class="grid2">' + ''.join(f'<div class="fc">{label(x[1])}</div>' for x in sec['items'] if x[0] == 'li') + '</div>'
        else: body += render_items(sec['items'])
        body += '</div></section>'
    if steps: body += '</div></div></section>'
    rel = [x for x in S if x is not s][:0] or [S[(i + k) % len(S)] for k in (1, 2, 3)]
    body += f'<section class="sec"><div class="wrap"><h2>Frequently asked questions</h2>{faqs(s["faq"])}</div></section>'
    body += '<section class="sec alt"><div class="wrap"><h2>Related services</h2><div class="grid3">' + ''.join(service_card(r, P, description=False) for r in rel) + '</div></div></section>'
    body += '</div>' + service_sidebar(P, s) + '</div>'
    body += cta(P) + loc(P)
    svc = {'@context':'https://schema.org','@type':'Service','name':s['short'],'description':s['desc'],'serviceType':s['short'],'provider':{'@id':CFG['site']+'/#clinic'},'areaServed':[{'@type':'Place','name':a} for a in CFG['areas']],'url':f"{CFG['site']}/{s['slug']}/"}
    page(s['slug'], s['title'], s['desc'], body, schema=[svc, faq_ld(s['faq'])], img='IMG/' + quote(s['short'] + '.webp', safe=''), crumbs=[('Home',''),('Services','services/'),(s['short'],s['slug']+'/')])
BIO1 = 'With over 15 years of hands-on clinical experience, Dr. Ashwini Jadhav leads M-CURE Physiotherapy & Rehab Clinic with a singular focus: providing personalized, evidence-based rehabilitation that treats the root cause of your pain, not just the symptoms.'
BIO2 = 'Over the past 15 years in clinical practice, I have had the privilege of helping thousands of patients recover from injuries, manage chronic pain, and regain their independence. My journey in physiotherapy began with a deep fascination with how the human body heals and movesâ€”and a commitment to ensuring every patient feels heard, understood, and supported throughout their recovery.'
BIO3 = 'At M-CURE Physiotherapy & Rehab Clinic, there are no cookie-cutter routines. Whether you are recovering from surgery, managing a sports injury, or dealing with everyday back and neck pain, I take the time to thoroughly assess your condition and design a customized treatment plan that fits your lifestyle and long-term health goals.'
DOC = f'<img src="{{P}}assets/doctor/dr-ashwini-consultant-physiotherapist.webp" alt="{CFG["doctor"]}, Consultant Physiotherapist at M-CURE clinic, Moshi" class="doc" loading="lazy" width="800" height="704">'
CONDS = [('Back pain & slip disc',1),('Sciatica',1),('Neck pain & cervical spondylosis',2),('Tech-neck & posture',2),('Frozen shoulder',0),('Tendon & ligament injuries',0),('Knee & hip osteoarthritis',5),('Rheumatoid arthritis',5),('Sports injuries & ACL',3),('Post-fracture stiffness',0),('Knee & hip replacement recovery',4),('Stroke rehabilitation',6),("Parkinson's disease",6),("Bell's palsy",6),('Pelvic floor & postnatal recovery',7),('Bedbound & elderly care at home',9)]
STEPS = [('Initial Consultation','We listen to your history, symptoms and goals.'),('Comprehensive Assessment','A hands-on examination to find the structure or movement pattern behind your pain.'),('Personalized Treatment Plan','Manual therapy and exercise matched to your condition and lifestyle.'),('Rehabilitation and Recovery Guidance','Progressive rehab and a home programme to keep your gains.')]
def home():
    P = ''; sv = lambda t: [x for x in S if x['short'].startswith(t)][0]
    gen = [S[1]['faq'][2], S[0]['faq'][1], S[0]['faq'][3], S[0]['faq'][9], S[9]['faq'][2], S[9]['faq'][8]]
    b = f'''<section class="hero"><div class="wrap two"><div><h1>Move Better. Recover Stronger. Live Pain-Free.</h1><p class="lead">Personalized physiotherapy and rehabilitation care in Moshi, Pimpri-Chinchwad, helping you restore mobility, manage pain and return to everyday activities.</p>
<div class="btns"><a class="btn pri" href="appointment/">Book an Appointment</a><a class="btn call" href="tel:{CFG['phone']}">Call {CFG['phone_disp']}</a><a class="lnk" href="services/">Explore Our Services</a></div></div>
<img src="assets/hero/mcure-clinic-treatment-room-wide.webp" alt="{ALT['treatment-room-wide']}" class="himg" width="1280" height="960" fetchpriority="high"></div></section>
<section class="strip"><div class="wrap"><span>Personalized Physiotherapy Care</span><span>Rehabilitation-Focused Treatment</span><span>Individualized Exercise Guidance</span><span>Clinic and Home Physiotherapy</span></div></section>
<section class="sec"><div class="wrap two"><div class="pair"><img src="assets/clinic/mcure-treatment-room-brick-wall.webp" alt="{ALT['treatment-room-brick-wall']}" loading="lazy"><img src="assets/clinic/mcure-exercise-corner-mirror.webp" alt="{ALT['exercise-corner-mirror']}" loading="lazy"></div>
<div><h2>Welcome to M-CURE Physiotherapy and Rehab Clinic</h2><p>{BIO3}</p><p>Our care is built around thorough assessment, hands-on treatment, supervised exercise and a home programme, so that progress continues between visits.</p><a class="btn pri" href="about/">Learn More About Us</a></div></div></section>
<section class="sec alt"><div class="wrap"><h2>Comprehensive Physiotherapy &amp; Rehabilitation Services</h2>{card_services(P)}</div></section>
<section class="sec"><div class="wrap"><h2>Conditions We Help Manage</h2><p>Conditions covered on our service pages.</p><div class="chips">{''.join(f'<a href="{S[k]["slug"]}/">{e(c)}</a>' for c, k in CONDS)}</div></div></section>
<section class="sec why"><div class="wrap"><h2>Why Choose M-CURE Physiotherapy and Rehab Clinic?</h2><div class="grid3">
<div class="fc"><strong>Personalized treatment.</strong> No cookie-cutter routines: each plan fits your condition, lifestyle and goals.</div>
<div class="fc"><strong>Evidence-based rehabilitation.</strong> Treatment that targets the root cause, not only the symptoms.</div>
<div class="fc"><strong>Hands-on physiotherapy.</strong> One-on-one sessions of 45 to 60 minutes that combine manual therapy and exercise.</div>
<div class="fc"><strong>Individualized exercise programs.</strong> A home exercise plan with sets, repetitions and precautions.</div>
<div class="fc"><strong>Patient-focused care.</strong> Every patient is heard, understood and supported through recovery.</div>
<div class="fc"><strong>Clinic and home options.</strong> Home-visit physiotherapy for patients who find travel difficult (areas to be confirmed).</div></div></div></section>
<section class="sec alt"><div class="wrap two"><img src="assets/doctor/dr-ashwini-consultant-physiotherapist.webp" alt="{CFG['doctor']}, {CFG['role']}" class="doc" loading="lazy" width="800" height="704"><div><h2>Meet Our Physiotherapist</h2><h3>{CFG['doctor']}</h3><p class="note">{CFG['role']} Â· {CFG['quals']}</p><p>{BIO1}</p><a class="btn pri" href="our-doctors/">Meet Our Physiotherapist</a></div></div></section>
<section class="sec"><div class="wrap"><h2>Your Journey Towards Better Movement</h2><ol class="journey">{''.join(f'<li><span class="num">{n+1}</span><h3>{t}</h3><p>{d}</p></li>' for n,(t,d) in enumerate(STEPS))}</ol></div></section>
<section class="sec alt"><div class="wrap"><h2>Explore Our Physiotherapy Clinic</h2>{gallery(P)}<p><a class="lnk" href="gallery/">View full gallery</a></p></div></section>
<section class="sec"><div class="wrap two"><div><h2>Physiotherapy Care at Your Doorstep</h2><p>For patients recovering from surgery, living with paralysis or advanced age-related frailty, travelling to a clinic can be hard. M-CURE's home-visit service is described on its own page, including post-operative recovery, stroke and neurological rehabilitation, geriatric fall prevention and bedbound care.</p><p class="note">Home visits are offered across areas listed on the service page; please call to confirm availability for your address.</p><a class="btn pri" href="home-physiotherapy/">Enquire About Home Physiotherapy</a></div><img src="assets/clinic/mcure-clinic-entrance-signage.webp" alt="{ALT['clinic-entrance-signage']}" class="himg" loading="lazy"></div></section>
<section class="sec alt"><div class="wrap"><h2>Latest from the M-CURE Blog</h2><div class="blog-list">{''.join(f'<a class="blog-card" href="blog/{e(post["slug"])}/"><h2>{e(post["title"])}</h2><p>{e(post["excerpt"])}</p><span>Read article</span></a>' for post in BLOGS[:3])}</div></div></section>
<section class="sec"><div class="wrap"><h2>Frequently Asked Questions</h2>{faqs(gen)}<p><a class="lnk" href="faqs/">All FAQs by service</a></p></div></section>
{cta(P)}{loc(P)}'''
    page('', 'Physiotherapy Clinic in Moshi, Pimpri-Chinchwad | M-CURE Physiotherapy and Rehab Clinic', 'M-CURE Physiotherapy and Rehab Clinic in Moshi, PCMC: orthopedic, back and neck pain, sports, post-surgical, neurological and home physiotherapy. Book an appointment.', b, depth=0, schema=[faq_ld(gen)])
def gallery(P):
    names = ['treatment-room-wide','treatment-room-brick-wall','treatment-room-entrance-view','exercise-corner-mirror','consultation-desk','clinic-entrance-signage']
    return '<div class="gal">' + ''.join(f'<button type="button" data-full="{P}assets/clinic/mcure-{n}.webp"><img src="{P}assets/clinic/mcure-{n}.webp" alt="{e(ALT[n])}" loading="lazy"></button>' for n in names) + '</div><dialog class="lb"><button type="button" class="lbx" aria-label="Close">Close</button><img alt=""></dialog>'
def simple(path, title, desc, h1, inner, crumbs_t, schema=(), pre=''):
    P = '../'
    body = crumb(P, [(crumbs_t, None)]) + f'<section class="sec"><div class="wrap prose"><h1>{h1}</h1>{inner}</div></section>'
    page(path, title, desc, body, schema=schema, crumbs=[('Home',''),(crumbs_t, path+'/')])
def other():
    P = '../'
    # about
    inner = f'<p>{BIO1}</p><div class="two"><div><h2>Our approach</h2><p>{BIO3}</p></div>{img("treatment-room-wide", ALT["treatment-room-wide"])}</div><h2>Meet our physiotherapist</h2><div class="two">{DOC.replace("{P}", P)}<div><h3>{CFG["doctor"]}</h3><p class="note">{CFG["role"]}</p><p>{BIO2}</p><a class="btn pri" href="{P}our-doctors/">Full profile</a></div></div><h2>Services at M-CURE</h2>{card_services(P)}'
    simple('about', 'About M-CURE Physiotherapy and Rehab Clinic | Moshi, Pimpri-Chinchwad', 'Learn about M-CURE Physiotherapy and Rehab Clinic in Moshi, PCMC: personalized, evidence-based rehabilitation led by Dr.Ashwinie P Kashid.', 'About M-CURE Physiotherapy and Rehab Clinic', inner, 'About Us')
    pm = {'@context':'https://schema.org','@type':'Person','name':CFG['doctor'],'jobTitle':CFG['role'],'worksFor':{'@id':CFG['site']+'/#clinic'},'image':CFG['site']+'/assets/doctor/dr-ashwini-consultant-physiotherapist.webp'}
    inner = f'<div class="two">{DOC.replace("{P}", P)}<div><p class="note">{CFG["role"]} Â· {CFG["quals"]} <em>(as shown on clinic signage; to be confirmed)</em></p><p>{BIO1}</p></div></div><h2>Professional profile</h2><p>{BIO2}</p><p>{BIO3}</p><h2>Experience</h2><p>15+ years of clinical practice (as stated by the clinic).</p><h2>Areas of clinical interest</h2><p>[To be confirmed by the clinic.] The clinic\'s service pages cover orthopedic, spine, sports, post-surgical, neurological, women\'s health and home physiotherapy.</p><a class="btn pri" href="{P}appointment/">Book an Appointment</a>'
    simple('our-doctors', f'{CFG["doctor"]} | Physiotherapist in Moshi | M-CURE', f'Meet {CFG["doctor"]}, Consultant Physiotherapist at M-CURE Physiotherapy and Rehab Clinic, Moshi, Pimpri-Chinchwad.', f'{CFG["doctor"]}, {CFG["role"]}', inner, 'Our Doctors', schema=[pm])
    simple('services', 'Physiotherapy Services in Moshi, PCMC | M-CURE Clinic', 'All physiotherapy and rehabilitation services at M-CURE in Moshi: orthopedic, back pain, neck pain, sports, post-surgical, arthritis, neuro, women\'s health, manual and home physiotherapy.', 'Comprehensive Physiotherapy &amp; Rehabilitation Services', card_services(P), 'Services')
    g = ''.join(f'<h2><a href="{P}{s["slug"]}/">{e(s["short"])}</a></h2>{faqs(s["faq"])}' for s in S)
    simple('faqs', 'Physiotherapy FAQs | M-CURE Clinic Moshi', 'Answers to common questions about physiotherapy, sessions, assessment, home visits and recovery at M-CURE Physiotherapy and Rehab Clinic, Moshi.', 'Frequently Asked Questions', g, 'FAQs', schema=[faq_ld([f for s in S for f in s['faq']])])
    simple('gallery', 'Clinic Gallery | M-CURE Physiotherapy Moshi', 'Photographs of the M-CURE Physiotherapy and Rehab Clinic in Moshi: treatment room, exercise area and entrance.', 'Explore Our Physiotherapy Clinic', gallery(P), 'Clinic Gallery')
    opts = ''.join(f'<option>{e(s["short"])}</option>' for s in S) + '<option>Not sure / other</option>'
    form = f'''<div class="two"><div><p><strong>{CFG['name']}</strong><br>{e(CFG['addr'])}</p><p>Phone: <a href="tel:{CFG['phone']}">{CFG['phone_disp']}</a><br><a href="https://wa.me/{CFG['wa']}">WhatsApp enquiry</a></p><p class="note">Opening hours: [to be confirmed by the clinic]</p></div>
<form id="book" novalidate><h2>Book an appointment</h2><label>Patient name<input name="name" autocomplete="name" required></label><label>Phone number<input name="phone" type="tel" inputmode="numeric" autocomplete="tel" pattern="[0-9]{{10}}" maxlength="10" placeholder="Enter 10-digit mobile number" required></label><label>Email address<input name="email" type="email" autocomplete="email" required></label><label>Service required<select name="service">{opts}</select></label><label>Message<textarea name="message" rows="4"></textarea></label>
<button class="btn pri" type="submit">Send enquiry on WhatsApp &amp; Email</button><p class="msg" role="status" aria-live="polite"></p></form></div><iframe title="M-CURE clinic location map" loading="lazy" src="https://www.google.com/maps?q={MAPQ.replace(' ','+')}&output=embed" class="map wide"></iframe>'''
    simple('contact', 'Contact M-CURE Physiotherapy Clinic Moshi | Book Appointment', 'Book a physiotherapy appointment at M-CURE, Rama Heights, Nashik-Pune Highway, Moshi, Pimpri-Chinchwad. Call, WhatsApp or send an enquiry.', 'Contact M-CURE', form, 'Contact Us')
    simple('privacy-policy', 'Privacy Policy | M-CURE Physiotherapy', 'Privacy policy of M-CURE Physiotherapy and Rehab Clinic.', 'Privacy Policy', '<p>[Placeholder: policy text to be supplied by the clinic or its legal adviser.] Enquiry details submitted through this website are used only to respond to the enquiry.</p>', 'Privacy Policy')
    simple('terms-and-conditions', 'Terms and Conditions | M-CURE Physiotherapy', 'Terms and conditions for using the M-CURE Physiotherapy and Rehab Clinic website.', 'Terms and Conditions', '<p>[Placeholder: terms to be supplied by the clinic or its legal adviser.] Information on this website is general and does not replace a clinical assessment.</p>', 'Terms and Conditions')
    clinic_landing_page()
def clinic_landing_page():
    P = '../'
    specialty_rows = [
        ('Spine & Back Pain Care', 'Slip disc (L4-L5/L5-S1), sciatica, cervical spondylosis, lower back stiffness', 'Spinal mobilization, McKenzie therapy, IFT, core stabilization', '5â€“10 sessions for acute relief'),
        ('Knee, Shoulder & Joint Rehab', 'Knee osteoarthritis, frozen shoulder, ligament sprains, plantar fasciitis', 'Ultrasound therapy, joint offloading, progressive resistance training', '8â€“15 sessions, depending on stiffness'),
        ('Post-Surgical Rehabilitation', 'Total Knee Replacement (TKR), ACL reconstruction, fracture stiffness', 'Guided range-of-motion (ROM), gait training, scar mobilization', '3â€“6 weeks structured protocol'),
        ('Womenâ€™s Health & Pelvic Floor', 'Postnatal diastasis recti, pregnancy back pain, pelvic floor weakness', 'Pelvic floor muscle training, biofeedback, core restoration', '6â€“12 sessions'),
        ('Sports Injury Physiotherapy', 'Tennis elbow, runnerâ€™s knee, rotator cuff strain, ankle sprains', 'Dry needling, kinesio taping, agility and return-to-sport drills', '4â€“8 sessions'),
        ('Neurological Physiotherapy', 'Stroke (hemiparesis) recovery, Bellâ€™s palsy, Parkinsonâ€™s balance care', 'Neuro-developmental therapy, balance and coordination retraining', 'Ongoing / milestone-based'),
        ('Ergonomic & Desk-Job Care', 'Tech-neck, upper back knots, carpal tunnel, repetitive strain (RSI)', 'Myofascial release, workstation posture correction, mobility drills', '3â€“6 sessions'),
        ('Home Visit Physiotherapy', 'Post-op elderly care, stroke mobility, severe acute back/knee pain', 'Portable electrotherapy and bedside functional mobility training', 'Custom home care plans'),
    ]
    treatment_table = '<div class="blog-table-wrap"><table class="blog-table"><thead><tr><th scope="col">Treatment specialty</th><th scope="col">Common conditions</th><th scope="col">Therapy approaches</th><th scope="col">Typical timeframe</th></tr></thead><tbody>'
    treatment_table += ''.join(
        '<tr><th scope="row">{}</th><td>{}</td><td>{}</td><td>{}</td></tr>'.format(*(e(cell) for cell in row))
        for row in specialty_rows)
    treatment_table += '</tbody></table></div><p class="note">Session counts and timeframes are general estimates. A physiotherapist can discuss an individual plan after assessment.</p>'
    reasons = [
        '15+ years of clinical experience: Dr. Ashwinie P. Kashidâ€™s experience and qualifications are listed in her profile.',
        'Root-cause biomechanical screening: Assessment may include posture, movement, muscle balance, and nerve mobility.',
        'Rehabilitation approaches: Manual therapy, exercise, and clinic modalities may be considered based on assessment.',
        'Womenâ€™s health and pelvic floor care: Contact the clinic to discuss your needs and available appointments.',
        'Clear recovery planning: The physiotherapist can explain treatment options and a home exercise plan after assessment.',
    ]
    journey = [
        ('Detailed Pain & Medical History', 'We review your symptoms, daily routine, work posture, and any X-rays or MRI reports.'),
        ('Physical & Mobility Assessment', 'We assess joint range of motion, muscle strength, nerve tension, and posture.'),
        ('Treatment Planning', 'Your physiotherapist discusses appropriate treatment options based on the assessment and your comfort.'),
        ('Guided Home Exercise Plan', 'You receive movements and guidance intended to support your care between sessions.'),
    ]
    questions = [
        ('Which is the best physiotherapy clinic in Moshi Pradhikaran for back and knee pain?', 'M-CURE Physiotherapy and Rehab Clinic in Sector 4, Moshi Pradhikaran provides spine, joint, and rehabilitation services. Contact the clinic to discuss your needs and arrange an assessment.'),
        ('How can I book an appointment with a physiotherapist near me in Moshi?', f'Call {CFG["phone_disp"]} or use the website booking form to ask about current appointment availability. The clinic is located in Moshi Pradhikaran and serves nearby areas.'),
        ('Do I need a doctorâ€™s prescription to visit a physiotherapy centre in Moshi Pradhikaran?', 'A referral is not required to request an initial assessment. Your physiotherapist can advise if medical review or imaging is appropriate for your symptoms.'),
        ('How many physiotherapy sessions are typically needed for recovery?', 'The number of sessions depends on the condition, assessment findings, and progress. Your physiotherapist can discuss an appropriate plan with you.'),
        ('Does M-CURE Physiotherapy offer home visits near Moshi Pradhikaran?', 'Home physiotherapy may be available in nearby areas. Please call to confirm coverage and appointment availability for your address.'),
        ('How long does each physiotherapy session last?', 'Session length can vary by appointment and treatment plan. Please contact the clinic to confirm current session timing.'),
        ('Can physiotherapy help with slip disc and sciatica without surgery?', 'Physiotherapy may help manage some cases of back pain and sciatica. Treatment should be based on an individual assessment; seek medical advice for severe or worsening symptoms.'),
        ('What should I wear and bring to my first physiotherapy appointment?', 'Wear comfortable clothing that allows access to the area being assessed. Bring any relevant X-rays, MRI reports, prescriptions, or discharge summaries you already have.'),
        ('Do you provide womenâ€™s health and postnatal physiotherapy in Moshi?', 'The clinicâ€™s service information includes womenâ€™s health and pelvic floor care. Contact M-CURE to discuss your needs and confirm appointment availability.'),
        ('What electrotherapy and rehabilitation equipment is available at the clinic?', 'Available equipment and treatment options depend on the clinic and your assessment. Please contact the clinic to confirm current facilities and suitability for your needs.'),
        ('Is physiotherapy painful?', 'Treatment should be discussed with your physiotherapist and adjusted to your comfort. Tell them if an exercise or technique causes sharp or worsening pain.'),
        ('What are the clinic timings and exact location of M-CURE Physiotherapy?', f'The clinic is at {CFG["addr"]}. Please call {CFG["phone_disp"]} to confirm current opening hours.'),
    ]
    inner = f'''<p>Regain pain-free movement, rebuild strength, and recover with individualized physiotherapy at M-CURE Physiotherapy and Rehab Clinic in Moshi Pradhikaran, Pimpri-Chinchwad. Led by {e(CFG['doctor'])} ({e(CFG['quals'])}), the clinic provides one-on-one rehabilitation focused on assessment and your recovery goals.</p>
<p>Conveniently located at {e(CFG['addr'])}, M-CURE serves working professionals, older adults, athletes, and families from nearby areas including Spine Road, Bhosari, and Chikhali. Contact the clinic to confirm appointment and home-visit availability.</p>
<ul><li><a href="{GOOGLE_REVIEW_URL}" target="_blank" rel="noopener noreferrer">Read patient reviews on Google</a></li><li>Call to confirm current appointment availability and home visits.</li><li>One-on-one assessment with a consultant physiotherapist.</li></ul>
<h2>Why Patients Choose M-CURE as Their Physiotherapist in Moshi Pradhikaran</h2>
<p>When searching for a physiotherapist near you, clinical assessment and personalized attention can help guide appropriate care.</p>
<ul>{''.join(f'<li>{label(reason)}</li>' for reason in reasons)}</ul>
<h2>Specialized Treatments &amp; Recovery Timelines</h2>
<p>Care may combine manual therapy and progressive exercise across the clinicâ€™s service areas. Treatment and timeframes vary by individual assessment.</p>
{treatment_table}
<h2>Meet Your Physiotherapist â€“ {e(CFG['doctor'])}</h2>
<p><strong>Qualifications:</strong> {e(CFG['quals'])} Â· <strong>Role:</strong> {e(CFG['role'])} Â· 15+ years of clinical experience (as stated by the clinic).</p>
<p>{BIO1}</p>
<blockquote><p>â€œTrue physiotherapy goes beyond switching on a machine for 15 minutes. My goal at M-CURE Physiotherapy is to identify why a joint or muscle is overloaded, relieve your immediate pain safely, and teach you the exact movements needed so the pain never comes back.â€</p><footer>â€” {e(CFG['doctor'])}</footer></blockquote>
<h2>Your 4-Step Recovery Journey</h2>
<ol>{''.join(f'<li><strong>{e(heading)}:</strong> {e(description)}</li>' for heading, description in journey)}</ol>
<h2>Consultation &amp; Session Fee Guide</h2>
<p>For current consultation, follow-up, rehabilitation package, and home-visit fees, please contact the clinic. Prices and package availability were not supplied for this page.</p>
<h2>Frequently Asked Questions</h2>{faqs([{'q': q, 'a': a} for q, a in questions])}
<h2>Book Your Appointment at M-CURE Physiotherapy</h2>
<p>To discuss physiotherapy in Moshi Pradhikaran, contact M-CURE Physiotherapy and Rehab Clinic. Please confirm current clinic hours, fees, and service availability when booking.</p>
<ul><li><strong>Clinic:</strong> {e(CFG['name'])}</li><li><strong>Lead physiotherapist:</strong> {e(CFG['doctor'])} ({e(CFG['quals'])})</li><li><strong>Address:</strong> {e(CFG['addr'])}</li><li><strong>Service areas:</strong> {e(', '.join(CFG['areas']))}</li><li><strong>Phone / WhatsApp:</strong> <a href="tel:{CFG['phone']}">{CFG['phone_disp']}</a> / <a href="https://wa.me/{CFG['wa']}">WhatsApp</a></li></ul>
<div class="btns"><a class="btn pri" href="{P}contact/#book">Book an Appointment</a><a class="btn call" href="tel:{CFG['phone']}">Call {CFG['phone_disp']}</a></div>'''
    simple(
        'physiotherapy-clinic-in-moshi-pradhikaran',
        'Best Physiotherapy Clinic in Moshi Pradhikaran | M-CURE',
        'Looking for a trusted physiotherapist in Moshi Pradhikaran? M-CURE offers spine care, joint rehabilitation, womenâ€™s health, and home visits near Spine Road.',
        f'Trusted Physiotherapy Clinic in Moshi Pradhikaran â€“ M-CURE Physiotherapy',
        inner,
        'Physiotherapy Clinic in Moshi Pradhikaran',
    )
def sitemap_entries():
    main_pages = [
        ('Home', ''),
        ('About M-CURE', 'about/'),
        ('Our Doctors', 'our-doctors/'),
        ('Services', 'services/'),
        ('Physiotherapy Blog', 'blog/'),
        ('Contact', 'contact/'),
        ('FAQs', 'faqs/'),
        ('Gallery', 'gallery/'),
        ('Privacy Policy', 'privacy-policy/'),
        ('Terms and Conditions', 'terms-and-conditions/'),
        ('Physiotherapy Clinic in Moshi Pradhikaran', 'physiotherapy-clinic-in-moshi-pradhikaran/'),
        ('Sitemap', 'sitemap/'),
    ]
    service_pages = [(s['short'], s['slug'] + '/') for s in S]
    blog_articles = [(post['title'], 'blog/' + post['slug'] + '/') for post in BLOGS]
    return main_pages, service_pages, blog_articles
def sitemap_page(main_pages, service_pages, blog_articles):
    P = '../'
    def cards(items):
        return '<div class="sitemap-grid">' + ''.join(
            f'<a class="sitemap-card" href="{P}{e(path)}"><span class="sitemap-arrow" aria-hidden="true">â€º</span><span>{e(name)}</span></a>'
            for name, path in items
        ) + '</div>'
    def group(title, items):
        return f'<section class="sitemap-group"><h2>{e(title)}</h2>{cards(items)}</section>'
    body = crumb(P, [('Sitemap', None)]) + f'''<section class="sec sitemap-page"><div class="wrap sitemap-wrap">
<h1>Sitemap</h1>
<p class="sitemap-intro">Browse all M-CURE Physiotherapy pages, services, and blog articles. For search engines, see the <a href="{P}sitemap.xml">XML sitemap</a>.</p>
{group('Main Pages', main_pages)}
{group('Physiotherapy Services', service_pages)}
{group('Blog Articles', blog_articles)}
</div></section>'''
    page(
        'sitemap',
        'Sitemap | M-CURE Physiotherapy',
        'Browse all M-CURE Physiotherapy pages, services, and blog articles in Moshi Pradhikaran.',
        body,
        crumbs=[('Home', ''), ('Sitemap', 'sitemap/')],
    )
def blog_pages():
    cards = ''.join(
        f'<a class="blog-card" href="{post["slug"]}/"><h2>{e(post["title"])}</h2>'
        f'<p>{e(post["excerpt"])}</p><span>Read article</span></a>'
        for post in BLOGS)
    simple('blog', 'Physiotherapy Blog | M-CURE Clinic Moshi', 'Physiotherapy and rehabilitation guides from M-CURE Physiotherapy and Rehab Clinic, Moshi.', 'M-CURE Physiotherapy Blog',
           '<div class="blog-list">' + cards + '</div>', 'Blog')
    for post in BLOGS:
        P = '../../'
        body = crumb(P, [('Blog', 'blog/'), (post['title'], None)])
        body += '<article class="sec"><div class="wrap prose blog-post">'
        body += f'<h1>{e(post["title"])}</h1>'
        faq_items = []
        if post.get('source_service'):
            source_slug = post['source_service'].strip('/')
            service = next(s for s in S if s['old_slug'] == source_slug)
            body += f'<p class="lead">{e(service["sub"])}</p>'
            for section in service['secs']:
                if section['h']:
                    body += f'<section class="blog-section"><h2>{e(section["h"])}</h2>{render_items(section["items"])}</section>'
                else:
                    body += ''.join(f'<p>{e(item[1])}</p>' for item in section['items'] if item[0] == 'p')
            faq_items = service['faq']
            body += f'<section class="blog-section"><h2>Frequently Asked Questions</h2>{faqs(faq_items)}</section>'
        else:
            body += ''.join(f'<p>{e(p)}</p>' for p in post['intro'])
            body += ''.join(blog_section(section) for section in post['sections'])
            faq_items = next((section['faqs'] for section in post['sections'] if section.get('faqs')), [])
        if post.get('related_links'):
            links = ''.join(f'<li><a href="{P}{e(link["path"])}">{e(link["title"])}</a></li>' for link in post['related_links'])
            body += f'<section class="blog-section related-reading"><h2>Related M-CURE Resources</h2><ul>{links}</ul></section>'
        body += '</div></article>'
        body += f'''<section class="cta"><div class="wrap"><h2>{e(post["cta_heading"])}</h2><p>{e(post["cta_paragraph"])}</p>
<div class="btns"><a class="btn pri" href="{P}appointment/">Book an Appointment</a><a class="btn ghost" href="tel:{CFG['phone']}">Call {CFG['phone_disp']}</a></div></div></section>'''
        article_schema = {
            '@context': 'https://schema.org',
            '@type': 'BlogPosting',
            'headline': post['title'],
            'description': post['meta_description'],
            'mainEntityOfPage': {'@type': 'WebPage', '@id': f'{CFG["site"]}/blog/{post["slug"]}/'},
            'author': {'@type': 'Organization', 'name': CFG['name']},
            'publisher': {'@id': CFG['site'] + '/#clinic'}
        }
        page(f'blog/{post["slug"]}', post['meta_title'], post['meta_description'], body,
             depth=2, schema=[article_schema, faq_ld(faq_items)],
             crumbs=[('Home', ''), ('Blog', 'blog/'), (post['title'], f'blog/{post["slug"]}/')])
def review():
    pat = re.compile(r'certif|licensed|dry needling|IASTM|equipment|parking|step-free|wheelchair|restroom|\d+%|studies|guarantee|permanently|surgeon-aligned|doctor-led|home-visit|portable|agility|FES|AFO|internal (pelvic|assessment)|avoid(ing)? (the need for )?surg|without (requiring )?surg|eliminat', re.I)
    o = ['# Clinical & factual review list\n', 'The service text is reproduced from the supplied PDF. These passages make claims about facilities, qualifications, equipment, outcomes or availability that the clinic (or a clinician) should confirm before publishing. Nothing was rewritten.\n']
    for s in S:
        seen = []
        texts = [i[1] for x in s['secs'] for i in x['items']] + [f['q'] + ' ' + f['a'] for f in s['faq']]
        for t in texts:
            for sent in re.split(r'(?<=[.!?])\s+', t):
                if pat.search(sent) and sent not in seen: seen.append(sent)
        o.append(f'\n## {s["short"]} (`/{s["slug"]}/`)\n' + ''.join(f'- {x[:230]}\n' for x in seen[:14]) + (f'- â€¦and {len(seen)-14} more matching sentences\n' if len(seen) > 14 else ''))
    o.append('\n## Site-wide items\n- Doctor name differs across materials: bio says "Dr. Ashwini Jadhav", desk plate "Dr. Ashwinie P Kashid", signage "Dr.Ashwinie P Kashid, BPTH, MOTPT, MIAP". Edit `CFG` in build.py.\n- Bio claims "over 15 years" and "thousands of patients": supplied by the clinic, used verbatim.\n- Primary phone number is +91 92841 33562.\n- PDF placeholders `+91-XXXXXXXXXX` were replaced with the primary number.\n- Domain in `CFG[\'site\']` is a placeholder; sitemap, canonicals and schema URLs use it.\n- Google Maps embed uses an address query (no map link was supplied).\n- Opening hours, email, privacy policy and terms are placeholders.\n- Hero and gallery use the real clinic photos. The four promotional banners (AI-generated models) are in assets/hero but unused on pages.\n')
    for post in BLOGS:
        o.append(f'\n## Blog: {post["title"]} (`/blog/{post["slug"]}/`)\n- The supplied article includes clinical and operational claims about qualifications, equipment, outcomes, session duration, service coverage and appointment availability; verify these with the clinic before publishing.\n')
    (R / 'REVIEW.md').write_text(''.join(o), encoding='utf8')
saved_htaccess = (D / '.htaccess').read_bytes() if (D / '.htaccess').is_file() else None
if D.exists(): shutil.rmtree(D)
D.mkdir(); shutil.copytree(R / 'assets', D / 'assets', dirs_exist_ok=True)
home(); other(); blog_pages()
for i, s in enumerate(S): service_page(i, s)
main_pages, service_pages, blog_articles = sitemap_entries()
sitemap_page(main_pages, service_pages, blog_articles)
urls = [path for _, path in main_pages] + [path for _, path in service_pages] + [path for _, path in blog_articles]
(D / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{CFG["site"]}/{u}</loc></url>' for u in urls) + '</urlset>')
(D / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {CFG["site"]}/sitemap.xml\n')

# Local/static-host aliases for the requested canonical URLs.
alias_targets = {
    'about-us': 'about',
    'our-physiotherapist': 'our-doctors',
    'clinic-gallery': 'gallery',
    'contact-us': 'contact',
}
for old, new in alias_targets.items():
    out = D / old
    out.mkdir(parents=True, exist_ok=True)
    (out / 'index.html').write_text(f'<!doctype html><html><head><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=/{new}/"><link rel="canonical" href="{CFG["site"]}/{new}/"><title>Redirecting</title></head><body><a href="/{new}/">Continue</a></body></html>', encoding='utf8')

for old, new in zip(OLD_SERVICE_SLUGS, NEW_SERVICE_SLUGS):
    out = D / old
    out.mkdir(parents=True, exist_ok=True)
    (out / 'index.html').write_text(
        f'<!doctype html><html><head><meta charset="utf-8">'
        f'<meta http-equiv="refresh" content="0;url=/{new}/">'
        f'<link rel="canonical" href="{CFG["site"]}/{new}/"><title>Redirecting</title>'
        f'</head><body><a href="/{new}/">Continue to the service page</a></body></html>',
        encoding='utf8')

(D / 'appointment').mkdir(parents=True, exist_ok=True)
(D / 'appointment' / 'index.html').write_text(f'<!doctype html><html><head><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=/contact/"><link rel="canonical" href="{CFG["site"]}/contact/"><title>Redirecting</title></head><body><a href="/contact/">Continue to appointment booking</a></body></html>', encoding='utf8')

if saved_htaccess is not None:
    (D / '.htaccess').write_bytes(saved_htaccess)
review(); print('built', len(urls), 'pages')
