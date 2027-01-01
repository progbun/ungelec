# TODO — UNGÉLEC

> Dernière mise à jour : 19 décembre 2026 (grille tarifaire validée le 18/12, PR #101).
> Le site est en v50 sur OVH (`https://ungelec.fr/`) et sur le miroir GitHub Pages
> (`https://progbun.github.io/ungelec/`). Ce fichier liste ce qui reste.

## Site : fait

- [x] Charte v50 sur tout le site : accueil (SPA), 14 pages villes, tarifs, conseils,
      3 articles conseil, mentions légales, confidentialité, 404, merci.
- [x] Barème unique partout : déplacement offert jusqu'à 30 km par la route depuis
      Malafretaz (Bourg-en-Bresse se situe à environ 16 km ; pour Mâcon, la gratuité
      dépend de l'adresse réelle — le centre de Mâcon est à environ 27 km, zone
      détaillée sur `zone.html`), 25 € de 30 à 40 km, 45 € de 40 à 50 km, devis au-delà
      de 50 km. Minimum d'intervention 95 € déplacement inclus, un seul déplacement par
      visite ; pose seule 95 € le premier point puis 55 € par point standard
      supplémentaire (même visite, même adresse) ; fourni-posé dès 110 € par point, sans
      dégressivité ; électricité 70 €/h, bricolage 50 €/h au prorata ; recherche de panne
      135 € jusqu'à 2 h puis 17,50 € par tranche de 15 minutes entamée (70 €/h), après accord préalable.
      Grille validée le 18/12/2026 (issue #100) et appliquée par la PR #101 : ce fichier
      interne ne fait que reprendre les montants validés, aucun montant nouveau.
- [x] IRVE 3,7 kW présente sur l'accueil, les services, les tarifs, le formulaire
      et les 14 pages villes.
- [x] Faits obsolètes retirés : « acompte 30 % », « 110 € », « vidéosurveillance »,
      « rayon prioritaire ».
- [x] Photos externalisées (`img/*.jpg`) : accueil 11,36 Mo → 1,52 Mo.
- [x] `sitemap.xml` (22 URLs), `llms.txt`, `llms-full.txt`, `feed.xml`, `robots.txt`,
      `ai.txt`, `humans.txt` alignés sur la v50.
- [x] 22 URLs resoumises à IndexNow, 404 personnalisée servie par OVH.

## Site : reste à faire

- [ ] Vérifier chaque trimestre que les 22 URLs du sitemap répondent en 200 et que
      les tarifs affichés correspondent toujours au barème ci-dessus.
- [ ] Ajouter des photos de chantier réelles dans les pages villes quand elles seront
      disponibles (aujourd'hui : `img/spots.jpg` et visuels communs).
- [ ] Compléter la fiche d'assurance dans les mentions légales (numéro de police et
      assureur) dès que l'attestation est à jour.
- [ ] Relancer `python scripts/gen_sitemap.py`, `python scripts/gen_llms.py` puis
      `python scripts/indexnow.py` après toute modification de contenu.

## Annuaires : reste à faire (bloqué sans navigateur connecté ni boîte mail)

- [ ] **Google Business Profile** (Place `889849708787266819`) : téléverser les 6 photos
      du dossier `presse\`, valider la description contenant l'IRVE 3,7 kW.
- [ ] **PagesJaunes / Solocal** (`pros/65643469`) : description, prestations IRVE et
      multi-services, photos.
- [ ] **Facebook** (`Ungélec`) : intro courte, présentation complète, première publication.
- [ ] **MonArtisan.info** (`82453310300027`), **MidElect** (`bunly-ung-ungelec-135091`),
      **tonchoix.fr**, **installateurelectrique.fr** : revendication des fiches
      (validation par e-mail).
- [ ] **annuaire-pro-electricien.fr** et **entreprises.lefigaro.fr** : demandes de
      correction par e-mail (adresse, SIRET 824 533 103 00027, téléphone, site).
- [ ] **mon-electricien.org** : correction gratuite uniquement, jamais l'offre payante.

Les textes prêts à coller et les procédures détaillées sont dans
`C:\Users\Bunly\Downloads\ungelec-photos\A-FAIRE.md`.

## Automatisation : un push = tous les sites à jour

Workflow `.github/workflows/deploy.yml`, déclenché à chaque push sur `main` :

1. envoi de tous les fichiers du site sur OVH par FTP (`scripts/deploy_ovh.py`) ;
2. contrôle de `pages.css`, `tarifs.html`, la page Saint-Denis-lès-Bourg,
   `sitemap.xml` et `robots.txt` en HTTP 200 ;
3. resoumission du sitemap à IndexNow (`scripts/indexnow.py`).

GitHub Pages se reconstruit automatiquement depuis la même branche `main` :
le miroir `progbun.github.io/ungelec` suit donc le dépôt sans action supplémentaire.

Identifiants FTP stockés uniquement dans les secrets chiffrés du dépôt
(`OVH_FTP_HOST`, `OVH_FTP_USER`, `OVH_FTP_PASSWORD`). Jamais dans le code.

Commandes utiles :

```powershell
gh run list --workflow deploy.yml          # état des déploiements
gh run watch                                # suivre le dernier en cours
gh workflow run deploy.yml                   # relancer à la main
python scripts/deploy_ovh.py                # envoi local sans passer par GitHub
```

## Règles

- Aucune dépense, aucun service payant, aucun abonnement.
- Aucun contenu client (TITAN) envoyé vers un modèle cloud.
- Pas de suppression de fichier distant par le script de déploiement : envoi seul.
