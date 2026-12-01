# UNGÉLEC V3 — brouillon de validation

Ne pas fusionner ni déployer avant accord explicite.

Accueil, tarifs, accessibilité, formulaire en simulation hors domaine officiel, confidentialité et sitemap revus. Décision du propriétaire du 1er décembre 2026 : suppression du minimum général de 110 € ; tarifs unitaires inchangés. Photos envoyées séparément (capacité du prestataire non vérifiée).

NO-GO : attestations d’assurance, médiateur désigné (nom, adresse, site), hébergeur, périmètre assuré et qualifications, mode de calcul des déplacements, cohérence des pages locales et textes IA, photos et avis authentiques. Tester sur mobile et ordinateur, clavier, Lighthouse, DNS/HTTPS, Search Console, réception réelle du formulaire avec autorisation. Aucun test de réception réel effectué.

Sources : https://entreprendre.service-public.gouv.fr/vosdroits/F33338 ; https://entreprendre.service-public.gouv.fr/vosdroits/F37351 ; https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap


## V3.1 — contrôle réglementaire et responsive (1er décembre 2026)
- Barème TTC centralisé et accessible depuis l'accueil ; prix inchangés, gratuité du devis reprise de llms.txt. Décompte du temps et mode de calcul du trajet à confirmer, pas de règle inventée.
- Acompte soumis aux règles de conclusion du contrat ; vérifier notamment droit de rétractation et interdiction de paiement pendant sept jours pour les contrats hors établissement sauf exceptions (Code consommation L221-10). Aucun paiement en ligne.
- Notice RGPD : base précontractuelle, champs nécessaires et facultatifs, destinataires, droits. Durées et transferts à confirmer avec le responsable du traitement.
- Identité graphique conservée. Breakpoints 640, 900 et 1100 px ; éviter double barre mobile, améliorer lisibilité et navigation clavier.
- Tests navigateur automatisés : voir workflow de validation, artefact de captures et rapport. Ne jamais confondre tests préparés et tests effectivement réussis.
- NO-GO inchangé : justificatifs, conditions tarifaires, conformité des contenus sur toutes les pages, vérification du domaine et réception réelle, validation du propriétaire.

Références : https://www.legifrance.gouv.fr/loda/article_lc/LEGIARTI000033959889 ; https://entreprendre.service-public.gouv.fr/vosdroits/F37351 ; https://www.cnil.fr/fr/exemples-de-formulaire-de-collecte-de-donnees-caractere-personnel

## V3.2 — conversion et estimation
- Estimateur pour sept prestations simples, avec déplacement selon barème inchangé (minimum général supprimé ensuite par décision du propriétaire). Pas de calcul au-delà de 50 km ni de collecte. Prix et règles restent à confirmer par le propriétaire.
- Formulaire : aide contextuelle et préremplissage du besoin depuis l'estimateur, sans donnée personnelle dans l'URL.
- Génération du texte IA à partir du contenu principal, sans répéter navigation/pied de page ; liste des 14 communes complétée. Fichier llms-full.txt généré dans les preuves CI puis par le workflow existant à la publication, pas de garantie de visibilité.
- Nouveaux tests navigateur : estimation 115/85/100/160/130 €, distance hors barème, changement d'aide. Le résultat du nouveau commit doit être vérifié.
- Galerie réelle : en attente de photos autorisées ; aucune réalisation ni qualification inventée. Automatisation devis : pas de transmission à un nouvel outil sans validation du traitement des données. Mesures Lighthouse, tests de réception réels et vérifications réglementaires restent nécessaires.

## V3.2 — correction tarifaire validée le 1er décembre 2026
Suppression du minimum général de 110 € à la demande du propriétaire. Les prix unitaires existants et les frais de déplacement sont conservés, notamment le remplacement de prise/interrupteur à partir de 110 €. Estimateur : étagère dès 85 € (115 € avec déplacement de 30 €), meuble dès 100 €. Les modalités exactes de facturation horaire restent à confirmer. Les 14 pages locales ont été contrôlées : aucune mention du minimum général. Relancer la CI et ne pas publier sur le site officiel sans validation.
