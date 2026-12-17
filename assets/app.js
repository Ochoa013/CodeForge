/* CodeForge. Static links remain usable; JavaScript enhances local controls. */
(() => {
  "use strict";
  const $ = (selector, scope = document) => scope.querySelector(selector);
  const $$ = (selector, scope = document) =>
    Array.from(scope.querySelectorAll(selector));
  const normalize = (text) =>
    String(text)
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .toLocaleLowerCase("es")
      .trim();
  const reducedMotion = () =>
    window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
  document.documentElement.classList.add("js");
  $$("[data-year]").forEach((node) => {
    node.textContent = String(new Date().getFullYear());
  });

  // Navigation: the service index remains a normal link beside its disclosure.
  const menu = $("#menu");
  const primary = $("#primary");
  const serviceToggle = $("#services-toggle");
  const subnav = $("#subnav");
  const setServices = (open, restore = false) => {
    if (!serviceToggle || !subnav) return;
    subnav.hidden = !open;
    serviceToggle.setAttribute("aria-expanded", String(open));
    serviceToggle.setAttribute(
      "aria-label",
      open ? "Cerrar servicios" : "Desplegar servicios",
    );
    if (restore) serviceToggle.focus();
  };
  const setMenu = (open, restore = false) => {
    if (!menu || !primary) return;
    primary.classList.toggle("open", open);
    menu.classList.toggle("open", open);
    menu.setAttribute("aria-expanded", String(open));
    menu.setAttribute("aria-label", open ? "Cerrar menú" : "Abrir menú");
    if (!open) setServices(false);
    if (open) $("a", primary)?.focus({ preventScroll: true });
    if (restore) menu.focus();
  };
  menu?.addEventListener("click", () =>
    setMenu(menu.getAttribute("aria-expanded") !== "true"),
  );
  serviceToggle?.addEventListener("click", () =>
    setServices(serviceToggle.getAttribute("aria-expanded") !== "true"),
  );
  primary?.addEventListener("click", (event) => {
    if (event.target.closest("a")) {
      setMenu(false);
      setServices(false);
    }
  });
  document.addEventListener("pointerdown", (event) => {
    if (!primary?.contains(event.target) && !menu?.contains(event.target))
      setMenu(false);
    if (!serviceToggle?.closest(".services-nav")?.contains(event.target))
      setServices(false);
  });
  const desktop = window.matchMedia?.("(min-width: 990px)");
  desktop?.addEventListener("change", (event) => {
    if (event.matches) setMenu(false);
  });
  document.addEventListener("focusin", (event) => {
    if (!primary?.contains(event.target) && !menu?.contains(event.target))
      setMenu(false);
    if (!serviceToggle?.closest(".services-nav")?.contains(event.target))
      setServices(false);
  });

  // The quick contact control appears after the introductory content.
  const whatsapp = $("#whatsapp");
  const chooser = $("#chooser");
  const chat = whatsapp?.closest(".chat");
  const updateChat = () => {
    if (!whatsapp) return;
    const visible = window.scrollY > 300 || (chooser && !chooser.hidden);
    whatsapp.hidden = !visible;
    chat?.classList.toggle("visible", Boolean(visible));
  };
  const setChooser = (open, restore = false) => {
    if (!whatsapp || !chooser) return;
    chooser.hidden = !open;
    whatsapp.setAttribute("aria-expanded", String(open));
    if (open) $("[data-dismiss]", chooser)?.focus();
    if (restore) whatsapp.focus({ preventScroll: true });
    updateChat();
  };
  whatsapp?.addEventListener("click", () => setChooser(chooser?.hidden));
  if (chooser)
    $("[data-dismiss]", chooser)?.addEventListener("click", () =>
      setChooser(false, true),
    );
  chooser?.addEventListener("click", (event) => {
    if (event.target.closest("a")) setChooser(false);
  });
  document.addEventListener("focusin", (event) => {
    if (chooser && !chooser.hidden && !chat?.contains(event.target))
      setChooser(false);
  });
  document.addEventListener("pointerdown", (event) => {
    if (
      chooser &&
      !chooser.hidden &&
      !chooser.contains(event.target) &&
      !whatsapp?.contains(event.target)
    )
      setChooser(false);
  });
  window.addEventListener("scroll", updateChat, { passive: true });
  updateChat();

  // Manual carousel. No automatic movement or timers.
  const hero = $(".hero");
  const slides = hero ? $$("article.slide", hero) : [];
  if (slides.length) {
    let current = Math.max(
      0,
      slides.findIndex((slide) => !slide.hidden),
    );
    const dots = $$("button[data-slide]", hero);
    const status = $("#slide-status");
    const showSlide = (next) => {
      const previous = slides[current];
      const linkIndex = Array.from(previous.querySelectorAll("a")).indexOf(
        document.activeElement,
      );
      current = (next + slides.length) % slides.length;
      slides.forEach((slide, index) => {
        slide.hidden = index !== current;
        slide.setAttribute("aria-hidden", String(index !== current));
      });
      dots.forEach((dot) =>
        dot.setAttribute(
          "aria-pressed",
          String(Number(dot.dataset.slide) === current),
        ),
      );
      if (linkIndex >= 0)
        slides[current]
          .querySelectorAll("a")
          [linkIndex]?.focus({ preventScroll: true });
      if (status)
        status.textContent = `Diapositiva ${current + 1} de ${slides.length}`;
    };
    $$("[data-prev], [data-next], button[data-slide]", hero).forEach(
      (control) => {
        control.disabled = false;
        control.hidden = false;
      },
    );
    $("[data-prev]", hero)?.addEventListener("click", () =>
      showSlide(current - 1),
    );
    $("[data-next]", hero)?.addEventListener("click", () =>
      showSlide(current + 1),
    );
    dots.forEach((dot) =>
      dot.addEventListener("click", () => {
        const index = Number(dot.dataset.slide);
        if (Number.isInteger(index) && index >= 0 && index < slides.length)
          showSlide(index);
      }),
    );
    hero.addEventListener("keydown", (event) => {
      if (
        event.target.closest(
          'input, select, textarea, [contenteditable="true"]',
        )
      )
        return;
      if (event.key === "ArrowLeft" || event.key === "ArrowRight") {
        event.preventDefault();
        showSlide(current + (event.key === "ArrowRight" ? 1 : -1));
      }
    });
    let touch = null;
    hero.addEventListener(
      "touchstart",
      (event) => {
        touch =
          event.touches.length === 1
            ? { x: event.touches[0].clientX, y: event.touches[0].clientY }
            : null;
      },
      { passive: true },
    );
    hero.addEventListener(
      "touchend",
      (event) => {
        if (!touch || !event.changedTouches.length) return;
        const dx = event.changedTouches[0].clientX - touch.x;
        const dy = event.changedTouches[0].clientY - touch.y;
        touch = null;
        if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.4)
          showSlide(current + (dx < 0 ? 1 : -1));
      },
      { passive: true },
    );
    hero.addEventListener(
      "touchcancel",
      () => {
        touch = null;
      },
      { passive: true },
    );
    showSlide(current);
  }

  // Portfolio controls combine type, sector and accent-insensitive search.
  const cards = $$(".portfolio-card");
  const search = $("#portfolio-search");
  const category = $("#category");
  const filterButtons = $$(".filter-btn");
  if (cards.length) {
    let filter =
      $('.filter-btn[aria-pressed="true"]')?.dataset.filter ||
      $(".filter-btn.active")?.dataset.filter ||
      "all";
    const applyPortfolio = () => {
      const query = normalize(search?.value || "");
      const sector = category?.value || "all";
      let count = 0;
      cards.forEach((card) => {
        const matches =
          (filter === "all" || card.dataset.filter === filter) &&
          (sector === "all" || card.dataset.category === sector) &&
          normalize(
            `${card.dataset.search || ""} ${card.textContent}`,
          ).includes(query);
        card.hidden = !matches;
        if (matches) count++;
      });
      filterButtons.forEach((button) => {
        const active = button.dataset.filter === filter;
        button.classList.toggle("active", active);
        button.setAttribute("aria-pressed", String(active));
      });
      const countNode = $("#portfolio-count");
      if (countNode)
        countNode.textContent = `${count} ${count === 1 ? "referencia disponible" : "referencias disponibles"}`;
      const empty = $("#portfolio-empty");
      if (empty) empty.hidden = count !== 0;
    };
    filterButtons.forEach((button) =>
      button.addEventListener("click", () => {
        filter = button.dataset.filter || "all";
        applyPortfolio();
      }),
    );
    search?.addEventListener("input", applyPortfolio);
    category?.addEventListener("change", applyPortfolio);
    $("#reset-filters")?.addEventListener("click", () => {
      filter = "all";
      if (search) search.value = "";
      if (category) category.value = "all";
      applyPortfolio();
      search?.focus();
    });
    applyPortfolio();
  }

  // Reference details reuse the already-rendered card, without duplicate IDs.
  const dialog = $("#project-dialog");
  let projectOpener = null;
  const closeProject = () => {
    if (!dialog?.open) return;
    if (typeof dialog.close === "function") dialog.close();
    else {
      dialog.removeAttribute("open");
      projectOpener?.focus();
    }
  };
  if (dialog) {
    const body = $("#project-body", dialog);
    const copy = (node) => {
      if (!node) return null;
      const clone = node.cloneNode(true);
      [clone, ...$$("*", clone)].forEach((element) => {
        element.removeAttribute("id");
        element.removeAttribute("hidden");
      });
      return clone;
    };
    cards.forEach((card) =>
      $$("[data-project]", card).forEach((button) =>
        button.addEventListener("click", () => {
          if (!body) return;
          projectOpener = button;
          const title = $("#project-title", dialog);
          if (title)
            title.textContent =
              $("h2, h3", card)?.textContent.trim() || "Modelo de referencia";
          body.replaceChildren();
          const image = $(".project-media img", card);
          if (image) {
            const media = document.createElement("div");
            media.className = "project-media";
            media.append(copy(image));
            body.append(media);
          }
          [".kind", ".summary", ".features"].forEach((selector) => {
            const content = copy($(selector, card));
            if (content) body.append(content);
          });
          const actions = document.createElement("div");
          actions.className = "project-actions";
          $$(".project-actions a", card).forEach((anchor) =>
            actions.append(copy(anchor)),
          );
          if (actions.childElementCount) body.append(actions);
          const credit = copy($(".credit", card));
          if (credit?.textContent.trim()) body.append(credit);
          if (typeof dialog.showModal === "function") dialog.showModal();
          else dialog.setAttribute("open", "");
          $("[data-dismiss]", dialog)?.focus();
        }),
      ),
    );
    $$("[data-dismiss]", dialog).forEach((button) =>
      button.addEventListener("click", closeProject),
    );
    dialog.addEventListener("click", (event) => {
      if (event.target !== dialog) return;
      const bounds = dialog.getBoundingClientRect();
      if (
        event.clientX < bounds.left ||
        event.clientX > bounds.right ||
        event.clientY < bounds.top ||
        event.clientY > bounds.bottom
      )
        closeProject();
    });
    dialog.addEventListener("close", () => projectOpener?.focus());
  }

  document.addEventListener("keydown", (event) => {
    if (event.key !== "Escape") return;
    if (dialog?.open) {
      event.preventDefault();
      closeProject();
    } else if (chooser && !chooser.hidden) setChooser(false, true);
    else if (serviceToggle?.getAttribute("aria-expanded") === "true")
      setServices(false, true);
    else if (menu?.getAttribute("aria-expanded") === "true")
      setMenu(false, true);
  });

  // Prepare the request in this page. Only the user's next link click opens WhatsApp.
  const form = $("#cotizador-form");
  if (form) {
    const name = $("#nombre", form);
    const service = $("#servicio", form);
    const result = $("#quote-result");
    const preview = $("#quote-preview");
    const quoteLink = $("#quote-link");
    const status = $("#form-status");
    const prepare = $("#prepare-quote", form);
    if (prepare) prepare.disabled = false;
    if (service) {
      const requested = new URLSearchParams(window.location.search).get(
        "servicio",
      );
      const aliases = {
        starter: ["web"],
        escritorio: ["software", "system", "sistemas"],
        empresarial: ["software", "system", "sistemas"],
        office365: ["licencias", "office"],
        soporte: ["mantenimiento"],
        pc: ["mantenimiento"],
        app: ["movil"],
        system: ["software"],
        office: ["licencias"],
      };
      const candidates = requested
        ? [
            requested,
            ...(Array.isArray(aliases[requested]) ? aliases[requested] : []),
          ]
        : [];
      const allowed = candidates.find((value) =>
        Array.from(service.options).some((option) => option.value === value),
      );
      if (allowed) service.value = allowed;
    }
    const clearQuote = () => {
      name?.setCustomValidity("");
      if (result) result.hidden = true;
      if (quoteLink) quoteLink.removeAttribute("href");
      if (status) status.textContent = "";
    };
    form.addEventListener("input", clearQuote);
    form.addEventListener("change", clearQuote);
    form.addEventListener("submit", (event) => {
      event.preventDefault();
      if (!name || !service) return;
      name.setCustomValidity(
        name.value.trim() ? "" : "Escribe tu nombre para preparar la consulta.",
      );
      if (!form.reportValidity()) return;
      const selected = service.selectedOptions[0];
      const intro =
        selected?.dataset.message ||
        "Hola, CodeForge. Quisiera consultar por sus servicios informáticos.";
      const business = $("#negocio", form)?.value.trim();
      const details = $("#detalle", form)?.value.trim();
      const budget = $("#presupuesto", form)?.value || "No especificado";
      const lines = [intro, "", `Nombre: ${name.value.trim()}`];
      if (business) lines.push(`Negocio o proyecto: ${business}`);
      lines.push(
        `Servicio: ${selected?.textContent.trim() || service.value}`,
        `Presupuesto estimado: ${budget}`,
      );
      if (details) lines.push(`Detalle: ${details}`);
      const message = lines.join("\n");
      if (preview) preview.textContent = message;
      if (quoteLink) {
        quoteLink.href = `https://wa.me/593969048598?text=${encodeURIComponent(message)}`;
        quoteLink.target = "_blank";
        quoteLink.rel = "noopener noreferrer";
      }
      if (result) {
        result.hidden = false;
        result.scrollIntoView?.({
          behavior: reducedMotion() ? "instant" : "smooth",
          block: "nearest",
        });
      }
      if (status)
        status.textContent =
          "Mensaje preparado. Revisa la vista previa y continúa en WhatsApp para enviarlo.";
      quoteLink?.focus({ preventScroll: true });
    });
  }
})();
