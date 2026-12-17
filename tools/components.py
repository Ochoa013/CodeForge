"""Elementos compartidos del sitio estático."""
import json
from html import escape as esc
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://ochoa013.github.io/CodeForge/'
NATIONAL = '0969048598'
INTERNATIONAL = '593969048598'
PHONE = 'tel:+' + INTERNATIONAL
EXTERNAL = 'target="_blank" rel="noopener noreferrer"'
BRAND = '''<svg viewBox="0 0 50 46" class="mark" aria-hidden="true" fill="currentColor">
<path d="M12 2h35l-6 10H18l-6.5 11L18 34h11l-6 10H12L0 23Z"/>
<path d="M21 17h18l-5.8 10H15Z" opacity=".85"/><path d="M35 31h11l-7.4 13H27.5Z"/></svg>'''
def brand():
    return '<a class="brand" href="index.html" aria-label="CodeForge, inicio">'+BRAND+'CodeForge</a>'

ICONS = {
    "arrow":'<path d="M3 12h17m-7-7 7 7-7 7"/>',
    "out":'<path d="M5 19 19 5M5 5h14v14"/>',
    "down":'<path d="m6 9 6 6 6-6"/>',
    "next":'<path d="m9 5 7 7-7 7"/>',
    "prev":'<path d="m15 5-7 7 7 7"/>',
    "plus":'<path d="M12 4v16M4 12h16"/>',
    "check":'<path d="m4 12 5 5L20 6"/>',
    "pin":'<path d="M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.7"/>',
    "call":'<path d="M6 3H4a2 2 0 0 0-2 2c0 8 9 17 17 17a2 2 0 0 0 2-2v-3l-5-2-2 2c-3-1-6-4-7-7l2-2-2-5Z"/>',
    "close":'<path d="m5 5 14 14M19 5 5 19"/>',
    "menu":'<path d="M2 6h20M2 12h20M2 18h20"/>',
    "search":'<circle cx="10.5" cy="10.5" r="7.25"/><path d="m16 16 5 5"/>',
    "wa":'<path d="M21.9 11.7a9.8 9.8 0 0 1-14.47 8.61L2 21.8l1.48-5.2A9.8 9.8 0 1 1 21.9 11.7Z"/><path stroke="none" fill="currentColor" d="M8.5 6.5c-.55 0-1.05.1-1.5.7-.53.66-.87 1.46-.85 2.22.05 1.52 1.4 3.49 2.88 5 1.94 1.96 4.43 2.85 5.67 2.85 1.22 0 2.87-.85 3-2.24.04-.45.06-.8-.25-.96l-2.44-1.21c-.28-.13-.6-.19-.86.13l-1.03 1.24c-.19.22-.38.24-.7.1a8.24 8.24 0 0 1-3.5-3.04c-.2-.31-.2-.44.02-.72l.87-1.12c.12-.2.11-.45.03-.66l-.95-2.03c-.09-.2-.22-.26-.39-.26Z"/>'
}

def icon(name):
    return f'<svg class="i i-{name}" viewBox="0 0 24 24" aria-hidden="true" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round" fill="none">{ICONS[name]}</svg>'

MESSAGES = {
    'general':'Quisiera consultar por sus servicios informáticos. ¿Podrían orientarme?',
    'cotizar':'Quisiera solicitar una cotización. ¿Qué datos necesitan para empezar?',
    'software':'Quiero cotizar un sistema a medida para mi negocio. ¿Podemos revisar los procesos que necesito organizar?',
    'web':'Me interesa desarrollar una página web. ¿Me ayudan a elegir un plan y cotizarlo?',
    'movil':'Me interesa el desarrollo de una aplicación móvil. ¿Podrían ayudarme con una cotización?',
    'licencias':'Necesito asesoría sobre licencias legítimas de Microsoft Office, instalación y activación. ¿Qué opción me recomiendan?',
    'office365':'Necesito configurar Microsoft 365. ¿Me ayudan a revisar los requisitos y el costo?',
    'mantenimiento':'Me interesa el mantenimiento de computadoras de $15 en Latacunga. ¿Qué incluye en mi caso y cómo coordino la revisión?',
    'escritorio':'Quisiera cotizar una aplicación de escritorio para administrar mi negocio. ¿Podemos revisar los requisitos?',
    'empresarial':'Quiero automatizar tareas de mi empresa. ¿Podemos revisar cómo integrar los procesos?',
    'starter':'Me interesa el plan web Emprende Inicial de $99. ¿Qué información necesitan para cotizar?',
    'privacidad':'Tengo una consulta sobre el uso de mis datos personales.'
}
def waurl(key):
    return 'https://wa.me/'+INTERNATIONAL+'?text='+quote('Hola, CodeForge. '+MESSAGES.get(key,key),safe='')
def wa(key,text,style='btn'):
    return f'<a class="{style}" href="{waurl(key)}" {EXTERNAL}>{icon("wa")}{esc(text)}</a>'
def link(url,text,style='more',ic='arrow'):
    return f'<a class="{style}" href="{esc(url)}">{esc(text)}{icon(ic)}</a>'
def button(ic,label,attrs=''):
    return f'<button type="button" aria-label="{esc(label)}" {attrs}>{icon(ic)}</button>'
def pic(key,alt,priority=False):
    sizes={'office':(960,1440),'coworking':(1440,957),'portada':(1984,793),'code-wide':(2400,1044),'repair-wide':(2400,1044)}
    w,h=sizes.get(key,(1440,960))
    loading='fetchpriority="high"' if priority else 'loading="lazy"'
    return f'<img src="assets/studio/{key}.webp" alt="{esc(alt)}" width="{w}" height="{h}" {loading} decoding="async">'
def checks(items):
    return '<ul class="checks">'+''.join(f'<li>{icon("check")}<span>{esc(t)}</span></li>' for t in items)+'</ul>'

def header(slug):
    def nav(url,title,extra=''):
        active=' aria-current="page"' if slug+'.html'==url else ''
        return f'<a href="{url}"{active} {extra}>{title}</a>'
    items=[('desarrollo.html#software','Software a medida'),('desarrollo.html#web-pricing','Páginas web'),('desarrollo.html#movil','Aplicaciones móviles'),('soporte.html','Mantenimiento de computadoras'),('licencias.html','Microsoft Office y Windows')]
    menu=''.join(nav(u,t) for u,t in items)
    return f'''<a href="#contenido" class="skip">Saltar al contenido</a>
    <header class="mast" id="arriba"><div class="wrap mast-inner">
    {brand()}
    <nav aria-label="Principal" id="primary"><div class="nav-main">
    {nav('index.html','Inicio')}
    <div class="services-nav {'current' if slug in ['soporte','desarrollo','licencias'] else ''}">{nav('servicios.html','Servicios')}
    {button('down','Desplegar servicios','id="services-toggle" aria-expanded="false" aria-controls="subnav"')}
    <div id="subnav" hidden>{menu}</div></div>
    {nav('proyectos.html','Portafolio')}
    {nav('index.html#nosotros' if slug!='index' else '#nosotros','Nosotros')}
    {nav('contacto.html','Contacto')}</div>
    <a class="mobile-phone" href="{PHONE}">{icon('call')}{NATIONAL}</a></nav>
    <a class="btn head-wa" href="{waurl('cotizar')}" {EXTERNAL} aria-label="Cotizar por WhatsApp">{icon('wa')}<span><span>Cotizar por </span>WhatsApp</span></a>
    {button('menu','Abrir menú','id="menu" aria-expanded="false" aria-controls="primary"')}
    </div></header>'''

def footer(slug):
    chat=[('software','Software a medida'),('web','Páginas web'),('movil','Aplicaciones móviles'),('mantenimiento','Mantenimiento de PC'),('licencias','Office y licencias'),('general','Otra consulta')]
    return f'''<footer><div class="wrap">
    <div class="foot-grid"><div>{brand()}<p>Desarrollo de software y soporte informático desde Latacunga, Cotopaxi, Ecuador.</p></div>
    <div><h2>Servicios</h2><a href="desarrollo.html#software">Software a medida</a><a href="desarrollo.html#web-pricing">Páginas web</a><a href="desarrollo.html#movil">Aplicaciones móviles</a><a href="soporte.html">Mantenimiento de PC</a><a href="licencias.html">Microsoft Office</a></div>
    <div><h2>CodeForge</h2><a href="index.html#nosotros">Nosotros</a><a href="proyectos.html">Portafolio</a><a href="index.html#proceso">Cómo trabajamos</a><a href="index.html#preguntas">Preguntas frecuentes</a></div>
    <div><h2>Contacto</h2><a class="tel" href="{PHONE}">{icon('call')}{NATIONAL}</a>
    {wa('general','Escribir por WhatsApp','foot-chat')}<a href="contacto.html">Solicitar cotización {icon('out')}</a></div></div>
    <div class="foot-note"><span>© <span data-year>2026</span> CodeForge</span><a href="privacidad.html">Privacidad y condiciones</a></div>
    </div></footer>
    <aside class="chat" aria-label="Contacto rápido"><div id="chooser" hidden><div class="chat-head"><strong>WhatsApp · {NATIONAL}</strong>{button('close','Cerrar contacto rápido','data-dismiss')}</div>
    <p>¿Sobre qué quieres consultar?</p>{''.join(f'<a href="{waurl(k)}" {EXTERNAL}>{t}{icon("out")}</a>' for k,t in chat)}</div>
    {button('wa','Consultar por WhatsApp','id="whatsapp" aria-expanded="false" aria-controls="chooser" hidden')}</aside>'''

def faq(items):
    body=''.join(f'<details><summary>{q} {icon("plus")}</summary><p>{a}</p></details>' for q,a in items)
    return f'''<section class="wrap pad split faq" id="preguntas"><h2>Preguntas frecuentes</h2><div>{body}</div></section>'''
def closeout(title='¿Qué proyecto tienes en mente?',url='contacto.html',cta='Solicitar cotización'):
    return f'<section class="closeout"><div class="wrap"><h2>{title}</h2>{link(url,cta,"btn white","out")}</div></section>'
def pagehero(title,desc,current,action='',photo='',alt=''):
    image=pic(photo,alt,True) if photo else ''
    return f'''<section class="intro {'with-image' if image else ''}"><div class="wrap"><div>
    <nav aria-label="Ruta" class="crumbs"><a href="index.html">Inicio</a>{icon("next")}{esc(current)}</nav>
    <h1>{title}</h1><p>{desc}</p>{action}</div>{image}</div></section>'''

def layout(slug,title,desc,main):
    url=BASE+('' if slug=='index' else slug+'.html')
    data={"@context":"https://schema.org","@type":"Organization","name":"CodeForge","url":BASE,"logo":BASE+"assets/brand.svg","telephone":NATIONAL,"areaServed":"Ecuador","address":{"@type":"PostalAddress","addressLocality":"Latacunga","addressRegion":"Cotopaxi","addressCountry":"EC"}}
    if slug=='soporte':
        data['makesOffer']={"@type":"Offer","price":"15","priceCurrency":"USD","itemOffered":{"@type":"Service","name":"Mantenimiento de computadoras en Latacunga","description":"Según el alcance acordado para el equipo."}}
    return f'''<!doctype html>
    <html lang="es-EC"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{esc(title)}</title><meta name="description" content="{esc(desc)}"><link rel="canonical" href="{url}">
    <meta name="theme-color" content="#0b172a"><meta property="og:type" content="website">
    <meta property="og:locale" content="es_EC"><meta property="og:site_name" content="CodeForge">
    <meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
    <meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}assets/social.jpg">
    <meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="CodeForge · Software y soporte informático en Ecuador">
    <meta name="twitter:card" content="summary_large_image"><link rel="icon" type="image/svg+xml" href="assets/brand.svg">
    <link rel="apple-touch-icon" href="assets/touch.png">
    <link rel="preload" as="font" href="assets/fonts/inter.woff2" type="font/woff2" crossorigin>
    <link rel="preload" as="font" href="assets/fonts/sora.woff2" type="font/woff2" crossorigin>
    <link rel="stylesheet" href="assets/style.css"><script src="assets/app.js" defer></script>
    <script type="application/ld+json">{json.dumps(data,ensure_ascii=False)}</script></head>
    <body class="page-{slug}">{header(slug)}<main id="contenido" tabindex="-1">{main}</main>{footer(slug)}</body></html>'''

