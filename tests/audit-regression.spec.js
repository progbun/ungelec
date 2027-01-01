const { test, expect } = require('@playwright/test');

// Tout trafic externe est simulé. Aucun lead ni message n'atteint la production.
test.beforeEach(async ({ page }) => {
  await page.route(/https?:\/\/(?!localhost:8081|127\.0\.0\.1:8081)/, route => route.abort());
  await page.addInitScript(() => document.addEventListener('click', event => {
    if (event.target.closest('a[href^="mailto:"], a[href^="https://wa.me/"]')) event.preventDefault();
  }));
});

async function prepare(page) {
  await page.goto('/#contact');
  await page.locator('#request input[name=commune]').fill('Commune test');
  await page.locator('#request input[name=telephone]').fill('0612345678');
  await page.locator('#request input[name=email]').fill('test@example.invalid');
  await page.locator('#request select[name=prestation]').selectOption({index: 1});
  await page.locator('#request textarea[name=besoin]').fill('Demande synthétique locale.');
  await page.locator('#request select[name=origine]').selectOption({index: 1});
  await page.locator('#request button[type=submit]').first().click();
  await expect(page.locator('#compose')).toBeVisible();
  await page.locator('#quote-open').click();
}

for (const status of [201, 400, 403, 429, 500, 'network']) {
  test('confirmation sans fausse réception, réponse ' + status, async ({ page }) => {
    const calls = [];
    await page.route('**/rest/v1/demandes_devis', async route => {
      if (route.request().method() === "OPTIONS") return route.fulfill({status: 204, headers: {"access-control-allow-origin": "*", "access-control-allow-methods": "POST, OPTIONS", "access-control-allow-headers": "*"}});
      calls.push(route.request().postDataJSON());
      if (status === 'network') return route.abort();
      await route.fulfill({ status, body: '{}', headers: {'access-control-allow-origin': '*'} });
    });
    await prepare(page);
    expect(calls).toHaveLength(0);
    await page.locator('#quote-confirm').click();
    await expect.poll(() => calls.length).toBe(1);
    expect(calls[0]).not.toHaveProperty('origine');
    expect(calls[0]).not.toHaveProperty('referer');
    await expect(page.locator('#compose')).toContainText('Le site ne peut pas vérifier sa réception');
    await expect(page.locator('#compose')).toContainText(status === 201 ? 'Déclaration d’envoi enregistrée' : 'Déclaration d’envoi non enregistrée');
  });
}

test('la navigation tarifs cible la page canonique', async ({page}) => {
  await page.goto('/');
  await page.locator('#main-nav a[href="/tarifs.html"]').click();
  await expect(page).toHaveURL(/\/tarifs\.html$/);
  await expect(page.locator('#main-nav a[aria-current=page]')).toHaveText('Tarifs');
});

test('la page de remerciement directe ne promet pas la réception', async ({page}) => {
  await page.goto('/merci.html');
  await expect(page.locator('main')).toContainText('Cette page ne confirme pas la réception');
});
