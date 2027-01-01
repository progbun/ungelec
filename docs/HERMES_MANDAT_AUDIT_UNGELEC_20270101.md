# Mandat Hermes — correction intégrale UNGÉLEC.fr

**Date de référence : 1er janvier 2027 — propriétaire : Bunly Ung.**  
Objectif impératif : corriger, tester et vérifier en ligne chacune des 57 anomalies de l'audit, y compris les régressions découvertes pendant la recette. Ne pas s'arrêter à un rapport ni déclarer une anomalie résolue sans preuve. Budget externe : 0 €. Ne jamais modifier les prix validés arbitrairement.

## 0. Reprise, environnement et sécurité

1. Vérifier `git status`, remotes, HEAD, branches, PR ouvertes et workflows. Dépôt source production identifié : `progbun/ungelec` (main déclenche le déploiement OVH). Baseline audit : `06140cd48795f22018ccf42b9d02f6129e9ade21`. Reprendre `fix/audit-integral-20270101` / PR #144 et ses commits ; si main a avancé, rebaser ou fusionner proprement sans écraser un changement concurrent. Le dépôt privé `progbun/site-new` contient des prototypes et un assistant métier : vérifier les divergences et appliquer seulement les corrections effectivement pertinentes à ce périmètre, sans écraser les prototypes ni exposer des données privées.
2. Capturer sitemap et pages publiques réelles à https://ungelec.fr/ ; établir inventaire local/OVH à SHA-256, codes HTTP, canonical, liens, en-têtes HTTP, console JS, mobile et desktop. Inclure 38 URL du sitemap, pages techniques, données structurées, formulaires, scripts, générateurs, previews noindex et fichiers llms. Ne pas faire d'analyse intrusive. Aucun message, lead, email ou SMS fictif en production ; tests de formulaires sur mocks/staging, données synthétiques.
3. Lire les règles tarifaires ci-dessous et les preuves de l'audit. Tenir un registre versionné (ID A01–A57, statut TODO/IN_PROGRESS/FIXED/VERIFIED/BLOCKED, fichiers, avant/après, commande, résultat, commit, preuve HTTP, risque, responsable). Conserver le travail après chaque lot. Relancer automatiquement le prochain lot si un modèle sature ; confier les vérifications déterministes aux scripts/outil local, le raisonnement juridique ou multifichiers à un modèle fiable, sans paralléliser les écritures sur les mêmes fichiers. Codex/OpenCode peuvent reprendre la branche à partir du registre et du dernier commit. Ne pas prétendre avoir exécuté un outil sans résultat réel.
4. Ne toucher ni secrets, ni données personnelles de clients, ni RLS production sans autorisation et sauvegarde ; ne pas créer de service payant. Ne pas désactiver les contrôles ni affaiblir un test pour rendre le CI vert. Si une information manque (assurance, qualification, médiateur, traitement RGPD réel), continuer toutes les autres tâches, marquer BLOCKED et demander la preuve précise. Une formulation prudente ne dispense pas de la preuve administrative. 
5. Préserver identité visuelle, logo, animations interactives, galerie, formulaire multi-canal, carte et pages SEO ; maintenir anciens fragments et URL redirigés. Ne pas inventer d'avis, de réalisations, d'assurance, de certifications ni de qualification. 

## 1. Référentiel commercial à appliquer partout

| Règle | Valeur |
|---|---|
| Electricité au temps passé | 70 €/h au prorata, aucun minimum |
| Petit bricolage/multiservices | 50 €/h au prorata, minimum 95 € par visite à une même adresse, déplacement compris |
| Recherche de panne électrique | 135 € jusqu'à 2 h sur place, puis 70 €/h au prorata du temps réel supplémentaire, après accord |
| Pose seule standard sur point existant | 95 € premier point, puis 55 € chaque point supplémentaire même visite/adresse ; hors fournitures |
| Fourni-posé standard | Dès 110 €/point, sans dégressivité ; prix final confirmé par devis |
| Déplacement | 0 à 30 km inclus : 0 € ; >30 à 40 km inclus : 25 € ; >40 à 50 km inclus : 45 € ; >50 km : sur devis |
| Méthode | itinéraire routier le plus court sans autoroute, aller simple depuis centre de Malafretaz, montant couvrant l'aller-retour ; un seul déplacement par visite |
| Min bricolage | moteur existant et recette : max(95 €, total prestations + déplacement) pour visite comprenant du bricolage ; ne jamais additionner 95 € et déplacement une seconde fois. En visite mixte, valider avec Bunly la répartition contractuelle ; pas de minimum pour visite exclusivement électrique. |
| TVA | Prix nets, « TVA non applicable — article L. 233-3 du CIBS » à compter du 01/01/2027 ; tenir compte des dispositions transitoires pour documents historiques ; aucun taux/TTC ajouté aux prix nets. |
| Recharge | prise renforcée fournie-posée dès 699 €, 5 m inclus ; au-delà devis ; pose seule borne compatible fournie par client dès 650 €, 5 m inclus, 12 €/m supplémentaire en cheminement simple ; fourni-posé borne sur devis ; tableau/cheminement complexe, protections particulières sur devis |
| Fourreau | 169 € jusqu'à 1 h 30 pour recherche ; 249 € TOTAL jusqu'à 2 h pour repérage + débouchage simple réalisable ; si impossible, seul 169 € ; fourreau privatif accessible, aucun terrassement ni réseau public |
| Autres | devis gratuit, fournitures explicites, accord écrit avant supplément ; ne pas inventer un prix pour une prestation non chiffrée |

Tests à prouver : 30 min électricité 35 € à 10 km ; 1 h électricité 70 € ; 1 h 15 87,50 € ; 30 min électricité 60 € à 35 km ; 1 h bricolage à 10 km ou 35 km 95 € ; 2h panne 135 €, 2h15 152,50 €, 2h30 170 €, 3h 205 €, 4h 275 € (hors déplacement) ; sans accord, total partiel 135 € ; distances 30, 30,01, 40, 40,01, 50, 50,01 ; quantité prise 1/2/3/5 = 95/150/205/315 €.

## 2. Matrice intégrale (57 anomalies)

### Tarifs et devis — priorité bloquante
- [ ] **A01** Panne : supprimer « heure supplémentaire entamée » dans HTML, moteur Python, assistants, FAQ, JSON-LD, scripts et tests ; calcul Decimal au prorata.
- [ ] **A02** Aucun minimum électrique ; supprimer le complément de 95 € qui s'appliquait même à l'électricité dans `tools/devis_moteur.py` ; tests des petites durées.
- [ ] **A03** Minimum bricolage 95 € déplacement compris, calcul de visite unique expliqué avec exemple 35 km ; distinguer visite mixte si nécessaire et faire valider, ne pas facturer deux fois.
- [ ] **A04** Accueil petit bricolage : ne pas afficher « dès 45 € » comme prix d'une visite ; 45 € peut rester prix unitaire avec minimum visible.
- [ ] **A05** « dès 110 € » fourni-posé, non prix fixe garanti ; aucun tarif dégressif ; prix min dans données structurées.
- [ ] **A06** Distinguer main-d'œuvre et fournitures dans toutes les offres, y compris pose seule IRVE ; devis écrit avant supplément.
- [ ] **A07** Assistance informatique : sur devis ; confirmer avec Bunly si minimum multiservices s'applique et expliciter, sans inventer taux.
- [ ] **A08** Recharge : afficher les deux prix de départ 650/699 € avec libellés, pas un « dès 699 € » global.

### Recharge/IRVE — priorité réglementaire et sécurité
- [ ] **A09** Ne pas présenter bridage réglable comme preuve automatique d'éligibilité : offre maison individuelle privée monophasée, puissance totale maximale 3,7 kW, hors copropriété/voirie. Valider D.353-2, matériel et qualification d'entreprise ; formation P1/P2 ≠ qualification. Une puissance nominale supérieure exige validation documentée avant toute exception ; sinon refus. Ne jamais annoncer une installation 7,4 kW.
- [ ] **A10** Retirer contradiction 20 m de câble compris : 5 m uniquement dans les deux prix de départ.
- [ ] **A11** 12 €/m seulement pose seule de borne en tracé simple ; prise au-delà de 5 m sur devis ; borne fournie-posée sur devis.
- [ ] **A12** Préciser appareil fourni par le client pour 650 €, fourniture de borne exclue ; distinguer protections et câble inclus selon devis.
- [ ] **A13** Prise 16 A nominale ≠ courant de charge systématiquement 16 A ; dépend matériel, chargeur et véhicule, aucune garantie de vitesse.
- [ ] **A14** Retirer « circuit prévu pour 32 A » générique incompatible avec périmètre annoncé ; dimensionnement par étude, notice et normes.
- [ ] **A15** Retirer tableau section de câble prescriptif et chute de tension garantie sans limite ; ne pas donner sections ou protections universelles ; étude réelle à faire.
- [ ] **A16** Autonomie : exemple explicite à 3,3 kW utiles et 15/20 kWh/100 km = environ 22/16 km/h, soit 175/130 km en 8 h ; pas d'affirmation automatique « 200 km/jour ».
- [ ] **A17** Câble attaché, protections intégrées, programmation, délestage dépendent du modèle, vérifier la documentation.
- [ ] **A18** Normes à date : NF C 15-100-7-722 et AFIR 2025/656 annexe II 2.1.3, EN ISO 15118-20:2022 modes 3/4, EN IEC 61851-1:2019 mode 2 ; ne pas imposer de remplacement rétroactif d'une borne existante. 
- [ ] **A19** Remplacer référence périmée décret 2017-26 par article D.353-2 Code de l'énergie pour qualification ; ne pas promettre conformité avant contrôle. Vérifier éligibilité du matériel à date de pose, pas seulement date du devis ; empêcher le moteur de contourner par date manquante ou format invalide.

### Carte, déplacement et UX
- [ ] **A20** Permissions-Policy geolocation=(self), conserver caméra/micro désactivés ; tester consentement accordé/refusé, adresse manuelle, délai API, mobile, pas de collecte cachée.
- [ ] **A21** Distances locales : centre Mâcon proche de 30 km (audit carte ~29,87), Bourg ~16,39 ; publier estimation et vérification adresse, pas garantie commune entière. Vérifier toutes les communes.
- [ ] **A22** CTA « Vérifier ma commune » vers /zone.html, non carte de visite ; garder QR/NFC.
- [ ] **A23** Algorithme distance aller simple sans autoroute, centre Malafretaz, forfait aller-retour, limites inclusives exactes ; pas de calcul à vol d'oiseau pour tarif définitif. Vérifier arrondis près de 30/40/50.

### Mentions légales
- [ ] **A24** Mention TVA CIBS partout (HTML, métadonnées, JSON-LD, llms, moteurs, générateurs, modèles de nouveaux devis/factures). Ne pas altérer les historiques ; vérifier régime transitoire et la date d'émission.
- [ ] **A25** Harmoniser mentions inline/standalone ; hébergeur OVH, adresse et téléphone 1007 / +33 9 72 10 10 07, vérifier coordonnées actuelles.
- [ ] **A26** Médiateur CM2C : adresse, lien, modalités, affiliation réelle à prouver. Ne pas inventer une adhésion.
- [ ] **A27** RC Pro/décennale : vérifier attestations signées, territoire, activités, dates et obligations de mentions sur devis ; ne pas annoncer un contrat non souscrit. Sans preuve, ne pas proposer/engager les interventions qui exigent couverture.
- [ ] **A28** EI RNE (justificatif RNE, Kbis seulement si applicable), identité SIREN/SIRET et coordonnées vérifiées.

### Formulaires, RGPD et confirmation
- [ ] **A29** Politique : téléphone et email obligatoires actuellement, prénom facultatif, commune, prestation, besoin ; aligner écrans, validation JS/PHP/SQL, champs réellement requis. Ne rendre un champ facultatif qu'après validation cohérente de bout en bout.
- [ ] **A30** Supprimer champ « urgence » fictif des mentions ; pas de donnée non collectée.
- [ ] **A31** Décrire prénom au lieu de nom obligatoire pour formulaire public ; distinguer pro.
- [ ] **A32** Conservation : 12 mois demandes sans suite/fiches de suivi et sauvegarde/journal selon politique ; durées comptables/contrats légales, purge réelle prouvée, pas de promesse fausse.
- [ ] **A33** Prestataires et finalités : OVH, Microsoft (redirection Hotmail), WhatsApp (lien texte), Supabase (fiche après confirmation), IGN (adresse/coordonnées), autres réellement appelés ; vérifier DPA, régions, transferts et garanties. Base précontractuelle/contrat, intérêt légitime et obligation légale selon traitement ; droits, CNIL, responsable.
- [ ] **A34** Supabase doit retourner état HTTP et afficher échec, pas d'erreur silencieuse ; message canal externe distinct de stockage. Tester 201/204, 400, 403, 429, 500, réseau coupé, double clic, fermeture du dialogue ; pas de lead avant confirmation.
- [ ] **A35** Champ origine : actuellement dans message externe mais pas table ; choix conservateur = l'annoncer comme transmis uniquement dans le message et exclure explicitement du lead. Si Bunly veut reporter l'origine en base, migration SQL/validation/RGPD et preuve autorisées d'abord.
- [ ] **A36** Pièces jointes : WhatsApp à joindre manuellement, mail brouillon .eml ou ajout manuel, pas de promesse d'envoi automatique ; test type/taille et noms.
- [ ] **A37** `merci.html` direct ne confirme rien ; statut de réception réel uniquement si endpoint a enregistré / envoyé avec résultat démontré. Confirmation utilisateur ≠ réception.
- [ ] **A38** Espace Pro PHP : mock transport, tester validation, spam, pièces, réponse positive/négative, sauvegarde hors web et accusé sans fuite ; pas de faux contact réel.
- [ ] **A39** Enlever « aucune donnée transmise à un service tiers » du pro ; expliquer prestataires et confidentialité, vérifier consentement/collecte minimale.

### Périmètres des prestations et sécurité
- [ ] **A40** Domotique : configuration existante vs création/modification électrique séparée et sur étude.
- [ ] **A41** Interphones/caméras : équipement existant vs installation câblée complète sur étude ; filmer uniquement espaces autorisés, pas de garantie contre intrusions.
- [ ] **A42** Assistance informatique : configuration/accompagnement vs réparation matérielle ; activités additionnelles uniquement si déclarées, assurées et confirmées. Ne pas demander mots de passe.
- [ ] **A43** Fourreau : recherche (non garantie de localisation) et débouchage seulement si faisable ; 249 € total, jamais 169+249.
- [ ] **A44** Conseils fibre : terrassement hors périmètre, orienter professionnel compétent ; aide ASP sous conditions et échéance à confirmer, pas de promesse d'aide.
- [ ] **A45** Distinguer remplacement simple ampoule (bricolage possible) et installation/modification de circuit (électricité).
- [ ] **A46** Petit bricolage : exclure travaux spécialisés réglementés hors compétence/assurance, confirmer périmètre de plomberie, serrurerie, menuiserie et électroménager ; sans inventer attestation.
- [ ] **A47** Danger électrique : s'éloigner, 18/112 en cas de danger immédiat ; couper le général seulement accessible sans s'exposer ; pas de manipulation dangereuse.
- [ ] **A48** Revoir calculateurs/sections techniques et animations : illustratifs, pas de dimensionnement ni de conformité garantie ; tests visuels et sécurité.

### Cohérence globale, SEO et qualité rédactionnelle
- [ ] **A49** Navigation principale vers pages canoniques (header/footer harmonisés via générateur) ; CTA devis vers /#contact ; conserver fragments historiques et animations.
- [ ] **A50** FAQ canonique, contenu visible/JSON-LD et FAQ historique synchronisés ; créer garde automatique.
- [ ] **A51** JSON-LD : prix de départ minPrice, éviter prix fixe 110 ; FAQ exacte, identité cohérente ; validation JSON + schema.
- [ ] **A52** `llms.txt`, `llms-full.txt`, `live-llms-full.txt` alignés, générés de façon idempotente ; ne pas indexer pages techniques ni exposer docs internes.
- [ ] **A53** Locales : contenu réellement utile et spécifique, sans chantiers inventés ni promesse de présence ; expliquer l'estimation adresse par adresse.
- [ ] **A54** Liens locaux : ne pas promettre un détail de distance absent ; lier le calculateur zone exact ; pas de lien mort, chaine 301 inutile ou canonical contradictoire.
- [ ] **A55** Galerie « six photos » plutôt que six chantiers distincts sans preuve ; tests navigation clavier/swipe/fermeture.
- [ ] **A56** Sitemap : ne pas fixer lastmod du jour à toutes les URL ; date vérifiée par page ou omettre ; 38 URL indexables sans 404/noindex.
- [ ] **A57** Actualiser guides datés 2026 vers historique / 2027 après vérification officielle. Crédit d'impôt et Advenir sans promesse, aide fibre ASP vérifier conditions/date. Corriger orthographe « J'interviens », « une aiguille », « européenne », doublons Google et « réglable réglée », harmoniser Je/UNGÉLEC, réduire répétitions et le contenu d'avis interne (pas de suppression d'avis authentique). 

## 3. Sources officielles à revalider au jour de publication

- CIBS : https://www.legifrance.gouv.fr/codes/id/LEGIARTI000054524578/2027-01-01 ; ordonnance 2025-1247 https://www.legifrance.gouv.fr/loda/id/JORFTEXT000053091516 ; facturation https://entreprendre.service-public.gouv.fr/vosdroits/F23208
- Energie/qualification : https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000049851527 ; AFIR https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX:32025R0656
- Obligations site : https://entreprendre.service-public.gouv.fr/vosdroits/F37351 ; médiation : https://entreprendre.service-public.gouv.fr/vosdroits/F33338 ; CNIL https://www.cnil.fr/fr/adresser-une-plainte
- Fibre : https://www.asp.gouv.fr/actualites/aide-au-raccordement-la-fibre-deposez-votre-demande-avant-le-31-janvier-2027 ; crédit d'impôt/advenir : F35578 et le site officiel Advenir, revalider critères.
- Sécurité électrique : vérifier sources officielles d'urgence et notices fabricant ; normes via documentation officielle/accès autorisé ; ne pas extrapoler.

## 4. Recette et publication

- Exécuter `python -m unittest discover -s tests -p 'test_*.py' -v`, `python tools/check_prices.py`, `python scripts/gen_redirects.py --check`, `python scripts/gen_layout.py --check`, `python scripts/verif_confidentialite.py`, `python scripts/gen_sync_content.py --check`, `node tests/test-lead-status.cjs`, `python scripts/audit_jsonld.py` (voir options), `php -l envoi-devis.php` si PHP disponible, `node --check supabase-leads.js`, générateurs rejoués deux fois sans écart. Ajouter tests de non-régression pour chaque correction pertinente ; ne jamais falsifier les fixtures.
- Playwright local sur Chromium desktop/mobile : menus, navigation, 38 pages, 7 animations, carte adresse et géolocalisation consentie/refusée, boutons contact, formulaire mocké POST/échecs, EML, honeypot, galerie, navigation clavier et responsive. Les tests existants de refus Supabase contactent la production : ne pas les lancer sans environnement et autorisation adaptés ; privilégier mocks, aucune création de ligne de test réelle. Vérifier la PHP en transport simulé.
- Vérifier les textes et prix visibles (inclure HTML entities, espaces insécables, métas, JSON-LD) ; vérifier les liens y compris CTA, redirections, robots, sitemap ; vérifier scripts console et erreurs réseau. S'assurer que les générateurs ne réintroduisent pas les anomalies.
- Commit par lot cohérent ; ouvrir PR vers main et suivre CI. Une fusion sur main déclenche OVH : fusionner seulement si contrôles requis verts et blocages métier/légaux résolus ou exclus de la mise en ligne. Faire sauvegarde OVH vérifiée avant transfert, sans exposer de secrets. Vérifier contenu réellement servi, SHA ou version, absence de cache périmé, en-têtes, codes et parcours. Préparer rollback vérifié si régression. Ne pas annoncer déploiement sans preuve.
- Mettre à jour registre des 57 anomalies, compteurs vérifiés (et non simplement corrigés), commit/PR, résultats bruts, anomalies restantes et décisions demandées. Documenter les sources et toute hypothèse. Si une tâche nécessite un humain, continuer les autres sans la masquer. Fin uniquement lorsque 57/57 ont une preuve ou un blocage explicite justifié et qu'un nouveau crawl ne trouve plus d'incohérence.

## 5. État de reprise de la branche — 01/01/2027

Les corrections ont été préparées dans trois lots. La première publication GitHub a été vérifiée sur chaque blob ; la PR #144 reste brouillon. État des preuves locales après le troisième lot : 137 tests Python, 99 contrôles tarifaires, 7 contrôles de confidentialité et 7 réponses HTTP/réseau Supabase simulées verts. 46 headers/footers harmonisés, 38 URL sitemap ; les 38 pages locales ont été analysées par un parseur HTML : zéro lien/asset interne manquant, canonical attendu pour chacune, 39 blocs JSON-LD parseables, zéro ID dupliqué. Ceci ne prouve pas encore la recette OVH/mobile. Les scripts de test ne soumettent aucune demande client réelle. Playwright local : navigateur système incomplet, téléchargement refusé ; la recette navigateur et la recette PHP/OVH sont à exécuter sur un environnement disposant des outils. N'utiliser ni une fausse preuve de navigateur ni une déclaration automatique de réussite.

Les points corrigés dans le code doivent encore être acceptés avec des preuves réelles, pas cochés sur la base de cette mention. Priorités bloquantes : attestations RC/décennale, rattachement médiateur, conditions qualification et matériel, contrats/garanties RGPD et purge, règles appliquées en visite mixte, confirmation du périmètre informatique. Le moteur de devis nécessite maintenant une éligibilité IRVE documentée, une puissance nominale <=3,7 kW, un cheminement simple confirmé pour chiffrage automatique, et une justification ISO pour pose nouvelle en 2027 ou date de pose absente. Ne pas contourner ces contrôles ; l'exception éventuelle pour une borne plus puissante doit être étudiée hors chiffrage automatique. 
