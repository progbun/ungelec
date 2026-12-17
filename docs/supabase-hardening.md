# Durcissement du formulaire de devis (Supabase)

Constat du 2026-12-14 sur la base de production :

| Test | Resultat brut | Interpretation |
|---|---|---|
| `POST {}` sur `/rest/v1/demandes_devis` | `201` | la table accepte une ligne totalement vide |
| `GET` anonyme | `401` | la lecture est deja fermee, c'est le point positif |

Une ligne vide suffit a polluer le suivi commercial, et un robot peut en
envoyer des milliers : le quota gratuit Supabase saute, puis les vraies
demandes se melangent au bruit. Trois verrous sont ajoutes.

## 1. Garde-fou cote navigateur (livre dans cette branche)

- Champ piege `site_web`, invisible (`left:-9999px`), hors tabulation
  (`tabindex="-1"`), jamais rempli par un humain.
- S'il est rempli, `index.html` abandonne sans indice : aucune insertion,
  aucune messagerie ouverte.
- Cout : zero infrastructure, zero dependance.

## 2. Validation cote client (deja en place, PR #70)

`supabase-leads.js` borne les longueurs (prenom 120, besoin 5000, etc.) et
exige telephone, besoin, commune. Ce n'est pas une protection : un appel
direct a l'API contourne le script.

## 3. Contraintes en base (SQL fourni, a appliquer)

`sql/20261214_demandes_devis_hardening.sql`, en une transaction :

- `not null` sur `telephone`, `besoin`, `commune` + interdiction des chaines
  uniquement faites d'espaces ;
- longueurs maximales identiques a `supabase-leads.js` ;
- formes plausibles : telephone (8 a 20 caracteres utiles) et e-mail ;
- RLS : insertion anonyme autorisee, `select`/`update`/`delete` revoques ;
- sauvegarde prealable dans `demandes_devis_backup_20261214` (a garder 30 j).

Recette prevue apres migration : une insertion valide en 201, six refus en
`23502`/`23514`, `select` anonyme a 0 ligne, `update`/`delete` a 0 ligne
affectee. Le rollback complet est ecrit en fin de fichier.

## 4. Validateur serveur de reference

`tools/validate_lead.py` reproduit les contraintes SQL cote code, pour un
endpoint (PHP ou Python) qui prendra le relais de l'insertion navigateur.
`tests/test_validate_lead.py` le prouve : 20 demandes valides acceptees,
20 demandes invalides refusees avec un motif, et les motifs ne contiennent
jamais la valeur refusee.

```
python -m unittest tests.test_validate_lead -v   # 3 tests, 46 cas
```

## Etat de livraison

- [x] Honeypot + recette Playwright (3 tests, voir `tests/lead-honeypot.spec.js`)
- [x] Migration SQL redigee, sauvegarde et rollback inclus
- [x] Validateur serveur + 40 cas de recette
- [x] Migration appliquee en production le 2026-12-16 (projet
      `eogxfiacbvohferjwfif`) : 60 lignes non conformes deplacees dans
      `private.dd_anomalies_20261214`, 1 lead reel conserve.
- [x] Recette rejouee contre l'API en production (12/12)
- [ ] Endpoint serveur qui remplace l'insertion navigateur : a decider
      (PHP sur l'hebergement actuel, ou Edge Function Supabase).

## Recette de production (2026-12-16)

Insertion anonyme (`anon`) contre `POST /rest/v1/demandes_devis` :

| Cas | Attendu | Obtenu |
| --- | --- | --- |
| Demande valide | 201 | 201 |
| Commune vide | 400 `dd_commune` | 400 `dd_commune` |
| Besoin vide | 400 `dd_besoin` | 400 `dd_besoin` |
| Prenom 71 caracteres | 400 `dd_len_prenom` | 400 `dd_len_prenom` |
| E-mail invalide | 400 `dd_email` | 400 `dd_email` |
| Besoin 1501 caracteres | 400 `dd_len_besoin` | 400 `dd_len_besoin` |
| Secteur 121 caracteres | 400 `dd_len_secteur` | 400 `dd_len_secteur` |
| Doublon meme telephone < 10 min | 409 | 409 |
| `SELECT` anonyme | 401 | 401 (42501) |
| `UPDATE` anonyme | 401 | 401 (42501) |
| `DELETE` anonyme | 401 | 401 (42501) |

Cablage du site en production : depuis `https://ungelec.fr/`, le `submit` du
formulaire declenche bien `POST /rest/v1/demandes_devis` (ligne creee puis
supprimee apres verification). Les lignes de recette ont ete purgees ; la table
ne contient que des demandes reelles.

Note d'execution : `private.dd_anomalies_20261214.id` est une colonne
`GENERATED ALWAYS`. La copie des identifiants d'origine exige
`overriding system value` (et la suppression de l'identite sur la table
d'anomalies), sinon PostgreSQL refuse l'`INSERT`.

