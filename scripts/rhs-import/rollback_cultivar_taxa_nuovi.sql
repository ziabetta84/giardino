-- Rollback delle 140 cultivar di 20261129120000_rhs_cultivar_taxa_nuovi.sql: si rifiuta se una scheda,
-- o una pianta punta a una di esse, o se il numero non torna.
do $rollback$
declare n bigint;
begin
  select count(*) into n from public.cultivar where fonti[1] like 'RHS (rhs.org.uk) — pagina %, controllo del 23/11/2026';
  if n <> 140 then raise exception 'trovate % cultivar, attese 140', n; end if;
  if exists (select 1 from public.cultivar c where c.fonti[1] like 'RHS (rhs.org.uk) — pagina %, controllo del 23/11/2026' and (
      exists (select 1 from public.schede s where s.cultivar_id = c.id)
      or exists (select 1 from public.piante p where p.cultivar_id = c.id)
      or exists (select 1 from public.cultivar g where g.grex_id = c.id))) then
    raise exception 'cultivar in uso: rollback rifiutato';
  end if;
  delete from public.cultivar where fonti[1] like 'RHS (rhs.org.uk) — pagina %, controllo del 23/11/2026';
end
$rollback$;
