// Chaine d'enregistrement des demandes de devis : CSP + refus des demandes
// incompletes par la base. Verifie la cause du bug constate en ligne : le CSP
// bloquait l'appel a Supabase et la demande n'etait enregistree nulle part.
//
// Depuis le durcissement (sql/20261214_demandes_devis_hardening.sql), la table
// refuse toute demande sans contact ni commune. On ne cree donc plus de ligne de
// test en production : on prouve la chaine jusqu'a la base en verifiant que
// l'API repond 400 en nommant la contrainte, ce qui n'est possible que si la
// requete atteint reellement PostgreSQL.
const fs = require('fs');
const path = require('path');
const { test, expect } = require('@playwright/test');

const htaccess = fs.readFileSync(path.join(__dirname, '..', '.htaccess'), 'utf8');
const leads = fs.readFileSync(path.join(__dirname, '..', 'supabase-leads.js'), 'utf8');
const endpoint = leads.match(/ENDPOINT = '([^']+)'/)[1];
const key = leads.match(/PUBLIC_KEY = '([^']+)'/)[1];

test('la CSP autorise la connexion vers Supabase', () => {
  const ligne = htaccess.split('\n').find((l) => l.includes('connect-src')) || '';
  expect(ligne).toContain(new URL(endpoint).origin);
});

test("l'API refuse une demande sans commune et nomme la contrainte", async ({ page }) => {
  const reponse = await page.request.post(endpoint, {
    headers: { apikey: key, Authorization: 'Bearer ' + key, 'Content-Type': 'application/json', Prefer: 'return=minimal' },
    data: { prenom: 'TEST-AUTOMATIQUE', besoin: "controle de la chaine d'enregistrement des demandes" },
  });
  expect(reponse.status()).toBe(400);
  const corps = await reponse.text();
  expect(corps).toContain('commune');
});

test("l'API refuse une demande sans contact", async ({ page }) => {
  const reponse = await page.request.post(endpoint, {
    headers: { apikey: key, Authorization: 'Bearer ' + key, 'Content-Type': 'application/json', Prefer: 'return=minimal' },
    data: { prenom: 'TEST-AUTOMATIQUE', commune: 'Bordeaux', besoin: "controle de la chaine d'enregistrement des demandes" },
  });
  expect(reponse.status()).toBe(400);
  const corps = await reponse.text();
  expect(corps).toContain('dd_contact_requis');
});

test('la lecture anonyme de la table est refusee', async ({ page }) => {
  const reponse = await page.request.get(endpoint + '?select=id&limit=1', {
    headers: { apikey: key, Authorization: 'Bearer ' + key },
  });
  expect([401, 403]).toContain(reponse.status());
});
