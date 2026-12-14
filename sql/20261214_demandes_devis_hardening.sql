-- Durcissement de public.demandes_devis
-- Constat du 2026-12-14 : POST {} renvoyait 201, la table acceptait des lignes vides.
-- Objectif : refuser toute ligne inexploitable, borner les longueurs, garder
-- l'insertion anonyme mais rien d'autre.
-- Procedure : sauvegarde -> migration -> recette -> (rollback si echec).

begin;

-- 1. Sauvegarde de l'etat avant contraintes (a conserver 30 jours).
create table if not exists public.demandes_devis_backup_20261214 as
  select * from public.demandes_devis;

-- 2. Colonnes obligatoires, alignees sur le formulaire valide.
alter table public.demandes_devis alter column telephone set not null;
alter table public.demandes_devis alter column besoin    set not null;
alter table public.demandes_devis alter column commune   set not null;

-- 3. Chaines vides interdites + longueurs maximales (miroir de supabase-leads.js).
alter table public.demandes_devis
  add constraint dd_telephone_not_blank check (btrim(telephone) <> ''),
  add constraint dd_besoin_not_blank    check (btrim(besoin) <> ''),
  add constraint dd_commune_not_blank   check (btrim(commune) <> ''),
  add constraint dd_len_prenom      check (prenom      is null or char_length(prenom)      <= 120),
  add constraint dd_len_telephone   check (char_length(telephone) <= 40),
  add constraint dd_len_email       check (email       is null or char_length(email)       <= 200),
  add constraint dd_len_commune     check (char_length(commune) <= 200),
  add constraint dd_len_secteur     check (secteur     is null or char_length(secteur)     <= 200),
  add constraint dd_len_prestation  check (prestation  is null or char_length(prestation)  <= 200),
  add constraint dd_len_materiel    check (materiel    is null or char_length(materiel)    <= 200),
  add constraint dd_len_besoin      check (char_length(besoin) <= 5000),
  add constraint dd_len_creneau     check (creneau     is null or char_length(creneau)     <= 200),
  add constraint dd_len_page        check (page        is null or char_length(page)        <= 300),
  add constraint dd_len_referer     check (referer     is null or char_length(referer)     <= 500),
  add constraint dd_len_user_agent  check (user_agent  is null or char_length(user_agent)  <= 500);

-- 4. Telephone plausible : 8 a 20 caracteres utiles (chiffres, espaces, +, ., -, /).
alter table public.demandes_devis
  add constraint dd_telephone_shape
  check (telephone ~ '^[0-9+(][0-9 +./()-]{7,24}$');

-- 5. E-mail plausible s'il est fourni.
alter table public.demandes_devis
  add constraint dd_email_shape
  check (email is null or email ~ '^[^@[:space:]]+@[^@[:space:]]+\.[A-Za-z]{2,}$');

-- 6. RLS : insertion seule, aucune lecture/modification/suppression anonyme.
alter table public.demandes_devis enable row level security;

drop policy if exists demandes_devis_insert_anon on public.demandes_devis;
create policy demandes_devis_insert_anon on public.demandes_devis
  for insert to anon, authenticated with check (true);

revoke all on public.demandes_devis from anon, authenticated;
grant insert on public.demandes_devis to anon, authenticated;

commit;

-- Recette (a executer ensuite, chaque bloc doit produire le resultat indique) :
--   insert valide                                        -> 201
--   insert sans telephone / besoin / commune             -> 23502 (not null)
--   insert avec besoin = '   '                           -> 23514 (check)
--   insert avec telephone = 'abcde'                      -> 23514 (check)
--   select * from demandes_devis                         -> 0 ligne pour anon (RLS)
--   update / delete                                      -> 0 ligne affectee
--
-- Rollback :
--   begin;
--   drop policy if exists demandes_devis_insert_anon on public.demandes_devis;
--   alter table public.demandes_devis
--     drop constraint if exists dd_telephone_not_blank,
--     drop constraint if exists dd_besoin_not_blank,
--     drop constraint if exists dd_commune_not_blank,
--     drop constraint if exists dd_len_prenom,
--     drop constraint if exists dd_len_telephone,
--     drop constraint if exists dd_len_email,
--     drop constraint if exists dd_len_commune,
--     drop constraint if exists dd_len_secteur,
--     drop constraint if exists dd_len_prestation,
--     drop constraint if exists dd_len_materiel,
--     drop constraint if exists dd_len_besoin,
--     drop constraint if exists dd_len_creneau,
--     drop constraint if exists dd_len_page,
--     drop constraint if exists dd_len_referer,
--     drop constraint if exists dd_len_user_agent,
--     drop constraint if exists dd_telephone_shape,
--     drop constraint if exists dd_email_shape;
--   alter table public.demandes_devis alter column telephone drop not null,
--     alter column besoin drop not null, alter column commune drop not null;
--   commit;
