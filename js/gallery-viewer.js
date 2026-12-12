'use strict';
(() => {
  const links = Array.from(document.querySelectorAll('.gallery-open'));
  const viewer = document.getElementById('gallery-viewer');
  if (!links.length || !viewer || typeof viewer.showModal !== 'function') return;
  const image = document.getElementById('gallery-large');
  const title = document.getElementById('gallery-title');
  const caption = document.getElementById('gallery-caption');
  const count = document.getElementById('gallery-count');
  const close = document.getElementById('gallery-close');
  let current = 0;
  let previousFocus;
  function show(index) {
    current = (index + links.length) % links.length;
    const link = links[current];
    const thumb = link.querySelector('img');
    image.src = link.href;
    image.alt = thumb.alt;
    image.width = Number(thumb.getAttribute('width'));
    image.height = Number(thumb.getAttribute('height'));
    title.textContent = link.closest('figure')?.querySelector('figcaption strong')?.textContent || 'Réalisation UNGÉLEC';
    caption.textContent = thumb.alt;
    count.textContent = (current + 1) + ' / ' + links.length;
  }
  links.forEach((link,index) => link.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button !== 0) return;
    event.preventDefault();
    previousFocus = link;
    show(index);
    viewer.showModal();
    close.focus();
  }));
  document.getElementById('gallery-prev').addEventListener('click', () => show(current - 1));
  document.getElementById('gallery-next').addEventListener('click', () => show(current + 1));
  close.addEventListener('click', () => viewer.close());
  viewer.addEventListener('keydown', event => {
    if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
      event.preventDefault();
      show(current + (event.key === 'ArrowLeft' ? -1 : 1));
    }
  });
  viewer.addEventListener('close', () => { previousFocus?.focus(); image.removeAttribute('src'); });
})();
