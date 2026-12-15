# Rollback de la migration `demandes_devis` (20261214)

## Ce que fait le rollback

`sql/20261214_rollback.sql` restaure l'etat du schema capture juste avant la
migration, a partir de l'instantane `private.dd_snapshot_20261214` :

- suppression des contraintes `dd_*` ajoutees ;
- suppression du declencheur `dd_dedup_10min_trg` et de la fonction
  `private.dd_dedup_guard()`, ainsi que de l'index `dd_dedup_10min` s'il existe ;
- suppression de la colonne `created_at` si elle n'existait pas avant ;
- restauration de la nullabilite colonne par colonne ;
- recreation a l'identique des politiques RLS, de l'activation de RLS et des
  droits de `anon` / `authenticated`.

Si l'instantane est absent, le script echoue immediatement (P0001) au lieu de
deviner : un rollback partiel serait pire que pas de rollback.

## Ce que le rollback ne fait pas

Il ne restaure pas les donnees. `private.demandes_devis_backup_20261214`
contient les lignes presentes au moment de la migration ; ecraser la table avec
cette copie effacerait les demandes recues depuis. Une restauration de donnees
est une decision separee, a prendre explicitement.

## Procedure

```bash
# 1. Snapshot de securite avant toute chose
pg_dump "$DATABASE_URL" -Fc -f backup-avant-rollback.dump

# 2. Rollback du schema
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f sql/20261214_rollback.sql

# 3. Verification
psql "$DATABASE_URL" -c "\d+ public.demandes_devis"
```

## Verification automatisee

`tools/pg_verify_migration.py` demarre un PostgreSQL local jetable, rejoue la
migration puis le rollback, et compare l'etat final (colonnes, nullabilite,
contraintes, index, politiques, RLS, droits) a l'etat initial. 17 controles,
code de sortie 0 seulement si tout passe. Rapport :
`docs/recette-migration-20261214.json`.
