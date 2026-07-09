const root = document.documentElement;
const progress = document.querySelector(".scroll-progress span");
const preloader = document.querySelector(".preloader");
const cursor = document.querySelector(".cursor");

function updateProgress() {
  if (!progress) return;
  const page = document.scrollingElement || document.documentElement;
  const max = page.scrollHeight - window.innerHeight;
  const value = max > 0 ? Math.min(100, Math.max(0, (page.scrollTop / max) * 100)) : 0;
  progress.style.width = `${value}%`;
}

window.addEventListener("scroll", updateProgress, { passive: true });
window.addEventListener("resize", updateProgress);
window.addEventListener("load", updateProgress);
updateProgress();

if (preloader) {
  window.setTimeout(() => preloader.remove(), 1700);
}

if (cursor && window.matchMedia("(pointer: fine)").matches) {
  window.addEventListener(
    "pointermove",
    (event) => {
      cursor.style.left = `${event.clientX}px`;
      cursor.style.top = `${event.clientY}px`;
    },
    { passive: true }
  );

  document.querySelectorAll(".project-card").forEach((card) => {
    card.addEventListener("pointerenter", () => cursor.classList.add("is-card"));
    card.addEventListener("pointerleave", () => {
      cursor.classList.remove("is-card");
      card.style.removeProperty("--parallax-x");
      card.style.removeProperty("--parallax-y");
    });
    card.addEventListener("pointermove", (event) => {
      const box = card.getBoundingClientRect();
      const x = ((event.clientX - box.left) / box.width - 0.5) * 8;
      const y = ((event.clientY - box.top) / box.height - 0.5) * 8;
      card.style.setProperty("--parallax-x", `${x}px`);
      card.style.setProperty("--parallax-y", `${y}px`);
    });
  });
}

document.querySelectorAll(".project-card[data-href]").forEach((card) => {
  card.addEventListener("click", (event) => {
    if (event.target.closest("a")) return;
    const href = card.dataset.href;
    if (!href) return;
    if (href.startsWith("#")) {
      document.querySelector(href)?.scrollIntoView({ behavior: "smooth" });
      return;
    }
    window.open(href, "_blank", "noopener,noreferrer");
  });
});
