-- Pretraitement volontaire : lignes existantes non conformes.
-- NON EXECUTE automatiquement. A lancer a la main, en connaissance de cause.
--
-- Les lignes sont deplacees (pas supprimees) vers private.dd_anomalies_20261214,
-- schema non expose par l'API REST.

begin;

create schema if not exists private;
revoke all on schema private from public, anon, authenticated;

create table if not exists private.dd_anomalies_20261214 (
  like public.demandes_devis including all,
  deplace_le timestamptz not null default now(),
  motif text not null
);

-- id est GENERATED ALWAYS : on retire l'identite pour pouvoir recopier les id d'origine.
alter table private.dd_anomalies_20261214 alter column id drop identity if exists;

with cible as (
  delete from public.demandes_devis d
  where btrim(coalesce(d.telephone, '')) = ''
    and btrim(coalesce(d.email, '')) = ''
     or btrim(coalesce(d.commune, '')) = ''
     or btrim(coalesce(d.besoin, '')) = ''
  returning d.*
)
insert into private.dd_anomalies_20261214
overriding system value
select c.*, now(), 'champs structurants vides' from cible c;

commit;
