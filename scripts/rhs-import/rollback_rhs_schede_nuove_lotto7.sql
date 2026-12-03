-- Rollback delle schede nuove del controllo RHS del 03/12/2026: le toglie solo se nessuna è stata modificata dopo.
do $$ begin
  if exists (select 1 from public.schede where id in ('589ee7a1-849d-5f9e-afed-f44fe8d2acd4'::uuid, 'b768412c-6c4a-5d56-a9f4-6cdea43d942a'::uuid, 'e27d63eb-7a89-584c-8741-dd5491e48716'::uuid, 'b4fa40fa-1eb8-5044-bbf7-42659b2b33d0'::uuid, 'b4783641-6ab2-5bda-a85e-64c98955315e'::uuid, '65fc554c-2cc2-5fb2-8173-de9d7de1011c'::uuid, 'a121e784-5b79-571a-b4ef-b15dd35c242b'::uuid, '932c87bf-b474-57ea-a815-99ec7b4e0924'::uuid, '2858911b-945d-5fa8-9bd2-e87ca76bbe17'::uuid) and aggiornata_il > creata_il) then
    raise exception 'una scheda del lotto è stata modificata dopo il caricamento: rollback rifiutato';
  end if;
end $$;
delete from public.schede where id in ('589ee7a1-849d-5f9e-afed-f44fe8d2acd4'::uuid, 'b768412c-6c4a-5d56-a9f4-6cdea43d942a'::uuid, 'e27d63eb-7a89-584c-8741-dd5491e48716'::uuid, 'b4fa40fa-1eb8-5044-bbf7-42659b2b33d0'::uuid, 'b4783641-6ab2-5bda-a85e-64c98955315e'::uuid, '65fc554c-2cc2-5fb2-8173-de9d7de1011c'::uuid, 'a121e784-5b79-571a-b4ef-b15dd35c242b'::uuid, '932c87bf-b474-57ea-a815-99ec7b4e0924'::uuid, '2858911b-945d-5fa8-9bd2-e87ca76bbe17'::uuid);
