-- Durcissement de public.demandes_devis — version 2 (2026-12-14)
--
-- Constat mesure : POST {} sur /rest/v1/demandes_devis renvoyait 201, la table
-- acceptait donc des lignes entierement vides ; GET anonyme etait deja en 401.
--
-- Principes :
--   * aucune donnee de production n'est supprimee ici ;
--   * l'etat anterieur (grants, RLS, politiques, nullabilite, colonnes) est
--     capture dans le schema prive "private" pour un rollback fidele ;
--   * si des lignes existantes ne satisfont pas les nouvelles regles, la
--     migration s'arrete sur une exception explicite : le nettoyage est un
--     script separe, a lancer volontairement.
--
-- Alignement : les bornes de longueur sont identiques a index.html
-- (maxlength) et a supabase-leads.js (LIMITS) et a tools/validate_lead.py.

begin;

-- 1. Schema prive : hors de portee de l'API REST.
create schema if not exists private;
revoke all on schema private from public;
revoke all on schema private from anon, authenticated;

-- 2. Capture de l'etat anterieur (une seule fois par jour de migration).
create table if not exists private.dd_snapshot_20261214 (
  id            int primary key,
  taken_at      timestamptz not null default now(),
  rls_enabled   boolean,
  policies      jsonb not null default '[]'::jsonb,
  notnull_state jsonb not null default '{}'::jsonb,
  columns_state jsonb not null default '{}'::jsonb
);

insert into private.dd_snapshot_20261214 (id, rls_enabled, policies, notnull_state, columns_state)
select 1,
       c.relrowsecurity,
       coalesce((select jsonb_agg(to_jsonb(p)) from pg_policies p
                  where p.schemaname = 'public' and p.tablename = 'demandes_devis'), '[]'::jsonb),
       coalesce((select jsonb_object_agg(column_name, is_nullable)
                   from information_schema.columns
                  where table_schema = 'public' and table_name = 'demandes_devis'), '{}'::jsonb),
       coalesce((select jsonb_object_agg(column_name, data_type)
                   from information_schema.columns
                  where table_schema = 'public' and table_name = 'demandes_devis'), '{}'::jsonb)
from pg_class c
where c.oid = 'public.demandes_devis'::regclass
on conflict (id) do nothing;

create table if not exists private.dd_snapshot_grants_20261214 (
  grantee      name,
  privilege_type text,
  is_grantable text
);

insert into private.dd_snapshot_grants_20261214 (grantee, privilege_type, is_grantable)
select g.grantee::name, g.privilege_type, g.is_grantable
from information_schema.role_table_grants g
where g.table_schema = 'public'
  and g.table_name = 'demandes_devis'
  and g.grantee in ('anon', 'authenticated')
  and not exists (select 1 from private.dd_snapshot_grants_20261214 s
                   where s.grantee = g.grantee::name
                     and s.privilege_type = g.privilege_type);

-- 3. Sauvegarde des donnees, dans le schema prive, lisible par le seul proprietaire.
create table if not exists private.demandes_devis_backup_20261214 as
  select * from public.demandes_devis;

revoke all on private.demandes_devis_backup_20261214 from public, anon, authenticated;

-- 4. Garde-fou : on refuse de casser la migration sur des lignes inexploitables.
do $$
declare
  n bigint;
begin
  select count(*) into n
  from public.demandes_devis
  where btrim(coalesce(telephone, '')) = ''
    and btrim(coalesce(email, '')) = ''
     or btrim(coalesce(commune, '')) = ''
     or btrim(coalesce(besoin, '')) = '';

  if n > 0 then
    raise exception
      'Migration bloquee : % ligne(s) existantes ne satisfont pas les nouvelles contraintes. Lancer sql/20261214_lignes_non_conformes.sql (deplacement vers private.dd_anomalies_20261214) puis relancer cette migration.',
      n;
  end if;
end $$;

-- 5. Horodatage serveur, necessaire a la deduplication.
do $$
begin
  if not exists (select 1 from information_schema.columns
                  where table_schema = 'public' and table_name = 'demandes_devis'
                    and column_name = 'created_at') then
    alter table public.demandes_devis
      add column created_at timestamptz not null default now();
  end if;
end $$;

-- 6. Colonnes structurantes obligatoires.
alter table public.demandes_devis alter column commune set not null;
alter table public.demandes_devis alter column besoin  set not null;

-- 7. Contraintes. Idempotent : drop avant add.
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

alter table public.demandes_devis
  -- telephone OU e-mail : au moins un des deux, jamais une chaine d'espaces.
  add constraint dd_contact_requis
      check (btrim(coalesce(telephone, '')) <> '' or btrim(coalesce(email, '')) <> ''),
  add constraint dd_commune_not_blank
      check (btrim(coalesce(commune, '')) <> ''),
  add constraint dd_besoin_not_blank
      check (btrim(coalesce(besoin, '')) <> ''),
  add constraint dd_telephone_not_blank
      check (telephone is null or btrim(telephone) <> ''),
  add constraint dd_email_not_blank
      check (email is null or btrim(email) <> ''),
  add constraint dd_prenom_not_blank
      check (prenom is null or btrim(prenom) <> ''),
  -- Bornes identiques aux maxlength de index.html.
  add constraint dd_len_prenom      check (prenom      is null or char_length(prenom)      <= 70),
  add constraint dd_len_telephone   check (telephone   is null or char_length(telephone)   <= 25),
  add constraint dd_len_email       check (email       is null or char_length(email)       <= 254),
  add constraint dd_len_commune     check (char_length(commune) <= 90),
  add constraint dd_len_secteur     check (secteur     is null or char_length(secteur)     <= 120),
  add constraint dd_len_prestation  check (prestation  is null or char_length(prestation)  <= 200),
  add constraint dd_len_materiel    check (materiel    is null or char_length(materiel)    <= 240),
  add constraint dd_len_besoin      check (char_length(besoin) <= 1500),
  add constraint dd_len_creneau     check (creneau     is null or char_length(creneau)     <= 120),
  add constraint dd_len_page        check (page        is null or char_length(page)        <= 300),
  add constraint dd_len_referer     check (referer     is null or char_length(referer)     <= 500),
  add constraint dd_len_user_agent  check (user_agent  is null or char_length(user_agent)  <= 500),
  -- Telephone plausible : 6 a 15 chiffres, separateurs usuels seulement.
  add constraint dd_telephone_shape
      check (telephone is null
             or (telephone ~ '^[+]?[0-9 .()/-]+$'
                 and char_length(regexp_replace(telephone, '[^0-9]', '', 'g')) between 6 and 15)),
  add constraint dd_email_shape
      check (email is null or email ~ '^[^@[:space:]]+@[^@[:space:]]+\.[A-Za-z]{2,}$');

-- 8. Deduplication : un meme telephone ne peut pas creer deux demandes dans les
--    10 dernieres minutes. Un declencheur BEFORE INSERT, et non un index unique :
--    aucune expression d'index ne peut melanger telephone et instant courant tout
--    en restant IMMUTABLE. Le verrou consultatif evite la course entre deux
--    insertions simultanees du meme numero. La fonction est SECURITY DEFINER
--    pour pouvoir lire la table malgre la RLS qui interdit le SELECT a anon.
create or replace function private.dd_dedup_guard() returns trigger
language plpgsql
security definer
set search_path = pg_catalog, public
as $$
begin
  if btrim(coalesce(new.telephone, '')) = '' then
    return new;
  end if;
  perform pg_advisory_xact_lock(hashtext('dd_dedup:' || btrim(new.telephone)));
  if exists (
    select 1 from public.demandes_devis d
     where btrim(d.telephone) = btrim(new.telephone)
       and d.created_at > now() - interval '10 minutes'
  ) then
    raise exception 'Demande deja envoyee avec ce numero il y a moins de 10 minutes.'
      using errcode = 'unique_violation';
  end if;
  return new;
end
$$;

revoke all on function private.dd_dedup_guard() from public;
grant execute on function private.dd_dedup_guard() to anon, authenticated;

drop trigger if exists dd_dedup_10min_trg on public.demandes_devis;
create trigger dd_dedup_10min_trg
  before insert on public.demandes_devis
  for each row execute function private.dd_dedup_guard();

-- 9. RLS : insertion seule pour anon, rien d'autre.
alter table public.demandes_devis enable row level security;

do $$
declare
  p record;
begin
  for p in select policyname from pg_policies
            where schemaname = 'public' and tablename = 'demandes_devis' loop
    execute format('drop policy if exists %I on public.demandes_devis', p.policyname);
  end loop;
end $$;

create policy demandes_devis_insert_anon on public.demandes_devis
  for insert to anon, authenticated with check (true);

revoke all on public.demandes_devis from anon, authenticated;
grant insert on public.demandes_devis to anon, authenticated;

commit;
