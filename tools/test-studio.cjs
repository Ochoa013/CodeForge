/* Browserless interaction checks. Native layout/focus containment need a browser. */
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { JSDOM, VirtualConsole } = require("jsdom");
const target = path.resolve(__dirname, "..");
const source = fs.readFileSync(path.join(target, "assets/app.js"), "utf8");
let assertions = 0;
function check(value, message) {
  assert.ok(value, message);
  assertions++;
}
function equal(actual, expected, message) {
  assert.equal(actual, expected, message);
  assertions++;
}
function load(html, query = "", code = source) {
  const errors = [];
  const console = new VirtualConsole();
  console.on("jsdomError", (error) => errors.push(error));
  const dom = new JSDOM(html, {
    url: `https://ochoa013.github.io/CodeForge/contacto.html${query}`,
    runScripts: "outside-only",
    virtualConsole: console,
  });
  const { window } = dom;
  const media = new Map();
  window.matchMedia = (query) => {
    if (!media.has(query))
      media.set(query, {
        matches: false,
        listeners: [],
        addEventListener(_event, callback) {
          this.listeners.push(callback);
        },
      });
    return media.get(query);
  };
  window.HTMLElement.prototype.scrollIntoView = function () {
    this.scrolled = true;
  };
  // JSDOM does not implement native dialogs. This shim exercises our data and
  // event logic, while browser focus trapping remains a separate visual test.
  window.HTMLDialogElement.prototype.showModal = function () {
    this.setAttribute("open", "");
  };
  window.HTMLDialogElement.prototype.close = function () {
    this.removeAttribute("open");
    this.dispatchEvent(new window.Event("close"));
  };
  window.open = () => {
    throw new Error("Unexpected popup/transmission");
  };
  window.fetch = () => {
    throw new Error("Unexpected network call");
  };
  window.eval(code);
  equal(errors.length, 0, "no JSDOM script errors");
  const $ = (selector) => window.document.querySelector(selector);
  const all = (selector) =>
    Array.from(window.document.querySelectorAll(selector));
  const fire = (node, type, props = {}) => {
    const event = new window.Event(type, { bubbles: true, cancelable: true });
    Object.entries(props).forEach(([key, value]) =>
      Object.defineProperty(event, key, { value }),
    );
    node.dispatchEvent(event);
  };
  return {
    dom,
    window,
    document: window.document,
    media,
    $,
    all,
    fire,
    errors,
  };
}

const shared = `
<header><button id="menu" aria-expanded="false" aria-controls="primary">Menú</button>
<nav id="primary"><a href="index.html">Inicio</a><div class="services-nav"><a href="servicios.html">Servicios</a><button id="services-toggle" aria-expanded="false" aria-controls="subnav">Servicios</button><div id="subnav" hidden><a href="soporte.html">Soporte</a></div></div></nav></header>
<aside class="chat"><div id="chooser" hidden><button data-dismiss>Cerrar</button><a href="https://wa.me/593969048598?text=Consulta%20general">General</a></div><button id="whatsapp" hidden aria-expanded="false">WhatsApp</button></aside><span data-year>2000</span>`;

// Menu, disclosure, scroll visibility, close paths and focus restoration.
{
  const t = load(shared);
  check(t.document.documentElement.classList.contains("js"));
  equal(t.$("[data-year]").textContent, String(new Date().getFullYear()));
  check(t.$("#whatsapp").hidden);
  t.$("#menu").click();
  check(t.$("#primary").classList.contains("open"));
  equal(t.$("#menu").getAttribute("aria-expanded"), "true");
  t.$("#services-toggle").click();
  equal(t.$("#subnav").hidden, false);
  t.fire(t.document, "keydown", { key: "Escape" });
  check(t.$("#subnav").hidden);
  equal(t.document.activeElement, t.$("#services-toggle"));
  t.fire(t.document, "keydown", { key: "Escape" });
  check(!t.$("#primary").classList.contains("open"));
  equal(t.document.activeElement, t.$("#menu"));
  t.$("#menu").click();
  t.$("#services-toggle").click();
  t.fire(t.document.body, "pointerdown");
  check(!t.$("#primary").classList.contains("open"));
  check(t.$("#subnav").hidden);
  t.$("#menu").click();
  t.$("#primary a").click();
  check(!t.$("#primary").classList.contains("open"));
  t.$("#menu").click();
  t.media
    .get("(min-width: 990px)")
    .listeners.forEach((callback) => callback({ matches: true }));
  check(!t.$("#primary").classList.contains("open"));
  Object.defineProperty(t.window, "scrollY", { value: 301, writable: true });
  t.fire(t.window, "scroll");
  check(!t.$("#whatsapp").hidden);
  t.$("#menu").click();
  t.$("#services-toggle").click();
  t.$("#subnav a").focus();
  check(!t.$("#subnav").hidden);
  t.$("#whatsapp").focus();
  check(t.$("#subnav").hidden);
  check(!t.$("#primary").classList.contains("open"));
  t.$("#whatsapp").click();
  t.$("#chooser a").focus();
  check(!t.$("#chooser").hidden);
  t.$("#menu").focus();
  check(t.$("#chooser").hidden);
  t.$("#whatsapp").click();
  check(!t.$("#chooser").hidden);
  equal(t.document.activeElement, t.$("#chooser [data-dismiss]"));
  t.fire(t.document, "keydown", { key: "Escape" });
  check(t.$("#chooser").hidden);
  equal(t.document.activeElement, t.$("#whatsapp"));
  t.$("#whatsapp").click();
  t.$("#chooser [data-dismiss]").click();
  check(t.$("#chooser").hidden);
  t.$("#whatsapp").click();
  t.fire(t.document.body, "pointerdown");
  check(t.$("#chooser").hidden);
  t.window.scrollY = 0;
  t.fire(t.window, "scroll");
  check(t.$("#whatsapp").hidden);
  t.dom.window.close();
}

// Manual slide controls, wrapping, keyboard, horizontal swipe and vertical scroll.
{
  const t = load(`${shared}<section class="hero" tabindex="0">
    <article class="slide"><h1>Software</h1></article><article class="slide" hidden>Web</article><article class="slide" hidden>Soporte</article>
    <button data-prev disabled>Anterior</button><button data-next disabled>Siguiente</button>
    <button data-slide="0">1</button><button data-slide="1">2</button><button data-slide="2">3</button><span id="slide-status" aria-live="polite"></span></section>`);
  const selected = () =>
    t.all("article.slide").findIndex((slide) => !slide.hidden);
  equal(selected(), 0);
  equal(t.$("[data-next]").disabled, false);
  t.$("[data-next]").click();
  equal(selected(), 1);
  equal(t.$('[data-slide="1"]').getAttribute("aria-pressed"), "true");
  t.$("[data-prev]").click();
  equal(selected(), 0);
  t.$("[data-prev]").click();
  equal(selected(), 2);
  t.$('[data-slide="0"]').click();
  equal(selected(), 0);
  t.fire(t.$(".hero"), "keydown", { key: "ArrowRight" });
  equal(selected(), 1);
  t.fire(t.$(".hero"), "touchstart", {
    touches: [{ clientX: 200, clientY: 100 }],
  });
  t.fire(t.$(".hero"), "touchend", {
    changedTouches: [{ clientX: 80, clientY: 105 }],
  });
  equal(selected(), 2);
  t.fire(t.$(".hero"), "touchstart", {
    touches: [{ clientX: 200, clientY: 100 }],
  });
  t.fire(t.$(".hero"), "touchend", {
    changedTouches: [{ clientX: 190, clientY: 280 }],
  });
  equal(selected(), 2);
  t.fire(t.$(".hero"), "touchstart", {
    touches: [{ clientX: 200, clientY: 100 }],
  });
  t.fire(t.$(".hero"), "touchcancel");
  t.fire(t.$(".hero"), "touchend", {
    changedTouches: [{ clientX: 80, clientY: 100 }],
  });
  equal(selected(), 2);
  equal(t.$("#slide-status").textContent, "Diapositiva 3 de 3");
  t.dom.window.close();
}

const portfolio = `<input id="portfolio-search" type="search"><select id="category"><option value="all">Todos</option><option value="Restaurantes">Restaurantes</option><option value="Salud">Salud</option></select>
<button class="filter-btn" data-filter="all" aria-pressed="true">Todos</button><button class="filter-btn" data-filter="web">Web</button><button class="filter-btn" data-filter="app">Apps</button><button class="filter-btn" data-filter="system">Sistemas</button>
<span id="portfolio-count"></span><div id="portfolio-empty" hidden><button id="reset-filters">Limpiar</button></div>
<article class="portfolio-card" data-category="Restaurantes" data-filter="web" data-search="Cafetería menú">
 <div class="project-media" id="original-media"><img id="original-img" src="assets/cafe.svg" alt="Café"><button data-project="1">Ver referencia</button></div><span class="kind">Web · Referencia</span><h3>Café & Pan</h3>
 <p class="summary" id="original-summary" hidden>Una carta digital.</p><ul class="features" hidden><li>Menú QR</li><li>Contacto</li></ul>
 <div class="project-actions"><a href="https://example.com/demo" target="_blank" rel="noopener noreferrer">Demo</a><a href="https://wa.me/593969048598?text=Caf%C3%A9%20%26%20Pan">Cotizar</a><button>Decorative control excluded</button></div>
</article>
<article class="portfolio-card" data-category="Salud" data-filter="app" data-search="Aplicación clínica"><h2>Clínica</h2><button data-project="2">Ver app</button><p class="summary">Reservas móviles.</p><ul class="features"><li>Agenda</li></ul><div class="project-actions"><a href="https://wa.me/593969048598?text=App">Cotizar</a></div></article>
<article class="portfolio-card" data-category="Restaurantes" data-filter="system" data-search="Inventario"><h3>Stock</h3></article>
<dialog id="project-dialog" aria-labelledby="project-title"><button data-dismiss>Cerrar</button><h2 id="project-title"></h2><div id="project-body"></div></dialog>`;
{
  const t = load(shared + portfolio);
  const visible = () =>
    t.all(".portfolio-card").filter((card) => !card.hidden).length;
  equal(visible(), 3);
  t.$("#portfolio-search").value = "CAFETERIA";
  t.fire(t.$("#portfolio-search"), "input");
  equal(visible(), 1);
  t.$("#category").value = "Salud";
  t.fire(t.$("#category"), "change");
  equal(visible(), 0);
  check(!t.$("#portfolio-empty").hidden);
  t.$("#reset-filters").click();
  equal(visible(), 3);
  equal(t.$("#category").value, "all");
  equal(t.document.activeElement, t.$("#portfolio-search"));
  t.$('[data-filter="app"]').click();
  equal(visible(), 1);
  t.$("#category").value = "Restaurantes";
  t.fire(t.$("#category"), "change");
  equal(visible(), 0);
  t.$("#reset-filters").click();
  equal(visible(), 3);
  t.$("#portfolio-search").value = '<img onerror="alert(1)">';
  t.fire(t.$("#portfolio-search"), "input");
  equal(visible(), 0);
  equal(t.all("img").length, 1);
  t.$("#reset-filters").click();
  const opener = t.$('[data-project="1"]');
  const dialog = t.$("#project-dialog");
  dialog.getBoundingClientRect = () => ({
    left: 100,
    top: 100,
    right: 700,
    bottom: 600,
  });
  opener.click();
  check(dialog.open);
  equal(t.$("#project-title").textContent, "Café & Pan");
  equal(t.all("#project-body [id]").length, 0);
  equal(t.all("#project-body [hidden]").length, 0);
  equal(t.all("#project-body img").length, 1);
  equal(t.all("#project-body .project-media button").length, 0);
  equal(t.all("#project-body .features li").length, 2);
  equal(t.all("#project-body .project-actions a").length, 2);
  equal(t.all("#project-body .project-actions button").length, 0);
  equal(
    t.$("#project-body .project-actions a:last-child").getAttribute("href"),
    "https://wa.me/593969048598?text=Caf%C3%A9%20%26%20Pan",
  );
  t.fire(dialog, "click", { clientX: 200, clientY: 200 });
  check(dialog.open);
  t.fire(t.document, "keydown", { key: "Escape" });
  check(!dialog.open);
  equal(t.document.activeElement, opener);
  opener.click();
  t.$("#project-dialog [data-dismiss]").click();
  check(!dialog.open);
  equal(t.document.activeElement, opener);
  opener.click();
  t.fire(dialog, "click", { clientX: 10, clientY: 10 });
  check(!dialog.open);
  equal(t.document.activeElement, opener);
  t.$('[data-project="2"]').click();
  equal(t.$("#project-title").textContent, "Clínica");
  equal(t.all("#project-body img").length, 0);
  equal(t.all("#project-body .features li").length, 1);
  t.dom.window.close();
}

const contact = `<form id="cotizador-form"><input id="nombre" required><input id="negocio"><select id="servicio" required>
<option value="">Seleccionar</option><option value="software" data-message="Hola, CodeForge. Necesito software a medida.">Software</option><option value="web" data-message="Hola, CodeForge. Quiero una página web.">Página web</option><option value="licencias" data-message="Hola, CodeForge. Necesito una licencia legítima.">Office</option></select>
<select id="presupuesto"><option value="No estoy seguro">No estoy seguro</option><option value="$100 a $200">$100 a $200</option></select><textarea id="detalle"></textarea><input id="privacidad" type="checkbox" required><button id="prepare-quote" disabled>Preparar</button></form>
<span id="form-status" aria-live="polite"></span><section id="quote-result" hidden><pre id="quote-preview"></pre><a id="quote-link">Continuar</a></section>`;
{
  const t = load(shared + contact, "?servicio=starter");
  equal(t.$("#servicio").value, "web");
  equal(t.$("#prepare-quote").disabled, false);
  t.$("#nombre").value = "   ";
  t.fire(t.$("#cotizador-form"), "submit");
  check(t.$("#quote-result").hidden);
  check(!t.$("#nombre").checkValidity());
  t.$("#nombre").value = " María & José ";
  t.fire(t.$("#nombre"), "input");
  t.fire(t.$("#cotizador-form"), "submit");
  check(t.$("#quote-result").hidden);
  check(!t.$("#privacidad").checkValidity());
  t.$("#privacidad").checked = true;
  t.$("#negocio").value = "Café <script>alert(1)</script>";
  t.$("#detalle").value = "Línea 1\nLínea 2";
  t.$("#presupuesto").value = "$100 a $200";
  t.fire(t.$("#cotizador-form"), "submit");
  check(!t.$("#quote-result").hidden);
  equal(t.all("#quote-preview script").length, 0);
  const message = new URL(t.$("#quote-link").href).searchParams.get("text");
  check(message.startsWith("Hola, CodeForge. Quiero una página web."));
  check(message.includes("Nombre: María & José"));
  check(message.includes("Café <script>alert(1)</script>"));
  check(message.includes("Línea 1\nLínea 2"));
  check(message.includes("$100 a $200"));
  equal(new URL(t.$("#quote-link").href).pathname, "/593969048598");
  equal(t.$("#quote-link").target, "_blank");
  equal(t.document.activeElement, t.$("#quote-link"));
  t.fire(t.$("#detalle"), "input");
  check(t.$("#quote-result").hidden);
  check(!t.$("#quote-link").hasAttribute("href"));
  equal(t.$("#form-status").textContent, "");
  t.dom.window.close();
  for (const [query, expected] of [
    ["escritorio", "software"],
    ["empresarial", "software"],
    ["office365", "licencias"],
    ["software", "software"],
    ["unknown", ""],
  ]) {
    const q = load(contact, "?servicio=" + encodeURIComponent(query));
    equal(q.$("#servicio").value, expected);
    q.dom.window.close();
  }
}

// Integration uses final generated HTML and its actual app.js, without loading
// external resources or navigating a browser. Static destinations must survive.
let integrationPages = 0;
const indexPath = path.join(target, "index.html");
if (
  fs.existsSync(indexPath) &&
  fs.readFileSync(indexPath, "utf8").includes('id="services-toggle"')
) {
  const actualSource = fs.readFileSync(
    path.join(target, "assets/app.js"),
    "utf8",
  );
  for (const file of fs
    .readdirSync(target)
    .filter((name) => name.endsWith(".html"))) {
    const html = fs.readFileSync(path.join(target, file), "utf8");
    const before = new JSDOM(html).window.document;
    const hrefs = Array.from(
      before.querySelectorAll('a[href*="wa.me/"]'),
      (anchor) => anchor.getAttribute("href"),
    );
    const t = load(html, "", actualSource);
    check(
      t.$("#menu") &&
        t.$("#primary") &&
        t.$("#services-toggle") &&
        t.$("#chooser"),
      `${file} shared controls`,
    );
    assert.deepEqual(
      t.all('a[href*="wa.me/"]').map((anchor) => anchor.getAttribute("href")),
      hrefs,
    );
    assertions++;
    t.$("#menu").click();
    check(t.$("#primary").classList.contains("open"), file + " menu");
    t.fire(t.document, "keydown", { key: "Escape" });
    check(!t.$("#primary").classList.contains("open"), file + " Escape");
    if (file === "index.html") {
      equal(t.all("article.slide").length, 3);
      t.$("[data-next]").click();
      equal(
        t.all("article.slide").findIndex((slide) => !slide.hidden),
        1,
      );
    }
    if (file === "proyectos.html") {
      for (const filterButton of t.all(".filter-btn")) {
        filterButton.click();
        const expected = t
          .all(".portfolio-card")
          .filter(
            (card) =>
              filterButton.dataset.filter === "all" ||
              card.dataset.filter === filterButton.dataset.filter,
          ).length;
        equal(
          t.all(".portfolio-card").filter((card) => !card.hidden).length,
          expected,
          "real type filter: " + filterButton.dataset.filter,
        );
      }
      t.$('.filter-btn[data-filter="all"]').click();
      for (const option of t.all("#category option")) {
        t.$("#category").value = option.value;
        t.fire(t.$("#category"), "change");
        const expected = t
          .all(".portfolio-card")
          .filter(
            (card) =>
              option.value === "all" || card.dataset.category === option.value,
          ).length;
        equal(
          t.all(".portfolio-card").filter((card) => !card.hidden).length,
          expected,
          "real sector filter: " + option.value,
        );
      }
      t.$("#category").value = "all";
      t.fire(t.$("#category"), "change");
      for (const button of t.all(".portfolio-card [data-project]")) {
        const card = button.closest(".portfolio-card");
        button.click();
        check(t.$("#project-dialog").open);
        equal(
          t.$("#project-title").textContent,
          card.querySelector("h2,h3").textContent.trim(),
        );
        equal(t.all("#project-body [id]").length, 0);
        equal(t.all("#project-body .project-actions button").length, 0);
        t.$("#project-dialog [data-dismiss]").click();
        check(!t.$("#project-dialog").open);
        equal(t.document.activeElement, button);
      }
    }
    if (file === "contacto.html") {
      equal(t.$("#prepare-quote").disabled, false);
      check(
        t
          .all("#servicio option")
          .filter((option) => option.value)
          .every((option) => option.dataset.message),
        "every service has its prepared message",
      );
      check(t.$("#privacidad").required, "privacy consent required");
      t.$("#nombre").value = "Verificación local";
      t.fire(t.$("#cotizador-form"), "submit");
      check(
        t.$("#quote-result").hidden,
        "actual form blocks unchecked consent",
      );
      t.$("#privacidad").checked = true;
      const messages = new Set();
      for (const option of t
        .all("#servicio option")
        .filter((option) => option.value)) {
        t.$("#servicio").value = option.value;
        t.fire(t.$("#servicio"), "change");
        t.fire(t.$("#cotizador-form"), "submit");
        check(
          !t.$("#quote-result").hidden,
          "actual preview prepared for " + option.value,
        );
        const url = new URL(t.$("#quote-link").href);
        equal(url.pathname, "/593969048598");
        check(url.searchParams.get("text").startsWith(option.dataset.message));
        messages.add(option.dataset.message);
        const preselected = load(
          html,
          "?servicio=" + encodeURIComponent(option.value),
          actualSource,
        );
        equal(
          preselected.$("#servicio").value,
          option.value,
          "actual query preselection",
        );
        preselected.dom.window.close();
      }
      equal(
        messages.size,
        t.all("#servicio option").filter((option) => option.value).length,
        "each actual service uses a distinct message",
      );
      const legacy = load(html, "?servicio=office365", actualSource);
      equal(legacy.$("#servicio").value, "licencias");
      legacy.dom.window.close();
    }
    equal(t.errors.length, 0, file + " no script errors");
    integrationPages++;
    t.dom.window.close();
  }
} else
  throw new Error(
    "Generated pages unavailable. Run python tools/build_site.py first.",
  );
console.log(
  `PASS: ${assertions} browserless assertions; ${integrationPages} generated pages integrated. Native rendering and browser dialog focus trapping are outside this test.`,
);
