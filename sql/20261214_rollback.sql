-- Rollback de 20261214_demandes_devis_hardening.sql
-- Restaure l'etat capture avant migration : colonnes, nullabilite, contraintes,
-- index, politiques RLS, activation RLS et grants anon/authenticated.
--
-- Ne restaure pas les donnees : la table private.demandes_devis_backup_20261214
-- les contient, mais un rollback de schema ne doit pas ecraser des lignes
-- arrivees apres la migration. La restauration de donnees est une decision
-- separee, documentee dans docs/ROLLBACK.md.

begin;

do $$
declare
  snap        record;
  col         record;
  gr          record;
  pol_name    text;
  pol_cmd     text;
  pol_perm    text;
  pol_roles   text;
  pol_qual    text;
  pol_check   text;
begin
  select * into snap from private.dd_snapshot_20261214 where id = 1;
  if snap is null then
    raise exception 'Rollback impossible : instantane private.dd_snapshot_20261214 absent.';
  end if;

  -- 1. Contraintes et index ajoutes.
  alter table public.demandes_devis
    drop constraint if exists dd_contact_requis,
    drop constraint if exists dd_commune_not_blank,
    drop constraint if exists dd_besoin_not_blank,
    drop constraint if exists dd_telephone_not_blank,
    drop constraint if exists dd_email_not_blank,
    drop constraint if exists dd_prenom_not_blank,
    drop constraint if exists dd_len_prenom,
    drop constraint if exists dd_len_telephone,
    drop constraint if exists dd_len_email,
    drop constraint if exists dd_len_commune,
    drop constraint if exists dd_len_secteur,
    drop constraint if exists dd_len_prestation,
    drop constraint if exists dd_len_materiel,
    drop constraint if exists dd_len_besoin,
    drop constraint if exists dd_len_creneau,
    drop constraint if exists dd_len_page,
    drop constraint if exists dd_len_referer,
    drop constraint if exists dd_len_user_agent,
    drop constraint if exists dd_telephone_shape,
    drop constraint if exists dd_email_shape;

  drop index if exists public.dd_dedup_10min;

  -- Declencheur de deduplication et sa fonction.
  execute 'drop trigger if exists dd_dedup_10min_trg on public.demandes_devis';
  execute 'drop function if exists private.dd_dedup_guard()';

  -- 2. Colonne created_at ajoutee par la migration ? (absente de l'instantane)
  if not (snap.columns_state ? 'created_at') then
    alter table public.demandes_devis drop column if exists created_at;
  end if;

  -- 3. Nullabilite d'origine, colonne par colonne.
  for col in select key, value from jsonb_each_text(snap.notnull_state) loop
    if col.value = 'YES' then
      execute format('alter table public.demandes_devis alter column %I drop not null', col.key);
    else
      execute format('alter table public.demandes_devis alter column %I set not null', col.key);
    end if;
  end loop;

  -- 4. Politiques d'origine, a l'identique.
  for pol_name, pol_cmd, pol_perm, pol_roles, pol_qual, pol_check in
    select p->>'policyname',
           lower(p->>'cmd'),
           lower(p->>'permissive'),
           coalesce((select string_agg(quote_ident(r), ', ')
                       from jsonb_array_elements_text(p->'roles') r), 'public'),
           p->>'qual',
           p->>'with_check'
     from jsonb_array_elements(snap.policies) as p
  loop
    execute format('drop policy if exists %I on public.demandes_devis', pol_name);
    execute format(
      'create policy %I on public.demandes_devis as %s for %s to %s%s%s',
      pol_name,
      pol_perm,
      pol_cmd,
      pol_roles,
      case when pol_qual  is not null then format(' using (%s)', pol_qual) else '' end,
      case when pol_check is not null then format(' with check (%s)', pol_check) else '' end
    );
  end loop;

  -- 5. RLS active ou non comme avant.
  if snap.rls_enabled then
    alter table public.demandes_devis enable row level security;
  else
    alter table public.demandes_devis disable row level security;
  end if;

  -- 6. Grants d'origine pour anon/authenticated.
  revoke all on public.demandes_devis from anon, authenticated;
  for gr in select * from private.dd_snapshot_grants_20261214 loop
    execute format('grant %s on public.demandes_devis to %I', gr.privilege_type, gr.grantee);
  end loop;
end $$;

commit;
