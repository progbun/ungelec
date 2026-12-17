// Chaine d'enregistrement des demandes de devis : CSP + insertion Supabase.
// Verifie la cause du bug constate en ligne : le CSP bloquait l'appel a Supabase
// et la demande n'etait enregistree nulle part.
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

test("l'insertion d'une demande aboutit depuis un navigateur (201)", async ({ page }) => {
  // Deux contraintes viennent du durcissement Supabase du 16/12 :
  //  - `commune` est desormais NOT NULL et un contact est exige (dd_contact_requis) ;
  //  - un declencheur anti-doublon rejette le meme telephone pendant 10 minutes (409),
  //    donc chaque execution doit utiliser un numero different, sinon la CI casse
  //    au deuxieme run rapproche.
  const telephone = '06' + String(Math.floor(Math.random() * 1e8)).padStart(8, '0');
  const reponse = await page.request.post(endpoint, {
    headers: { apikey: key, Authorization: 'Bearer ' + key, 'Content-Type': 'application/json', Prefer: 'return=minimal' },
    data: {
      prenom: 'TEST-AUTOMATIQUE',
      besoin: "controle de la chaine d'enregistrement des demandes",
      commune: 'Malafretaz',
      telephone,
    },
  });
  expect(reponse.status()).toBe(201);
});
