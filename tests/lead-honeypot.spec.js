// Recette du garde-fou anti-robot du formulaire de devis.
const { test, expect } = require('@playwright/test');

const baseURL = 'http://localhost:8081';

test.use({ baseURL });

// Evite l'ouverture reelle de la messagerie (mailto) pendant les tests.
const blockMailto = () => {
  window.HTMLAnchorElement.prototype.click = function () {};
};

async function fillRequired(page) {
  await page.fill('#request input[name="commune"]', 'Malafretaz');
  await page.fill('#request input[name="telephone"]', '0612345678');
  await page.fill('#request input[name="email"]', 'test@example.fr');
  await page.selectOption('#request select[name="prestation"]', { index: 1 });
  await page.fill('#request textarea[name="besoin"]', 'Remplacement du tableau electrique.');
}

// Intercepte l'insertion Supabase : aucun envoi reel vers la base de production.
async function watchSupabase(page, sink) {
  await page.route('**/rest/v1/demandes_devis**', async (route) => {
    if (route.request().method() === 'POST') {
      sink.push(route.request().postDataJSON ? route.request().postDataJSON() : null);
    }
    await route.fulfill({ status: 201, contentType: 'application/json', body: '{}' });
  });
}

test.describe('Formulaire de devis — honeypot', () => {
  test('le champ piege est invisible et hors tabulation', async ({ page }) => {
    await page.goto(baseURL + '/#contact', { waitUntil: 'networkidle' });
    const trap = page.locator('#request input[name="site_web"]');
    await expect(trap).toHaveCount(1);
    await expect(trap).toHaveAttribute('tabindex', '-1');
    await expect(trap).toHaveJSProperty('autocomplete', 'off');
    const box = await trap.boundingBox();
    expect(box === null || box.x < 0).toBeTruthy();
  });

  test('honeypot rempli : aucune insertion, aucune ouverture', async ({ page }) => {
    const posted = [];
    await page.addInitScript(blockMailto);
    await watchSupabase(page, posted);
    await page.goto(baseURL + '/#contact', { waitUntil: 'networkidle' });
    await page.locator('#request input[name="site_web"]').fill('http://spam.example');
    await fillRequired(page);
    await page.click('#request button[type="submit"]');
    await page.waitForTimeout(600);
    expect(posted.length).toBe(0);
    expect(await page.evaluate(() => document.getElementById('compose').open)).toBe(false);
  });

  test('honeypot vide : preparation sans envoi, lead differe a la confirmation (ENV-4)', async ({ page }) => {
    const posted = [];
    await page.addInitScript(blockMailto);
    await watchSupabase(page, posted);
    await page.goto(baseURL + '/#contact', { waitUntil: 'networkidle' });
    await fillRequired(page);
    await page.click('#request button[type="submit"]');
    // Aucune donnee transmise a la preparation : abandon possible sans fiche Supabase.
    await page.waitForTimeout(800);
    expect(posted.length).toBe(0);
    await expect(page.locator('#compose')).toHaveAttribute('open', '');
    // Abandon du dialogue : toujours aucune donnee envoyee.
    await page.click('#quote-close');
    await page.waitForTimeout(400);
    expect(posted.length).toBe(0);
  });

  test('honeypot vide : confirmation utilisateur declenche l envoi unique', async ({ page }) => {
    const posted = [];
    await page.addInitScript(blockMailto);
    await watchSupabase(page, posted);
    await page.goto(baseURL + '/#contact', { waitUntil: 'networkidle' });
    await fillRequired(page);
    await page.click('#request button[type="submit"]');
    expect(posted.length).toBe(0);
    await page.click('#quote-open');
    await page.click('#quote-confirm');
    await expect.poll(() => posted.length).toBe(1);
    expect(posted[0].commune).toBe('Malafretaz');
    expect(posted[0].telephone).toBe('0612345678');
    // Minimisation : ni user_agent ni referer dans la fiche envoyee.
    expect(posted[0]).not.toHaveProperty('user_agent');
    expect(posted[0]).not.toHaveProperty('referer');
  });
});
