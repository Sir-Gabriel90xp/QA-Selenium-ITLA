/* StockPilot – interacciones del cliente (sin dependencias). */
(function () {
  "use strict";

  // Cerrar alertas
  document.addEventListener("click", function (event) {
    var closeBtn = event.target.closest("[data-dismiss='alert']");
    if (closeBtn) {
      var alert = closeBtn.closest(".alert");
      if (alert) alert.remove();
    }
  });

  // Mostrar / ocultar contraseña
  document.querySelectorAll("[data-toggle-password]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var input = document.getElementById(btn.getAttribute("data-toggle-password"));
      if (!input) return;
      var show = input.type === "password";
      input.type = show ? "text" : "password";
      btn.textContent = show ? "Ocultar" : "Mostrar";
      btn.setAttribute("aria-label", show ? "Ocultar contraseña" : "Mostrar contraseña");
    });
  });

  // Contadores de caracteres
  document.querySelectorAll("[data-counter-for]").forEach(function (counter) {
    var input = document.getElementById(counter.getAttribute("data-counter-for"));
    if (!input) return;
    var max = parseInt(input.getAttribute("maxlength"), 10);
    var update = function () {
      var len = input.value.length;
      counter.textContent = len + "/" + max;
      counter.classList.toggle("at-limit", len >= max);
    };
    input.addEventListener("input", update);
    update();
  });

  // Modal de confirmación de eliminación
  var modal = document.getElementById("delete-modal");
  if (modal) {
    var form = document.getElementById("delete-form");
    var nameSlot = modal.querySelector("[data-testid='delete-modal-product']");
    var cancelBtn = modal.querySelector("[data-modal-cancel]");
    var lastTrigger = null;

    var open = function (trigger) {
      lastTrigger = trigger;
      form.setAttribute("action", trigger.getAttribute("data-delete-url"));
      nameSlot.textContent = trigger.getAttribute("data-product-name");
      modal.hidden = false;
      document.body.classList.add("modal-open");
      cancelBtn.focus();
    };

    var close = function () {
      modal.hidden = true;
      form.removeAttribute("action");
      document.body.classList.remove("modal-open");
      if (lastTrigger) lastTrigger.focus();
    };

    document.querySelectorAll("[data-delete-url]").forEach(function (btn) {
      btn.addEventListener("click", function () { open(btn); });
    });
    cancelBtn.addEventListener("click", close);
    modal.addEventListener("click", function (event) {
      if (event.target === modal) close();
    });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && !modal.hidden) close();
    });
    form.addEventListener("submit", function (event) {
      if (!form.getAttribute("action")) event.preventDefault();
    });
  }
})();
