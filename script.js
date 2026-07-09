const progress = document.querySelector('.scroll-progress span');
const preloader = document.querySelector('.preloader');
const cursor = document.querySelector('.cursor');
const cursorLabel = cursor?.querySelector('b');

function updateProgress() {
  if (!progress) return;
  const page = document.scrollingElement || document.documentElement;
  const max = page.scrollHeight - window.innerHeight;
  const value = max > 0 ? Math.min(100, Math.max(0, (page.scrollTop / max) * 100)) : 0;
  progress.style.width = `${value}%`;
}
window.addEventListener('scroll', updateProgress, { passive: true });
window.addEventListener('resize', updateProgress);
window.addEventListener('load', updateProgress);
updateProgress();

if (preloader) window.setTimeout(() => preloader.remove(), 950);

function setCursorState(el) {
  if (!cursor || !cursorLabel) return;
  const label = el?.dataset?.cursor;
  if (label) {
    cursorLabel.textContent = label;
    cursor.classList.add('is-active');
    cursor.classList.toggle('is-cta', el.matches('.button,.topbar-cta'));
  } else {
    cursor.classList.remove('is-active', 'is-cta');
    cursorLabel.textContent = 'Открыть';
  }
}

if (cursor && window.matchMedia('(pointer: fine)').matches) {
  window.addEventListener('pointermove', (event) => {
    cursor.style.left = `${event.clientX}px`;
    cursor.style.top = `${event.clientY}px`;
  }, { passive: true });

  document.querySelectorAll('[data-cursor], .project-card, a, .button').forEach((el) => {
    el.addEventListener('pointerenter', () => setCursorState(el));
    el.addEventListener('pointerleave', () => setCursorState(null));
  });

  document.querySelectorAll('.project-card').forEach((card) => {
    card.addEventListener('pointermove', (event) => {
      const box = card.getBoundingClientRect();
      const x = ((event.clientX - box.left) / box.width - 0.5) * 8;
      const y = ((event.clientY - box.top) / box.height - 0.5) * 8;
      card.style.setProperty('--parallax-x', `${x}px`);
      card.style.setProperty('--parallax-y', `${y}px`);
    });
    card.addEventListener('pointerleave', () => {
      card.style.removeProperty('--parallax-x');
      card.style.removeProperty('--parallax-y');
    });
  });
}

document.querySelectorAll('.project-card[data-url]').forEach((card) => {
  card.addEventListener('click', (event) => {
    if (event.target.closest('a')) return;
    const url = card.dataset.url;
    if (!url) return;
    if (url.startsWith('#')) {
      document.querySelector(url)?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    } else {
      window.open(url, '_blank', 'noopener,noreferrer');
    }
  });
});
