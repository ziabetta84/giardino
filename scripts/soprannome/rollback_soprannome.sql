-- Rollback di 20261129100000_piante_soprannome.sql. Cancella i soprannomi scritti dagli utenti: prima un backup
-- (scripts/backup-db.sh) se ce ne sono. Da eseguire solo dopo aver tolto dall'app la scrittura di piante.soprannome,
-- altrimenti il salvataggio di una pianta fallisce.
-- psql "$URL" -X -1 -v ON_ERROR_STOP=1 -f scripts/soprannome/rollback_soprannome.sql
alter table public.piante drop column if exists soprannome;
