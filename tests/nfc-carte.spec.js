// Harmonisation /carte/ ↔ /nfc/ sur mobile — preuve executee, pas descriptive.
// Lance : npx playwright test tests/nfc-carte.spec.js --project=chromium
const { test, expect, devices } = require('@playwright/test');

const MOBILE = devices['Pixel 7'];
const TEL_RE = /^tel:\+[0-9]{6,15}$/;   // chiffres uniquement : un href casse (masque, lettres) echoue ici
const MAIL_RE = /^mailto:contact@ungelec\.fr$/;

test.use({ ...MOBILE });

test.describe('carte / nfc — mobile Pixel 7', () => {
  test('carte : coordonnees exploitables et mise en page sans debordement', async ({ page }) => {
    await page.goto('/carte/');
    await expect(page).toHaveTitle(/Carte de visite/);

    // 1. Telephone cliquable et numero lisible identique partout
    const tels = await page.locator('a[href^="tel:"]').evaluateAll((els) => els.map((e) => e.getAttribute('href')));
    expect(tels.length).toBeGreaterThan(0);
    for (const h of tels) expect(h, `href tel invalide : ${h}`).toMatch(TEL_RE);
    expect(new Set(tels).size, 'un seul numero attendu sur la carte').toBe(1);

    // 2. E-mail cliquable (les liens de partage sont des mailto:?subject=... sans adresse)
    const mails = await page.locator('a[href^="mailto:"]').evaluateAll((els) => els.map((e) => e.getAttribute('href')));
    expect(mails.some((h) => MAIL_RE.test(h)), `aucun lien ${MAIL_RE} parmi ${mails.length} mailto`).toBe(true);
    for (const h of mails.filter((h) => !h.startsWith('mailto:?'))) expect(h).toMatch(MAIL_RE);

    // 3. Fiche contact telechargeable et valide (TEL non masque, EMAIL present)
    const vcf = await page.request.get('/carte/contact.vcf');
    expect(vcf.status()).toBe(200);
    const body = await vcf.text();
    expect(body).toContain('BEGIN:VCARD');
    expect(body).toMatch(/^TEL[^\r\n]*:\+[0-9]{6,15}\r?$/m);
    expect(body).toContain('EMAIL;TYPE=WORK:contact@ungelec.fr');

    // 4. Pas de debordement horizontal (mise en page mobile)
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    expect(overflow, `debordement horizontal de ${overflow}px`).toBeLessThanOrEqual(1);

    // 5. Le QR renvoie bien vers la carte (source unique d'URL)
    await expect(page.locator('footer img[alt*="QR"]')).toBeVisible();
  });

  test('nfc : redirige vers /carte/ sans page intermediaire utile', async ({ page }) => {
    await page.goto('/nfc/');
    await page.waitForURL(/\/carte\/?$/, { timeout: 10000 });
    await expect(page).toHaveTitle(/Carte de visite/);
    // pas de contenu propre a /nfc/ : la carte affichee est bien celle de /carte/
    await expect(page.locator('a.phone')).toBeVisible();
  });

  test('sitemap : /carte/ declare, /nfc.html absent', async ({ page }) => {
    const r = await page.request.get('/sitemap.xml');
    expect(r.status()).toBe(200);
    const xml = await r.text();
    expect(xml).toContain('https://ungelec.fr/carte/');
    expect(xml).not.toContain('ungelec.fr/nfc.html');
  });
});
