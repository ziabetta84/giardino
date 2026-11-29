-- Soprannome della pianta (29/11/2026): un nome scelto dall'utente per una sua pianta («La rosa della nonna»).
-- Richiesta di un utente della beta: il nome scientifico, mostrato per primo da PR #208, è ostico per chi non lo conosce.
-- Facoltativo e solo sulla pianta dell'utente (RLS per proprietario già sulla tabella): le schede del catalogo restano
-- uguali per tutti. Quando c'è, l'app lo mostra come titolo, con sotto nome scientifico e nome comune, e la ricerca lo
-- trova. Vuoto = null: l'app non manda mai una stringa vuota né spazi ai lati; al più 60 caratteri.
-- Va applicata prima di pubblicare l'app che scrive la colonna (altrimenti il salvataggio di una pianta fallisce).
-- Rollback: scripts/soprannome/rollback_soprannome.sql

alter table public.piante add column soprannome text
  constraint piante_soprannome_valido
  check (soprannome is null or (char_length(soprannome) between 1 and 60 and soprannome = btrim(soprannome)));

comment on column public.piante.soprannome is
  'Nome scelto dall''utente per la sua pianta, mostrato come titolo sopra il nome scientifico. Facoltativo.';
