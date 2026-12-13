document.addEventListener("DOMContentLoaded", () => {
  const toggle = document.getElementById("menuToggle");
  const nav = document.getElementById("mainNav");

  if (toggle && nav) {
    const setMenu = (open) => {
      nav.classList.toggle("nav-open", open);
      toggle.setAttribute("aria-expanded", String(open));
      toggle.setAttribute("aria-label", open ? "Close navigation" : "Open navigation");
      toggle.textContent = open ? "×" : "☰";
    };

    toggle.addEventListener("click", () => {
      setMenu(toggle.getAttribute("aria-expanded") !== "true");
    });

    nav.querySelectorAll("a").forEach((link) => {
      link.addEventListener("click", () => setMenu(false));
    });

    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape") setMenu(false);
    });

    window.addEventListener("resize", () => {
      if (window.innerWidth > 760) setMenu(false);
    });
  }

  document.querySelectorAll("[data-confirm]").forEach((button) => {
    button.addEventListener("click", (event) => {
      if (!window.confirm(button.dataset.confirm)) event.preventDefault();
    });
  });

  const voteForm = document.getElementById("voteForm");
  if (voteForm) {
    voteForm.addEventListener("submit", (event) => {
      const ranked = voteForm.querySelectorAll(".rank-select");
      if (ranked.length) {
        const chosen = Array.from(ranked).map((select) => select.value).filter(Boolean);
        const ranks = chosen.map((value) => Number(value.split(":")[1]));
        if (new Set(ranks).size !== ranks.length) {
          event.preventDefault();
          alert("Each selected option must have a different rank.");
        }
      }
    });
  }
});
