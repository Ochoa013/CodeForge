
const BRAND = "CodeForge";
const PHONE = "593969048598";
const WA = {
  general: "https://wa.me/593969048598?text=Hola%2C%20CodeForge.%20Vi%20su%20p%C3%A1gina%20web%20y%20quisiera%20informaci%C3%B3n%20sobre%20sus%20servicios%20tecnol%C3%B3gicos.%20%C2%BFMe%20pueden%20ayudar%3F",
  mantenimiento: "https://wa.me/593969048598?text=Hola%2C%20CodeForge.%20Me%20interesa%20mantenimiento%20de%20computadoras.%20Mi%20equipo%20presenta%20el%20siguiente%20problema%3A",
  licencias: "https://wa.me/593969048598?text=Hola%2C%20CodeForge.%20Me%20interesa%20Office%20y%20licencias%20leg%C3%ADtimas.%20%C2%BFQu%C3%A9%20opciones%20manejan%20y%20cu%C3%A1l%20es%20el%20precio%3F",
  web: "https://wa.me/593969048598?text=Hola%2C%20CodeForge.%20Me%20interesa%20una%20p%C3%A1gina%20web%20para%20mi%20negocio.%20Quisiera%20conocer%20el%20costo%20y%20las%20opciones%20disponibles.",
  starter: "https://wa.me/593969048598?text=Hola%2C%20CodeForge.%20Me%20interesa%20la%20p%C3%A1gina%20web%20Emprende%20Inicial.%20Quiero%20una%20cotizaci%C3%B3n%20para%20un%20negocio%20que%20reci%C3%A9n%20est%C3%A1%20empezando.",
  movil: "https://wa.me/593969048598?text=Hola%2C%20CodeForge.%20Me%20interesa%20el%20desarrollo%20de%20una%20aplicaci%C3%B3n%20m%C3%B3vil.%20Quisiera%20revisar%20alcance%2C%20tiempo%20y%20costos.",
  escritorio: "https://wa.me/593969048598?text=Hola%2C%20CodeForge.%20Me%20interesa%20una%20aplicaci%C3%B3n%20de%20escritorio%20o%20sistema%20administrativo.%20%C2%BFPodemos%20conversar%3F",
  empresarial: "https://wa.me/593969048598?text=Hola%2C%20CodeForge.%20Me%20interesa%20una%20soluci%C3%B3n%20empresarial%20para%20automatizar%20procesos.",
  office365: "https://wa.me/593969048598?text=Hola%2C%20CodeForge.%20Quisiera%20informaci%C3%B3n%20sobre%20Microsoft%20365%20y%20su%20configuraci%C3%B3n."
};

const $ = (s,el=document)=>el.querySelector(s);
const $$ = (s,el=document)=>Array.from(el.querySelectorAll(s));
const navToggle = $('.nav-toggle'); const navLinks = $('.navlinks');
if(navToggle && navLinks){
  navToggle.addEventListener('click',()=>{
    const open = navLinks.classList.toggle('open');
    navToggle.setAttribute('aria-expanded', String(open));
    navToggle.textContent = open ? 'Cerrar' : 'Menú';
  });
  navLinks.addEventListener('click',e=>{ if(e.target.closest('a')){ navLinks.classList.remove('open'); navToggle.setAttribute('aria-expanded','false'); navToggle.textContent='Menú'; } });
}
$$('[data-year]').forEach(el=>el.textContent = new Date().getFullYear());

const launch = $('#wa-launch'); const panel = $('#wa-panel');
if(launch && panel){
  const close = $('.wa-close', panel);
  function setOpen(v){ panel.hidden = !v; launch.setAttribute('aria-expanded', String(v)); }
  launch.addEventListener('click',e=>{ e.preventDefault(); setOpen(panel.hidden); });
  close?.addEventListener('click',()=>setOpen(false));
  document.addEventListener('keydown',e=>{ if(e.key==='Escape') setOpen(false); });
  document.addEventListener('pointerdown',e=>{ if(!panel.hidden && !panel.contains(e.target) && !launch.contains(e.target)) setOpen(false); });
  panel.addEventListener('click',e=>{ if(e.target.closest('a')) setOpen(false); });
}

$$('[data-wa]').forEach(el=>{
  const key = el.getAttribute('data-wa');
  const href = WA[key] || WA.general;
  el.setAttribute('href', href);
  el.setAttribute('target','_blank');
  el.setAttribute('rel','noopener noreferrer');
});
$$('[data-portfolio]').forEach(el=>{
  const template = el.getAttribute('data-template');
  const category = el.getAttribute('data-category');
  const msg = `Hola, CodeForge. Vi su portafolio y me interesa ${template} (${category}). Quisiera personalizarlo para mi negocio. ¿Me pueden enviar información sobre el precio, las funcionalidades y el tiempo de entrega?`;
  el.href = `https://wa.me/$593969048598?text=${encodeURIComponent(msg)}`;
  el.target='_blank';
  el.rel='noopener noreferrer';
});

const serviceSelect = $('#servicio');
const detail = $('#detalle');
const mapMsgs = {
  mantenimiento:'Hola, CodeForge. Necesito ayuda con mi computadora. El problema es:',
  licencias:'Hola, CodeForge. Quisiera información sobre Office y licencias legítimas. Necesito:',
  web:'Hola, CodeForge. Me interesa una página web para mi negocio. Mi idea es:',
  starter:'Hola, CodeForge. Me interesa una página para un negocio que recién está iniciando. Quisiera cotizar:',
  movil:'Hola, CodeForge. Me interesa una aplicación móvil. El proyecto consiste en:',
  escritorio:'Hola, CodeForge. Quisiera una aplicación de escritorio. Necesito:',
  empresarial:'Hola, CodeForge. Quisiera automatizar procesos de mi negocio. Necesito:'
};
const form = $('#cotizador-form');
if(form){
  form.addEventListener('submit',e=>{
    e.preventDefault();
    const name = $('#nombre')?.value.trim() || 'Cliente';
    const business = $('#negocio')?.value.trim();
    const service = serviceSelect?.value || 'general';
    const budget = $('#presupuesto')?.value || 'No especificado';
    const details = detail?.value.trim() || '';
    let base = mapMsgs[service] || 'Hola, CodeForge. Quisiera información sobre sus servicios. Mi requerimiento es:';
    const lines = [base, '', `Nombre: ${name}`];
    if(business) lines.push(`Negocio/proyecto: ${business}`);
    lines.push(`Servicio de interés: ${serviceSelect.options[serviceSelect.selectedIndex].text}`);
    lines.push(`Presupuesto estimado: ${budget}`);
    if(details) lines.push(`Detalle: ${details}`);
    const msg = lines.join('
');
    window.open(`https://wa.me/$593969048598?text=${encodeURIComponent(msg)}`, '_blank');
  });
}
const search = $('#portfolio-search'); const filters = $$('.filter-btn'); const cards = $$('.portfolio-card');
function applyPortfolio(){
  const term = (search?.value || '').toLowerCase().trim();
  const active = $('.filter-btn.active')?.dataset.filter || 'all';
  cards.forEach(card=>{
    const text = card.innerText.toLowerCase();
    const okTerm = !term || text.includes(term);
    const okFilter = active === 'all' || card.dataset.filter === active;
    card.style.display = okTerm && okFilter ? '' : 'none';
  });
}
filters.forEach(btn=>btn.addEventListener('click',()=>{filters.forEach(b=>b.classList.remove('active'));btn.classList.add('active');applyPortfolio();}));
search?.addEventListener('input', applyPortfolio);
applyPortfolio();
