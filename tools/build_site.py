"""Genera las ocho páginas independientes, sus metadatos y el sitemap."""
from components import *

PROJECTS=json.loads((ROOT/'tools/portfolio.json').read_text(encoding='utf-8'))
SERVICES=[
    ('software','Software a medida','desarrollo.html#software','software','Código de una aplicación en una pantalla de desarrollo',
     'Controla inventarios, ventas y reportes desde un sistema adaptado a los procesos de tu negocio.',
     ['Sistemas administrativos y de gestión empresarial','Automatización de tareas y conexión entre aplicaciones','Aplicaciones web y de escritorio con acceso por usuario'],'Cotizar un sistema'),
    ('web','Desarrollo web','desarrollo.html#web-pricing','web','Laptop y monitor con un diseño web en revisión',
     'Presenta tu negocio, organiza un catálogo o recibe pedidos con una página que tus clientes puedan usar desde el celular.',
     ['Sitios corporativos, institucionales y para emprendimientos','Tiendas virtuales, catálogos, menús QR y páginas de restaurantes','Portafolios profesionales y páginas de campaña (landing pages)'],'Cotizar mi página web'),
    ('movil','Aplicaciones móviles','desarrollo.html#movil','apps','Aplicaciones instaladas en un teléfono inteligente',
     'Facilita las reservas, los pedidos o el trabajo en campo con una aplicación para tus clientes o tu equipo.',
     ['Aplicaciones comerciales y personalizadas para Android','Desarrollo para iOS según el alcance del proyecto','Soluciones multiplataforma, formularios y consultas'],'Consultar por una app'),
    ('mantenimiento','Mantenimiento de computadoras','soporte.html','maintenance','Conexión de componentes en el interior de una laptop',
     'Revisamos PCs y laptops en Latacunga. Si tu equipo se calienta, se apaga o tarda en iniciar, identificamos la causa antes de intervenir.',
     ['Mantenimiento preventivo y correctivo según diagnóstico','Limpieza interna y externa, revisión de temperatura y rendimiento','Mantenimiento por $15 según el alcance, con garantía acordada'],'Coordinar mantenimiento'),
    ('licencias','Licencias de Microsoft Office','licencias.html','office','Persona trabajando con una hoja de cálculo en una laptop',
     'Elige una licencia que cubra tus necesidades de estudio o trabajo. Instalamos y comprobamos las herramientas que vas a usar.',
     ['Orientación sobre Office y Microsoft 365','Configuración y activación con licencias legítimas','Actualizaciones, reinstalación y asistencia para Windows'],'Consultar por Office')
]
def slide(index,photo,where,heading,description,primary,secondary):
    tag='h1' if index==0 else 'h2'
    media=pic(photo,'',index==0)
    if index==0: media=f'<picture><source media="(max-width: 680px)" srcset="assets/studio/portada-small.webp">{media}</picture>'
    return f'''<article class="slide s{index}" aria-label="{index+1} de 3" {'hidden' if index else ''}>{media}
    <div class="wrap"><div class="slide-copy"><p class="location">{icon('pin') if not index else ''}{where}</p>
    <{tag}>{heading}<span class="period">.</span></{tag}>
    <p class="lede">{description}</p><div class="actions">{primary}{secondary}</div></div></div></article>'''

def hero():
    slides=[
        slide(0,'portada','Latacunga, Ecuador','Software a medida<br>y soporte informático',
              'Desarrollamos sistemas, páginas web y aplicaciones móviles para negocios en Ecuador. También damos soporte a computadoras en Latacunga.',
              link('contacto.html','Solicitar cotización','btn'),link('#servicios','Ver servicios','btn glass','down')),
        slide(1,'code-wide','Desarrollo web','Páginas web para<br>tu negocio','Desde una página de servicios hasta una tienda con catálogo. El plan Emprende Inicial incluye hasta cinco secciones por $99.',
              link('desarrollo.html#web-pricing','Comparar planes','btn'),link('proyectos.html','Ver portafolio','btn glass','out')),
        slide(2,'repair-wide','Servicio técnico en Latacunga','Mantenimiento<br>de computadoras','Mantenimiento por $15 según el alcance del servicio. Revisamos tu PC o laptop y acordamos contigo el trabajo y su garantía.',
              wa('mantenimiento','Agendar revisión'),link('soporte.html','Qué incluye','btn glass'))
    ]
    tabs=''.join(f'<button type="button" data-slide="{i}" aria-label="Mostrar {title}" aria-pressed="{str(i==0).lower()}"><span></span></button>' for i,title in enumerate(['presentación','desarrollo web','mantenimiento']))
    return f'''<section class="hero" aria-label="Servicios destacados">{''.join(slides)}
    <div class="wrap slide-controls"><div class="slide-list">{tabs}</div>
    <div class="arrows">{button("prev","Anterior","data-prev")}{button("next","Siguiente","data-next")}</div></div>
    <span class="sr" aria-live="polite" id="slide-status"></span></section>'''

def service_overview():
    dev=''.join(f'''<article class="offering"><a href="{url}"><div class="crop">{pic(photo,alt)}</div>
    <h3>{title}{icon('out')}</h3></a><p>{desc}</p></article>''' for k,title,url,photo,alt,desc,_,_ in SERVICES[:3])
    more=''.join(f'<a class="compact" href="{url}">{pic(photo,alt)}<div><h3>{title}</h3><p>{note}</p></div>{icon("out")}</a>' for (_,title,url,photo,alt,*rest),note in zip(SERVICES[3:],['$15 según el alcance · Atención en Latacunga','Asesoría, instalación y activación legítima']))
    return f'''<section class="wrap pad overview" id="servicios"><div class="section-head"><h2>Nuestros servicios</h2>{link('servicios.html','Todos los servicios')}</div>
    <div class="offerings">{dev}</div><div class="compact-row">{more}</div></section>'''

def about():
    return f'''<section class="pale" id="nosotros"><div class="wrap pad about">{pic('coworking','Revisión de un proyecto en una mesa de trabajo')}<div>
    <h2>¿Por qué elegir CodeForge?</h2>
    <p>Trabajamos desde Latacunga con personas, emprendimientos, empresas e instituciones de Ecuador. Nos cuentas cómo trabajas hoy y qué te gustaría cambiar.</p>
    <dl class="benefits"><dt>Atención directa</dt><dd>Hablas con quien revisa tu equipo o desarrolla tu proyecto. Durante el trabajo puedes consultar avances y resolver dudas.</dd>
    <dt>Una propuesta ajustada a tu presupuesto</dt><dd>Separamos lo imprescindible de lo que puede esperar. Conoces el precio, los entregables y los costos adicionales antes de decidir.</dd>
    <dt>Pruebas y garantía</dt><dd>Verificamos el resultado contigo y dejamos acordadas las condiciones de garantía y el acompañamiento posterior.</dd></dl>
    {link("contacto.html","Contactar con CodeForge")}</div></div></section>'''

def process():
    steps=[
        ('Contacto inicial','Nos cuentas qué quieres hacer, a quién va dirigido y cuándo lo necesitas.'),
        ('Análisis de necesidades','Revisamos tu forma de trabajar, las herramientas que ya usas y los principales obstáculos.'),
        ('Propuesta y cotización','Recibes el alcance, el costo, los plazos y lo que hará falta de tu parte.'),
        ('Diseño y desarrollo','Acordamos la distribución de las pantallas y construimos las funciones por etapas.'),
        ('Pruebas y validación','Probamos los recorridos principales y revisamos contigo que se cumpla lo acordado.'),
        ('Entrega del proyecto','Recibes la solución, los accesos que correspondan y una explicación para empezar a usarla.'),
        ('Acompañamiento posterior','Atendemos consultas y revisiones según el soporte y la garantía incluidos en la propuesta.')]
    return '<section class="process" id="proceso"><div class="wrap pad split"><div><h2>Cómo trabajamos</h2><p>Estas son las etapas de un proyecto de desarrollo con CodeForge.</p>'+link('contacto.html','Hablar de mi proyecto','btn white','out')+'</div><ol>'+''.join(f'<li><h3>{h}</h3><p>{p}</p></li>' for h,p in steps)+'</ol></div></section>'

def kind(p):
    return 'Plantilla de terceros' if p['demo'] else 'Diseño conceptual'
def preview(p,lazy=True):
    note='Vista oficial' if p['real_preview'] else 'Vista ilustrativa' if p['demo'] else 'Interfaz conceptual'
    return f'''<div class="project-media"><img src="{esc(p["image"])}" alt="{note} de {esc(p["title"])}" width="{p['image_width']}" height="{p['image_height']}" {'loading="lazy"' if lazy else ''} decoding="async"></div>'''
def showcase():
    cards=[]
    for n in (2,8,15):
        p=next(r for r in PROJECTS if r['id']==n)
        cards.append(f'''<a href="proyectos.html#modelo-{n}">{preview(p)}<span class="kind">{kind(p)}</span><h3>{p['title']}{icon('out')}</h3><p>{p['category']}</p>{f'<small class="credit">Vista de {esc(p["credit"])}</small>' if p['real_preview'] else ''}</a>''')
    return f'''<section class="wrap pad"><div class="section-head"><div><h2>Portafolio de referencia</h2><p>Explora plantillas de terceros y propuestas conceptuales para tu proyecto.</p></div>{link('proyectos.html','Ver portafolio')}</div><div class="showcase">{''.join(cards)}</div></section>'''
def home():
    return hero()+service_overview()+about()+showcase()+process()+faq([
        ('¿Cuánto cuesta crear una página web?','El plan Emprende Inicial cuesta $99 e incluye una página con hasta cinco secciones. Los sitios de varias páginas parten de $149 y los catálogos, de $219. El dominio y el alojamiento se cotizan aparte. <a href="desarrollo.html#web-pricing">Comparar los planes web</a>.'),
        ('¿Puedo contratar el desarrollo desde otra ciudad?','Sí. Podemos coordinar los proyectos de software, páginas web y aplicaciones de forma remota en Ecuador, según disponibilidad. Para el mantenimiento de equipos, coordinamos la atención en Latacunga.'),
        ('¿Qué incluye el mantenimiento de $15?','El alcance depende del estado del equipo. Confirmamos qué limpieza, revisión u optimización necesita antes de empezar. Los repuestos y respaldos se cotizan por separado. <a href="soporte.html">Consultar el servicio técnico</a>.'),
        ('¿Cuánto tiempo lleva desarrollar un sistema?','Depende de los procesos que cubrirá, las integraciones y los usuarios. Con esa información te proponemos etapas y fechas de entrega.'),
        ('¿El servicio tiene garantía?','Sí. Antes de empezar acordamos qué cubre la garantía del trabajo y qué acompañamiento necesitarás después de la entrega.')])+closeout('Cuéntanos qué necesitas','contacto.html','Contactar con CodeForge')

def services():
    index=''.join(f'<a href="#{k}">{t}{icon("down")}</a>' for k,t in [('software','Software'),('web','Web'),('movil','Apps'),('mantenimiento','Soporte PC'),('licencias','Office')])
    sections=[]
    for i,(k,t,url,photo,alt,desc,items,cta) in enumerate(SERVICES):
        sections.append(f'''<article id="{k}" class="service-row">{pic(photo,alt,i==0)}<div><h2>{t}</h2><p>{desc}</p>{checks(items)}
        <div class="actions">{wa(k,cta)}{link(url,['Ver soluciones','Ver planes web','Ver desarrollo móvil','Ver alcance','Ver tarifas'][i])}</div></div></article>''')
    return pagehero('Servicios informáticos en Ecuador','Elige el servicio que necesitas. Puedes consultar directamente por WhatsApp o revisar primero los precios y el alcance.','Servicios')+f'<div class="wrap"><nav class="jump" aria-label="Servicios de esta página">{index}</nav>{"".join(sections)}</div>'+closeout('¿Quieres comparar opciones?','contacto.html','Solicitar orientación')




def support():
    top=pagehero('Mantenimiento de computadoras en Latacunga','Diagnosticamos problemas de rendimiento, temperatura y software en PCs y laptops. Coordinamos la revisión antes de que traigas tu equipo.','Soporte técnico',wa('mantenimiento','Coordinar por WhatsApp'),'maintenance','Revisión de los conectores internos de una laptop')
    return top+f'''<section class="wrap pad split scope" id="planes"><div><h2>Mantenimiento por equipo</h2>
    <strong class="amount">$15</strong><p>Según el alcance del servicio. Te explicamos el diagnóstico y confirmamos el valor antes de realizar cualquier trabajo adicional.</p>
    <p><strong>Garantía del trabajo realizado</strong><br>Confirmamos contigo la cobertura y las condiciones antes de intervenir.</p>{wa('mantenimiento','Consultar por mi equipo','more')}</div>
    <div><h2 class="smaller">¿Qué puede incluir la revisión?</h2>
    {checks(['Diagnóstico de fallas, apagados y sobrecalentamiento','Mantenimiento preventivo y correctivo según lo acordado','Limpieza interna y externa del equipo','Optimización del sistema operativo y del inicio','Instalación y configuración de programas y controladores','Detección y eliminación de software malicioso','Actualizaciones del sistema y pruebas de rendimiento'])}
    <p class="note">Los repuestos, discos, memoria, mejoras de hardware, reinstalaciones completas y respaldos de archivos se cotizan por separado cuando se necesiten.</p></div></section>
    <section class="pale"><div class="wrap pad split"><div><h2>Antes de traer tu equipo</h2><p>Guarda una copia de tus archivos importantes. Si necesitas ayuda con el respaldo, avísanos antes de la revisión.</p></div>
    <div class="preparation"><h3>Qué traer</h3><p>La computadora y su cargador o fuente de energía. Si vas a solicitar un respaldo, trae también una unidad de almacenamiento. Si se requiere acceso para las pruebas, lo coordinamos en persona.</p>
    <h3>Qué contarnos</h3><p>Cuándo empezó la falla, si el equipo recibió un golpe, se apaga o se recalienta y si ya lo revisaron. Indica también si necesitas algún programa en particular o tienes una fecha límite.</p></div></div></section>'''+faq([
        ('¿Los $15 cubren cualquier reparación?','El valor corresponde al mantenimiento según el alcance acordado. Si encontramos una falla que requiere repuestos u otro trabajo, te consultamos el costo antes de continuar.'),
        ('¿Puedo llevar una laptop que no enciende?','Sí. Indícanos la marca, el modelo y qué ocurrió antes de que dejara de encender para coordinar una revisión.'),
        ('¿Dónde entrego mi computadora?','La atención es en Latacunga, Cotopaxi. Escríbenos para confirmar la disponibilidad y acordar el lugar de recepción.')])+closeout('¿Qué le pasa a tu computadora?','contacto.html?servicio=mantenimiento','Describir la falla')

def office():
    top=pagehero('Licencias de Microsoft Office','Te ayudamos a elegir una licencia para tus equipos, instalar las aplicaciones y comprobar la activación legítima.','Office y Windows',wa('licencias','Consultar opciones de Office'),'office','Hoja de cálculo abierta en una computadora portátil')
    rows=[('Instalación y configuración de Office',10),('Configuración de Microsoft 365',12),('Actualización o reinstalación',10),('Asistencia para Windows y controladores',12)]
    return top+f'''<section class="wrap pad split"><div><h2>¿Qué opción te conviene?</h2><p>Cuéntanos cuántas personas y equipos usarán Word, Excel o PowerPoint y si necesitas trabajar en la nube.</p>
    <dl class="benefits"><dt>Office de pago único</dt><dd>Si prefieres una versión concreta, revisamos las ediciones disponibles y la compatibilidad con tu equipo.</dd>
    <dt>Microsoft 365</dt><dd>Si prefieres una suscripción, revisamos las aplicaciones y los servicios incluidos en cada plan.</dd></dl>
    {wa('office365','Preguntar por Microsoft 365','more')}</div>
    <div class="rates"><table><caption>Tarifas de instalación y asistencia</caption><thead><tr><th scope="col">Servicio</th><th scope="col">Desde</th></tr></thead><tbody>
    {''.join(f'<tr><th scope="row">{n}</th><td>&#36;{cost}</td></tr>' for n,cost in rows)}</tbody></table>
    <p class="note">Los valores corresponden al servicio técnico. La licencia o suscripción se paga aparte según la opción elegida. Comprobamos el funcionamiento y ofrecemos asistencia después de la instalación.</p></div></section>'''+faq([
        ('¿Puedo usar una licencia que ya tengo?','Sí, si es legítima, está vigente y permite la instalación en ese equipo. Verificamos la compatibilidad antes de empezar.'),
        ('¿Se puede instalar Office en un equipo usado?','Sí, siempre que el sistema operativo y el equipo cumplan los requisitos de la versión elegida.'),
        ('¿También revisan Windows?','Podemos revisar la configuración de Windows, las actualizaciones y los controladores necesarios para tus programas y dispositivos.')])+closeout('¿Necesitas configurar un equipo?','contacto.html?servicio=licencias','Solicitar asistencia')

PLANS=[
    ('Emprende Inicial',99,'Una página informativa para empezar a recibir consultas.',['Una página con hasta 5 secciones','Diseño para celular, tablet y computador','Botón de WhatsApp y formulario o contacto básico']),
    ('Negocio en Marcha',149,'Para explicar tus servicios y mostrar tu trabajo con más detalle.',['Hasta 4 páginas adaptables','Galería, preguntas frecuentes y contacto','WhatsApp integrado']),
    ('Catálogo o Tienda Base',219,'Para organizar una vitrina de productos y recibir pedidos.',['Catálogo organizado por categorías','Fichas de productos y accesos de contacto','Estructura preparada para ampliar el catálogo'])]
def development():
    intro=pagehero('Desarrollo de software a medida','Diseñamos aplicaciones web y de escritorio, páginas comerciales y apps móviles. El punto de partida es la tarea que necesitas resolver.','Desarrollo',link('#web-pricing','Comparar planes web','btn','down'),'software','Código fuente de una aplicación en desarrollo')
    plans=''.join(f'''<article><h3>{t}</h3><p>{desc}</p><p class="rate"><span>{"Pago único" if i==0 else "Desde"}</span> &#36;{v}</p>{checks(items)}
        {wa('starter' if i==0 else f'Me interesa el plan web {t} desde {v} dólares. ¿Podemos revisar qué incluiría para mi negocio?','Cotizar '+('este plan' if i else 'Emprende Inicial'),'more')}</article>''' for i,(t,v,desc,items) in enumerate(PLANS))
    return intro+f'''<nav class="wrap jump" aria-label="Áreas de desarrollo"><a href="#software">Sistemas a medida {icon('down')}</a><a href="#web-pricing">Planes web {icon('down')}</a><a href="#movil">Aplicaciones móviles {icon('down')}</a></nav>
    <section class="wrap pad split" id="software"><div><h2>Un sistema para tu forma de trabajar</h2><p>Si registras la misma venta en varias hojas de cálculo, podemos unir el inventario, la caja y los reportes en un solo sistema.</p>{wa('software','Cotizar software a medida')}</div>
    <div class="preparation"><h3 id="escritorio">Sistemas administrativos y de escritorio</h3><p>Gestiona productos, movimientos, ventas, fichas de clientes e informes desde una aplicación para tus equipos de trabajo.</p>{wa('escritorio','Consultar por un sistema de escritorio','more')}
    <h3 id="empresarial">Aplicaciones web y automatización</h3><p>Organiza formularios, tareas y aprobaciones desde el navegador. Revisamos qué herramientas se pueden conectar y quién necesita acceso.</p>{wa('empresarial','Consultar por automatización','more')}</div></section>
    <section class="pale" id="web-pricing"><div class="wrap pad"><div class="section-head"><div><h2>Planes de desarrollo web</h2><p>Páginas para emprendimientos, empresas e instituciones de Ecuador.</p></div>{link('proyectos.html','Explorar ejemplos')}</div>
    <div class="plans">{plans}</div><p class="note">Precios referenciales en USD. Dominio, alojamiento, correo corporativo, pasarela de pago, redacción extensa, carga masiva de productos e integraciones especiales se cotizan por separado.</p></div></section>
    <section class="wrap pad about" id="movil">{pic('apps','Pantalla de un celular con aplicaciones instaladas')}<div><h2>Aplicaciones móviles</h2><p>Una app puede permitir que tus clientes reserven una cita o que tu equipo registre pedidos y consulte información desde el celular.</p>
    {checks(['Prototipo de las pantallas y revisión del recorrido del usuario','Desarrollo para Android, iOS según el alcance y opciones multiplataforma','Pruebas de las funciones comerciales o internas acordadas'])}{wa('movil','Cotizar una aplicación móvil')}</div></section>'''+closeout('¿Tienes un proyecto en mente?','contacto.html?servicio=software','Solicitar una cotización')




def project(p,i):
    n,t,sector=p['id'],esc(p['title']),esc(p['category'])
    typ='app' if n in (15,16) else 'system' if n in (8,17) else 'web'
    media=preview(p,i>2)
    credit='Ilustración propia' if p['demo'] else ''
    if p['real_preview']:
        credit=f'<a href="{esc(p["source"])}" {EXTERNAL}>{esc(p["credit"])}</a>'
        if n==11: credit+=' · Vista de la versión Pro'
    note='Vista del autor' if p['real_preview'] else 'Ilustración' if p['demo'] else ''
    demo=f'<a class="more" href="{esc(p["demo"])}" {EXTERNAL}>Ver demo {icon("out")}</a>' if p['demo'] else ''
    request='Me interesa la referencia '+p['title']+' para mi negocio. ¿Podrían cotizar una solución con características similares?'
    return f'''<article class="portfolio-card" id="modelo-{n}" data-category="{sector}" data-filter="{typ}" data-search="{sector} {t} {'catálogo digital' if n in (4,5,6,7,10,14) else ''}">
    <div class="thumb">{media}<button data-project="{n}" type="button" aria-label="Ampliar {t}">{icon("plus")}</button></div>
    <span class="kind">{kind(p)}{' · '+note if note else ''}</span>
    <h2>{t}</h2><p class="sector">{sector}</p><p class="summary">{esc(p["description"])}</p>
    <ul class="features">{''.join('<li>'+esc(x)+'</li>' for x in p['features'])}</ul>
    <div class="project-actions">{demo}{wa(request,'Cotizar similar','more')}</div><small class="credit">{credit}</small></article>'''

def portfolio():
    top=pagehero('Portafolio de referencia','Explora plantillas de otros autores y conceptos de aplicaciones. Son ejemplos para definir tu proyecto, sin atribuirnos trabajos de terceros.','Portafolio')
    options=''.join(f'<option>{esc(c)}</option>' for c in sorted({p['category'] for p in PROJECTS}))
    filters=''.join(f'<button type="button" class="filter-btn" data-filter="{k}" aria-pressed="{str(k=="all").lower()}">{t}</button>' for k,t in [('all','Todo'),('web','Páginas web'),('app','Apps móviles'),('system','Sistemas')])
    order=[2,8,15,11,6,12,9,7,3,5,14,16,13,10,17,1,4]
    cards=''.join(project(next(p for p in PROJECTS if p['id']==n),i) for i,n in enumerate(order))
    return top+f'''<section class="wrap catalog" aria-label="Catálogo de diseños"><div class="tools">
    <div role="group" class="filters" aria-label="Tipo de proyecto">{filters}</div>
    <label class="sr" for="category">Sector</label><select id="category"><option value="all">Todos los sectores</option>{options}</select>
    <label class="search" for="portfolio-search">{icon("search")}<span class="sr">Buscar por nombre o función</span><input type="search" id="portfolio-search" placeholder="Buscar referencia"></label></div>
    <p id="portfolio-count" role="status">17 referencias</p>
    <div class="projects">{cards}</div>
    <div id="portfolio-empty" hidden><h2>No hay coincidencias</h2><p>Prueba con otro nombre o cambia de sector.</p><button type="button" id="reset-filters" class="btn">Quitar filtros</button></div>
    <p class="note">Las demos se abren en la web de cada proveedor. Las vistas ilustrativas pueden diferir del diseño original. Antes de usar una plantilla, revisamos la licencia y los requisitos del proyecto.</p>
    </section><dialog id="project-dialog" aria-labelledby="project-title"><div class="dialog-top"><h2 id="project-title">Referencia</h2>{button('close','Cerrar detalle','data-dismiss')}</div><div id="project-body"></div></dialog>'''+closeout('¿Quieres adaptar una referencia?','contacto.html','Contar mi idea')

def contact():
    choices=[('general','Quiero orientación'),('software','Software a medida'),('web','Web, catálogo o tienda'),('starter','Plan Emprende Inicial'),('movil','Aplicación móvil'),('escritorio','Aplicación de escritorio'),('empresarial','Automatización'),('licencias','Licencias de Office'),('mantenimiento','Mantenimiento de PC')]
    options=''.join(f'<option value="{key}" data-message="Hola, CodeForge. {esc(MESSAGES[key])}">{title}</option>' for key,title in choices)
    return f'''<div class="wrap contact pad"><section><h1>Solicitar una cotización</h1>
    <p>Cuéntanos qué quieres desarrollar o qué sucede con tu equipo. Revisa el mensaje y envíalo por WhatsApp cuando estés listo.</p>
    <address>{icon("pin")}Latacunga, Cotopaxi, Ecuador<a class="tel" href="{PHONE}">{icon("call")}{NATIONAL}</a></address>
    {wa('general','Escribir directamente','more')}
    <p class="note">Atención técnica en Latacunga y proyectos de desarrollo en todo Ecuador, según disponibilidad.</p></section>
    <section class="form-section" aria-label="Formulario de cotización"><form id="cotizador-form">
    <div class="field"><label for="servicio">¿Qué servicio necesitas?</label><select id="servicio" required>{options}</select></div>
    <div class="field"><label for="nombre">Tu nombre <span>(obligatorio)</span></label><input required id="nombre" autocomplete="name" maxlength="80"></div>
    <div class="field"><label for="negocio">Negocio o proyecto <span>(opcional)</span></label><input id="negocio" autocomplete="organization" maxlength="100"></div>
    <div class="field"><label for="presupuesto">Presupuesto estimado</label><select id="presupuesto"><option>Por definir</option><option>Menos de $100</option><option>$100 a $200</option><option>$200 a $500</option><option>Más de $500</option></select></div>
    <div class="field"><label for="detalle">Detalles de tu consulta <span>(opcional)</span></label><textarea rows="4" id="detalle" maxlength="1000" placeholder="Describe el trabajo, tu ciudad y la fecha que tienes en mente."></textarea></div>
    <label class="consent" for="privacidad"><input type="checkbox" required id="privacidad"><span>He leído la <a href="privacidad.html" {EXTERNAL}>información de privacidad</a> y quiero preparar mi consulta para WhatsApp.</span></label>
    <button type="submit" id="prepare-quote" class="btn" disabled>Revisar mensaje {icon("arrow")}</button>
    <p role="status" id="form-status"></p></form>
    <noscript><p>La vista previa requiere JavaScript. También puedes usar el enlace directo a WhatsApp.</p></noscript>
    <section hidden id="quote-result"><h2>Tu consulta</h2><pre id="quote-preview"></pre>
    <p>El envío se confirma en WhatsApp. Para modificar el texto, edita los campos de arriba.</p>
    <a class="btn" id="quote-link" href="{waurl('general')}" {EXTERNAL}>{icon('wa')}Abrir WhatsApp</a></section></section></div>'''

def privacy():
    topics=[
      ('datos','Datos de contacto','Usamos los datos que nos facilitas para responder consultas, preparar propuestas y coordinar servicios. El formulario admite tu nombre, negocio o proyecto, servicio de interés, presupuesto estimado y detalles de la solicitud. Evita incluir contraseñas o información sensible.'),
      ('uso-whatsapp','Uso de WhatsApp','La vista previa se prepara en tu navegador. CodeForge no guarda el formulario en un servidor propio. Cuando abres WhatsApp, el texto pasa a ese servicio mediante un enlace y tú confirmas el envío. Consulta la <a href="https://www.whatsapp.com/legal/privacy-policy" '+EXTERNAL+'>política de privacidad de WhatsApp</a>. El sitio no incorpora herramientas publicitarias ni analítica propia.'),
      ('condiciones','Propuestas y condiciones','Antes de contratar revisamos el alcance, los tiempos, el presupuesto y la disponibilidad. Los precios se expresan en dólares estadounidenses. Las condiciones de garantía y acompañamiento se acuerdan para cada trabajo. Salvo acuerdo expreso, se cotizan por separado los repuestos, licencias, dominio, alojamiento, correo corporativo, pasarela de pago, redacción extensa, carga masiva de productos e integraciones especiales.'),
      ('respaldo','Respaldo de información','Antes del servicio técnico guarda una copia de tus archivos importantes. Si necesitas un respaldo, comunícalo antes de cualquier intervención para incluirlo en la cotización.'),
      ('referencias','Referencias y demostraciones','Las plantillas y demos externas pertenecen a sus autores y conservan sus respectivas licencias. Las imágenes ilustran los servicios y las propuestas de diseño. Su presencia no implica una relación comercial con las personas, las empresas o las marcas que aparecen en ellas.'),
      ('consultas','Consultas sobre tus datos',f'Para consultas sobre el uso de tu información, comunícate con CodeForge en Latacunga por WhatsApp al <a href="{waurl("privacidad")}" {EXTERNAL}>{NATIONAL}</a>.')]
    nav=''.join(f'<a href="#{section}">{title}</a>' for section,title,_ in topics)
    copy=''.join(f'<section id="{section}"><h2>{t}</h2><p>{d}</p></section>' for section,t,d in topics)
    return pagehero('Privacidad y condiciones','Información sobre las consultas, las propuestas de trabajo y el servicio técnico.','Privacidad')+f'<div class="wrap pad legal"><nav aria-label="Contenido de esta página">{nav}</nav><article>{copy}</article></div>'

PAGES={
'index':('Software a medida y soporte en Ecuador | CodeForge','Desarrollo de software, páginas web y aplicaciones móviles en Ecuador. Mantenimiento de computadoras y asistencia informática en Latacunga, Cotopaxi.',home),
'servicios':('Servicios informáticos en Cotopaxi y Ecuador | CodeForge','Compara soluciones de software, desarrollo web y móvil, licencias de Microsoft Office y soporte técnico en Latacunga. Cotiza por WhatsApp.',services),
'desarrollo':('Desarrollo web, software y apps en Ecuador | CodeForge','Desarrollo de software a medida y aplicaciones móviles en Ecuador. Planes web desde $99, tiendas, sistemas administrativos e inventarios.',development),
'soporte':('Mantenimiento de computadoras en Latacunga | CodeForge','Mantenimiento de PCs y laptops en Latacunga por $15 según el alcance. Diagnóstico, limpieza, optimización y garantía según lo acordado.',support),
'licencias':('Microsoft Office y licencias en Latacunga | CodeForge','Asesoría para elegir licencias legítimas de Microsoft Office, instalación, activación y configuración de Microsoft 365 y Windows en Cotopaxi.',office),
'proyectos':('Portafolio de páginas web y aplicaciones | CodeForge','Explora demos externas y conceptos de tiendas, restaurantes, sistemas administrativos y apps. Elige una referencia para tu proyecto en Ecuador.',portfolio),
'contacto':('Contacto y cotizaciones en Ecuador | CodeForge','Contacta a CodeForge al 0969048598. Solicita una cotización para tu página web, aplicación, sistema o mantenimiento de computadoras en Latacunga.',contact),
'privacidad':('Privacidad y condiciones de servicio | CodeForge','Conoce cómo se prepara tu consulta por WhatsApp, el uso de los datos de contacto y las condiciones de soporte técnico y desarrollo en CodeForge.',privacy)}
def build():
    urls=[]
    for slug,(title,description,render) in PAGES.items():
        content=layout(slug,title,description,render()).replace('&#36;','$')
        (ROOT/(slug+'.html')).write_text(content,encoding='utf-8')
        urls.append('<url><loc>'+BASE+('' if slug=='index' else slug+'.html')+'</loc></url>')
    (ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+'\n'.join(urls)+'\n</urlset>\n',encoding='utf-8')
    (ROOT/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+BASE+'sitemap.xml\n',encoding='utf-8')
    print('Generadas',len(urls),'páginas y',len(PROJECTS),'referencias.')
if __name__=='__main__':
    build()

