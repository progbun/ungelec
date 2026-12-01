# Aperçu UNGÉLEC V3 sur Render

Utiliser exclusivement le site statique de prévisualisation, sans domaine personnalisé.
Lien de lancement : https://render.com/deploy?repo=https://github.com/progbun/ungelec/tree/refonte-v3-validation-20261201

Vérifier le coût affiché (0 € dans les quotas gratuits) avant de valider.
Le build sélectionne seulement les pages et ressources publiques ; les identifiants de formulaire, les fichiers internes et la vérification Google ne sont pas copiés. Le formulaire reste en simulation hors domaine officiel. Les pages et les en-têtes HTTP demandent la non-indexation ; ce n'est pas un contrôle d'accès. Pas de déploiement automatique sur les prochains commits.

Les tests Chromium du commit bab80e5 ont réussi : 240 cas, 24 pages, cinq largeurs et deux thèmes, zéro erreur (run 46629766706).
La configuration Render et l'URL effective restent à vérifier après création du service.
