# Politique de conservation et de purge — données du formulaire de devis

Dernière mise à jour : 2026-12-28. Base : art. 13 et 17 RGPD, minimisation (art. 5).

| Traitement | Données | Destination | Durée | Purge |
|---|---|---|---|---|
| Mail de préparation | champs du formulaire | contact@ungelec.fr (relayé Hotmail/Microsoft) | durée de la boîte de réception | manuel |
| Copie de secours serveur | champs + pièces jointes | disque OVH, **hors arbre web** (`/donnees-hors-web`), jamais servi par le web | 12 mois | automatique (routine horaire dans envoi-devis.php, purge des fichiers et dossiers > 12 mois) |
| Journal technique | référence, champs, date, IP hachée (sha256, jamais l'IP brute) | fichier jsonl hors arbre web | 12 mois | automatique (même routine) |
| Table taux de dépôt | sha256(IP) + horodatages | depot.json hors arbre web | 1 heure glissante | automatique |
| Fiche lead | champs du formulaire (sans UA ni referer) | Supabase Inc. (États-Unis), écriture seule (RLS) | 12 mois | purge régulière par le responsable |
| Logs Apache OVH | IP, user-agent | OVH | paramétrage du plan | selon configuration OVH |

- Aucune copie des données à caractère personnel n'est stockée dans l'arbre public `/www`.
- Les demandes sans suite et leurs pièces sont effacées 12 mois après le dernier échange ;
  les devis acceptés suivent les durées contractuelles (politique de confidentialité du site).
- La purge automatique conserve la preuve des envois (horodatage) dans le journal jusqu'à 12 mois.
