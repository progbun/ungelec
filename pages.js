// Navigation mobile des pages secondaires (même comportement que la v50).
const navToggle = document.getElementById('nav-toggle');
const nav = document.getElementById('main-nav');

if (navToggle && nav) {
  navToggle.addEventListener('click', () => {
    const open = navToggle.getAttribute('aria-expanded') === 'true';
    navToggle.setAttribute('aria-expanded', String(!open));
  });
  nav.addEventListener('click', event => {
    if (event.target.closest('a')) navToggle.setAttribute('aria-expanded', 'false');
  });
  // Le menu doit se refermer si la fenêtre repasse en affichage large.
  window.matchMedia('(min-width: 62rem)').addEventListener('change', event => {
    if (event.matches) navToggle.setAttribute('aria-expanded', 'false');
  });
}
