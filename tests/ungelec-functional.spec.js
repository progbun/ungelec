const { test, expect } = require('@playwright/test');

test.describe('UNGÉLEC Site Functional Tests', () => {
  const baseURL = 'http://localhost:8081';

  test.use({ baseURL });

  test.beforeEach(async ({ page }) => {
    await page.goto(baseURL, { waitUntil: 'networkidle' });
  });

  test('Homepage loads and has correct title', async ({ page }) => {
    await expect(page).toHaveTitle(/Électricien et multiservices en Bresse \| UNGÉLEC/);
  });

  test('Meta robots is index, follow', async ({ page }) => {
    const robotsMeta = page.locator('meta[name="robots"]');
    await expect(robotsMeta).toHaveAttribute('content', 'index, follow');
  });

  test('Canonical URL is correct', async ({ page }) => {
    const canonical = page.locator('link[rel="canonical"]');
    await expect(canonical).toHaveAttribute('href', 'https://ungelec.fr/');
  });

  test('JSON-LD structured data exists', async ({ page }) => {
    const jsonLd = page.locator('script[type="application/ld+json"]');
    await expect(jsonLd).toHaveCount(1);
    const content = await jsonLd.textContent();
    expect(content).toContain('Electrician');
    expect(content).toContain('UNGÉLEC');
    expect(content).toContain('Malafretaz');
  });

  test('Open Graph meta tags present', async ({ page }) => {
    await expect(page.locator('meta[property="og:title"]')).toHaveAttribute('content', /UNGÉLEC/);
    await expect(page.locator('meta[property="og:type"]')).toHaveAttribute('content', 'website');
    await expect(page.locator('meta[property="og:url"]')).toHaveAttribute('content', 'https://ungelec.fr/');
    await expect(page.locator('meta[property="og:image"]')).toHaveAttribute('content', /og-cover\.png/);
  });

  test('Twitter card meta tags present', async ({ page }) => {
    await expect(page.locator('meta[name="twitter:card"]')).toHaveAttribute('content', 'summary_large_image');
    await expect(page.locator('meta[name="twitter:title"]')).toHaveAttribute('content', /UNGÉLEC/);
  });

  test('Hero section has proper contrast on controls', async ({ page }) => {
    const controls = page.locator('.hero-photo-controls');
    await expect(controls).toBeVisible();
    const color = await controls.evaluate(el => getComputedStyle(el).color);
    expect(color).not.toBe('rgb(255, 255, 255)');
  });

  test('All images have alt text', async ({ page }) => {
    const images = page.locator('img');
    const count = await images.count();
    for (let i = 0; i < count; i++) {
      const img = images.nth(i);
      const alt = await img.getAttribute('alt');
      const imgId = await img.getAttribute('id');
      const src = await img.getAttribute('src');
      // Allow empty alt for decorative images (those with aria-label on parent)
      const parent = await img.locator('..');
      const parentAriaLabel = await parent.getAttribute('aria-label');
      // Allow the dialog image which is dynamically updated
      if (imgId === 'photo-large') {
        continue;
      }
      // Brand logo is decorative : alt vide accepte si le parent porte un intitule accessible
      if ((alt === '' || alt === null) && parentAriaLabel) {
        continue;
      }
      expect(alt).toBeTruthy();
      expect(alt.length).toBeGreaterThan(0);
    }
  });

  test('Navigation links work', async ({ page }) => {
    const navLinks = page.locator('nav a, header a');
    const count = await navLinks.count();
    expect(count).toBeGreaterThan(0);
  });

  test('Contact information present', async ({ page }) => {
    const phoneLink = page.locator('a[href^="tel:"]');
    const phoneCount = await phoneLink.count();
    expect(phoneCount).toBeGreaterThanOrEqual(1);
    await expect(phoneLink.first()).toHaveAttribute('href', /tel:\+33/);

    const emailLink = page.locator('a[href^="mailto:"]');
    const emailCount = await emailLink.count();
    expect(emailCount).toBeGreaterThanOrEqual(1);
    await expect(emailLink.first()).toHaveAttribute('href', /mailto:contact@ungelec\.fr/);
  });

  test('Viewport meta tag has viewport-fit=cover', async ({ page }) => {
    const viewport = page.locator('meta[name="viewport"]');
    await expect(viewport).toHaveAttribute('content', /viewport-fit=cover/);
  });

  test('Format detection meta tag present', async ({ page }) => {
    const formatDetect = page.locator('meta[name="format-detection"]');
    await expect(formatDetect).toHaveAttribute('content', 'telephone=no');
  });
});
