const { chromium } = require('playwright');

const MSG = `Suite de la revue du depot prive d-ploiement-ungelec (electricien, Bourg-en-Bresse). J'ai applique tes corrections P0. Je veux maintenant du TRAVAIL concret, pas un avis general.

CE QUE J'AI CORRIGE DEPUIS TA DERNIERE REVUE
1. Collecteur DVF faux: je comptais les lignes CSV, une mutation immobiliere occupe plusieurs lignes (une par lot). Deduplication par id_mutation + separation residentiel (maison/appartement) / terrains / locaux. Resultat verifie par recollecte: 2024 = 813 ventes residentielles et 1 314 mutations, pas 3 332 "ventes". Hors Bourg: 221 ventes/an, pas 1 200.
2. Diagnostic electrique: plus jamais ecrit "chaque vente declenche un diagnostic"; conditionne aux installations de plus de 15 ans.
3. Densite: 234/66 222 = 3,53 installateurs pour 1 000 habitants sur le perimetre, 3,90 hors Bourg. L'ancien chiffre global etait faux.
4. Debit: 3,2 ventes par jour ouvre, pas 9.
5. Gate: toute preuve qui cite docs/… data/… tools/… scripts/… tests/… doit pointer un fichier existant, sinon le gate est rouge. Test ajoute avec une preuve fantome. La coherence entre l'etat local et tasks.json est verifiee dans les deux sens.
6. Entonnoir commercial en 6 etapes distinctes: demande -> devis transmis -> devis signe -> prestation faite -> facture -> reglement encaisse.
7. Bilan tous les 5 contacts, pas a J30.
8. Nouvelle cartographie nominative: 234 etablissements 43.21A declares sur 10 communes, 117 listes (Bourg tronquee a 25 sur 141). 66 sur 117 = 56% d'entreprises individuelles, 87 sur 117 = 74% sans tranche d'effectif renseignee, 14 creations depuis 2023. Aucune coordonnee conservee.

CONTRAINTES NON NEGOCIABLES
- L'exploitant est mineur: il ne peut ni signer de devis, ni ouvrir de compte, ni publier d'avis. Un adulte responsable (titulaire du SIRET) valide et signe.
- Aucun envoi sortant (mail, SMS, formulaire) n'est fait par l'agent. Tout est prepare, rien n'est expedie.
- Zero budget publicitaire. Micro-entreprise en franchise de TVA: les prix affiches sont TTC finaux, jamais de TVA ajoutee.
- Pas d'augmentation de prix proposee.
- Habilitation IRVE non tranchee: aucune offre de borne de recharge tant que ce n'est pas statue.
- Perimetre: 10 communes autour de Bourg-en-Bresse, base a Viriat.

CE QUE JE VEUX DE TOI, PRECISEMENT
A. Critique de la cartographie nominative: est-ce que publier les raisons sociales des 234 concurrents dans un depot prive apporte quelque chose a la decision, ou est-ce du remplissage? Si c'est du remplissage, dis-le.
B. Les 5 taches suivantes, classees, avec pour chacune: le livrable exact, le critere d'acceptation verifiable, et qui la fait (agent / adulte responsable). Maximum 5, pas 15.
C. Sur la grille tarifaire: quelle est la seule donnee qui manque aujourd'hui pour calculer un taux horaire defendable, et comment l'obtenir sans appeler personne?
D. Y a-t-il, dans ce que je viens de corriger, une erreur que je n'ai pas vue? Reponds franchement, chiffres a l'appui, sans inventer de source.`;

(async () => {
  const b = await chromium.connectOverCDP('http://127.0.0.1:9223');
  const pages = b.contexts()[0].pages();
  let p = pages.find(pg => pg.url().includes('chatgpt.com/c/'));
  if (!p) p = pages.find(pg => pg.url().includes('chatgpt.com'));
  if (!p) { console.log('NO_TAB'); process.exit(1); }
  await p.bringToFront();
  const before = await p.evaluate(() => document.querySelectorAll('[data-message-author-role="assistant"]').length);
  const box = p.locator('div.ProseMirror[contenteditable="true"]').last();
  await box.click();
  await p.keyboard.press('Control+A');
  await p.keyboard.press('Delete');
  await p.evaluate(m => { const el = [...document.querySelectorAll('div.ProseMirror')].pop(); el.focus(); document.execCommand('insertText', false, m); }, MSG);
  await p.waitForTimeout(900);
  await p.keyboard.press('Enter');
  console.log('SENT');
  const deadline = Date.now() + 300000;
  while (Date.now() < deadline) {
    await p.waitForTimeout(6000);
    const n = await p.evaluate(() => document.querySelectorAll('[data-message-author-role="assistant"]').length);
    const busy = await p.evaluate(() => !!document.querySelector('[data-testid="stop-button"]'));
    if (n > before && !busy) {
      const txt = await p.evaluate(() => {
        const els = [...document.querySelectorAll('[data-message-author-role="assistant"]')];
        const last = els[els.length - 1];
        const md = last.querySelector('.markdown') || last;
        return md.innerText;
      });
      console.log('===REPONSE===');
      console.log(txt);
      process.exit(0);
    }
  }
  console.log('TIMEOUT');
  process.exit(2);
})();
