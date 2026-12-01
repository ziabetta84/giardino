"""
Cultivar delle pagine RHS che il controllo del 18/11/2026 aveva dato senza taxon (taxon_assenti_20261118.tsv) e che
l'abbinamento a Catalogue of Life del 23/11/2026 ha trovato (col_abbinamenti_rhs_assenti.tsv, esiti accettato e
sinonimo). I taxon mancanti sono stati aggiunti con 20261123120000/20261123120100; qui si aggiungono le cultivar.

Stesse regole di cultivar_nuove.py (e della fase 4a):
- epiteto, Gruppo e nome commerciale dal titolo (cultivar_titoli.leggi_titolo);
- taxon: il nome trovato in COL (anche sinonimo: l'app risale all'accettato), cercato in taxa per col_id;
  per le pagine in dati/rhs_agganci_decisi.tsv (criterio di disambiguazione, punto 4: nome usato a torto nei
  giardini) il taxon accettato della pianta descritta davvero;
- scartate: serie e miscugli, epiteti già presenti nello stesso genere (anche sotto un'altra specie: da controllare a
  parte, come 'Alii' e 'Zwanenburg'), doppioni nella lista, pagine senza taxon.

Uso (dalla radice del repository):
    python3 scripts/rhs-import/cultivar_taxa_nuovi.py TAXA.tsv CULTIVAR.tsv OUT.sql ROLLBACK.sql SCARTATE.tsv ELENCO.tsv
TAXA.tsv e CULTIVAR.tsv sono esportati dal reale in sola lettura:
    \\copy (select id, col_id, nome_scientifico, stato, rango, accettato_id from public.taxa
           where stato in ('accepted','provisionally accepted') or col_id is not null) to TAXA.tsv (csv, tab, header)
    \\copy (select c.slug, c.epiteto, t.nome_scientifico from public.cultivar c join public.taxa t on t.id = c.taxon_id)
           to CULTIVAR.tsv (csv, tab, header)
"""
import collections, csv, os, re, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tassonomia'))
sys.path.insert(0, HERE)
from cultivar_titoli import leggi_titolo, SERIE_MISCUGLIO  # noqa: E402
from confronta_catalogo import norm_nome, norm_ep  # noqa: E402

DATA = '23/11/2026'
ABBINAMENTI = os.path.join(HERE, 'dati', 'col_abbinamenti_rhs_assenti.tsv')
AGGANCI = os.path.join(HERE, 'dati', 'rhs_agganci_decisi.tsv')
# Revisione del 29/11/2026 (Roberta, 01/12): cultivar già nel catalogo con un'altra grafia o sotto un altro genere, e
# nomi di specie o nomi comuni scritti come cultivar. Si tolgono per rhs_id, con il motivo nelle scartate.
REVISIONE = os.path.join(HERE, 'dati', 'cultivar_taxa_nuovi_revisione.tsv')
# Pagine di rhs_agganci_decisi.tsv senza «taxon_scheda» (note del lotto 5, 26/11/2026), risolte con il criterio di
# disambiguazione: None = vale il nome trovato in COL (specie accettata a sé, punto 2); un nome = la pianta che la
# pagina descrive davvero (punto 4; un genere quando la cultivar è un ibrido di genere).
DECISE = {
    '217867': None,                   # Polyscias balfouriana 'Marginata': P. balfouriana è accettata da COL
    '107698': None,                   # Potentilla arbuscula 'Beesii': sinonimo di Dasiphora arbuscula, accettata
    '53961': 'Sorbus aucuparia',      # Sorbus moravica 'Laciniata': la pagina descrive un sorbo degli uccellatori
    '220130': 'Anemone nemorosa',     # Anemone bracteata 'Pleniflora': è A. nemorosa 'Bracteata Pleniflora'
    '285877': 'Potentilla',           # Potentilla fissa 'Flambeau': ibrido di Potentilla
    '533177': 'Dichondra argentea',   # Dichondra sericea 'Silver Falls'
    '120503': 'Dasiphora fruticosa',  # Potentilla parvifolia 'Klondike'
    '223393': 'Erigeron',             # Erigeron hybridus 'Dunkelste Aller': ibrido di Erigeron
}


def slugify(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


def q(s):
    return 'null' if s is None else "'" + s.replace("'", "''") + "'"


def genere(nome):
    return norm_nome(nome).split(' ')[0]


def tsv(p):
    with open(p, encoding='utf-8', newline='') as fh:
        yield from csv.DictReader(fh, delimiter='\t')


def main():
    taxa_f, cult_f, out, rb, scart_f, elenco_f = sys.argv[1:7]
    per_col, per_id, accettati_per_nome, per_nome = {}, {}, collections.defaultdict(list), collections.defaultdict(list)
    for t in tsv(taxa_f):
        per_id[t['id']] = t
        if t['col_id']:
            per_col[t['col_id']] = t
        per_nome[t['nome_scientifico']].append(t)
        if t['stato'] in ('accepted', 'provisionally accepted'):
            accettati_per_nome[t['nome_scientifico']].append(t)

    def generi(t):  # il genere del nome e quello dell'accettato (Potentilla fruticosa → Dasiphora fruticosa)
        a = per_id.get(t['accettato_id']) if t['accettato_id'] else None
        return {genere(t['nome_scientifico'])} | ({genere(a['nome_scientifico'])} if a else set())

    def per_nome_unico(nome):
        cand = accettati_per_nome.get(nome) or per_nome.get(nome, [])
        return cand[0] if len(cand) == 1 else None

    per_genere = collections.defaultdict(set)
    dove = collections.defaultdict(set)  # (genere, epiteto) → accettati sotto cui la cultivar c'è già
    slugs = set()
    for c in tsv(cult_f):
        for n in (c['nome_scientifico'], c['accettato']):
            per_genere[genere(n)].add(norm_ep(c['epiteto']))
            dove[(genere(n), norm_ep(c['epiteto']))].add(c['accettato'])
        slugs.add(c['slug'])

    def accettato(t):
        a = per_id.get(t['accettato_id']) if t['accettato_id'] else None
        return (a or t)['nome_scientifico']
    agganci = {a['rhs_id']: a for a in tsv(AGGANCI)}
    revisione = {r['rhs_id']: r for r in tsv(REVISIONE)}

    righe, scartate, viste = [], [], set()
    for a in tsv(ABBINAMENTI):
        if a['tipo'] != 'cultivar' or a['esito'] not in ('accettato', 'sinonimo'):
            continue
        rhs_id, titolo = a['rhs_id'], a['titolo']
        if rhs_id in revisione:
            scartate.append((rhs_id, titolo, 'revisione del 29/11: ' + revisione[rhs_id]['problema'])); continue
        r = leggi_titolo(titolo)
        ep = r['epiteto']
        if not ep or SERIE_MISCUGLIO.search(titolo) or r['serie']:
            scartate.append((rhs_id, titolo, 'serie, miscuglio o senza epiteto')); continue
        bersaglio = DECISE[rhs_id] if rhs_id in DECISE else (agganci[rhs_id]['taxon_scheda'] if rhs_id in agganci else None)
        if bersaglio:
            t = per_nome_unico(bersaglio)
            if t is None:
                scartate.append((rhs_id, titolo, 'aggancio deciso: taxon non univoco')); continue
            origine = 'aggancio deciso'
        else:
            t = per_col.get(a['col_id'])
            if t is None:
                scartate.append((rhs_id, titolo, 'taxon non in catalogo (segnaposto «spp» di COL)')); continue
            origine = 'nome trovato in COL'
        gg = generi(t)
        if any(norm_ep(ep) in per_genere[g] for g in gg):
            gia = set().union(*(dove[(g, norm_ep(ep))] for g in gg))
            if accettato(t) in gia:
                scartate.append((rhs_id, titolo, 'già presente sulla stessa specie')); continue
            scartate.append((rhs_id, titolo, 'già presente nel genere sotto: ' + ', '.join(sorted(gia)) + ' (da controllare)')); continue
        g = genere(t['nome_scientifico'])
        chiave = (g, norm_ep(ep))
        if chiave in viste:
            scartate.append((rhs_id, titolo, 'doppione nella lista')); continue
        viste.add(chiave)
        base_slug = slugify(t['nome_scientifico'] + ' ' + ep)
        slug, k = base_slug, 2
        while slug in slugs:
            slug, k = f'{base_slug}-{k}', k + 1
        slugs.add(slug)
        comm = ' | '.join(r['commerciale']) or None
        fonte = f"RHS (rhs.org.uk) — pagina {rhs_id}, controllo del {DATA}"
        righe.append(dict(rhs_id=rhs_id, titolo=titolo, slug=slug, taxon_id=t['id'], taxon=t['nome_scientifico'],
                          stato=t['stato'], epiteto=ep, gruppo=r['gruppo'], commerciale=comm, fonte=fonte,
                          origine=origine))

    marca = f"RHS (rhs.org.uk) — pagina %, controllo del {DATA}"
    with open(out, 'w', encoding='utf-8') as f:
        f.write(f"-- Cultivar delle pagine RHS senza taxon (controllo del 18/11/2026), sui taxon trovati in Catalogue of Life\n"
                f"-- il 23/11/2026: {len(righe)} cultivar. Generata da scripts/rhs-import/cultivar_taxa_nuovi.py; elenco in\n"
                f"-- scripts/rhs-import/dati/cultivar_taxa_nuovi.tsv, scartate in dati/cultivar_taxa_nuovi_scartate.tsv.\n"
                f"-- Un solo blocco: se una cultivar con queste fonti o uno di questi slug esiste già non scrive nulla.\n"
                f"-- Rollback: scripts/rhs-import/rollback_cultivar_taxa_nuovi.sql\n")
        f.write("do $migrazione$\ndeclare n bigint;\nbegin\n")
        f.write(f"  select count(*) into n from public.cultivar where fonti[1] like {q(marca)};\n"
                "  if n > 0 then raise exception 'cultivar di questo controllo già presenti: %, nessuna scrittura', n; end if;\n")
        f.write("  insert into public.cultivar (slug, taxon_id, categoria, epiteto, gruppo, nome_commerciale, fonti) values\n")
        f.write(',\n'.join(f"    ({q(x['slug'])}, '{x['taxon_id']}', 'cultivar', {q(x['epiteto'])}, {q(x['gruppo'])}, "
                           f"{q(x['commerciale'])}, array[{q(x['fonte'])}])" for x in righe))
        f.write(";\n")
        f.write(f"  select count(*) into n from public.cultivar where fonti[1] like {q(marca)};\n"
                f"  if n <> {len(righe)} then raise exception 'conteggio inatteso: % (attese {len(righe)})', n; end if;\n"
                "end\n$migrazione$;\n")
    with open(rb, 'w', encoding='utf-8') as f:
        f.write(f"-- Rollback delle {len(righe)} cultivar di 20261129120000_rhs_cultivar_taxa_nuovi.sql: si rifiuta se una scheda,\n"
                "-- o una pianta punta a una di esse, o se il numero non torna.\n"
                "do $rollback$\ndeclare n bigint;\nbegin\n"
                f"  select count(*) into n from public.cultivar where fonti[1] like {q(marca)};\n"
                f"  if n <> {len(righe)} then raise exception 'trovate % cultivar, attese {len(righe)}', n; end if;\n"
                f"  if exists (select 1 from public.cultivar c where c.fonti[1] like {q(marca)} and (\n"
                "      exists (select 1 from public.schede s where s.cultivar_id = c.id)\n"
                "      or exists (select 1 from public.piante p where p.cultivar_id = c.id)\n"
                "      or exists (select 1 from public.cultivar g where g.grex_id = c.id))) then\n"
                "    raise exception 'cultivar in uso: rollback rifiutato';\n  end if;\n"
                f"  delete from public.cultivar where fonti[1] like {q(marca)};\n"
                "end\n$rollback$;\n")
    with open(scart_f, 'w', encoding='utf-8') as f:
        f.write('rhs_id\ttitolo\tmotivo\n')
        for x in scartate:
            f.write('\t'.join(x) + '\n')
    with open(elenco_f, 'w', encoding='utf-8') as f:
        campi = ['rhs_id', 'titolo', 'taxon', 'stato', 'epiteto', 'gruppo', 'commerciale', 'slug', 'taxon_id', 'origine']
        f.write('\t'.join(campi) + '\n')
        for x in righe:
            f.write('\t'.join(x[k] or '' for k in campi) + '\n')
    print('nuove', len(righe), 'scartate', dict(collections.Counter(m for _, _, m in scartate)))


if __name__ == '__main__':
    main()
