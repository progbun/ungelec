# Procédure de maintenance SEO — ungelec.fr (gratuite, manuelle)

## 1. Contrôle hebdomadaire (2 min)
```
python ops/suivi-seo-ungelec.py
python C:/Users/Bunly/AppData/Local/hermes/skills/web/seo-indexation-audit/scripts/audit_indexability.py https://ungelec.fr
```
Tout « OK / sain » → rien à faire. Une ligne « ANO » → ouvrir une issue sur site-new.

## 2. Après chaque modification de contenu
- Mettre à jour `index.html` / pages villes ET `llms-full.txt` (miroir LLM) dans le même commit.
- Vérifier sitemap.xml contient encore 22 URLs (ou + si nouvelles pages).
- CI + test prod : `curl -s https://ungelec.fr/llms-full.txt | grep -c "<nouveau slug ou phrase>"`.

## 3. Fiche Google (GBP) — à faire PAR l'opérateur (gratuit)
- business.google.com : nom « UNGÉLEC », lien https://ungelec.fr, NAP identique au site, photos, catégorie Électricien.
- Répondre aux avis depuis la fiche (sans les inventer).

## 4. IndexNow / Bing
- Clé IndexNow déjà prévue (branche `indexnow-20261126`). Après chaque déploiement majeur, pinger Bing via IndexNow si la clé est en prod.

## 5. Fiches annuaires
Suivre la liste validée (voir issue site-new #2, section annuaires). Jamais de contenu inventé dans une fiche.
