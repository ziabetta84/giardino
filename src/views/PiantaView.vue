<template>
  <div>
    <!-- Skeleton -->
    <template v-if="store.loading">
      <div class="skeleton" style="height:28px;width:60%;margin-bottom:8px;"></div>
      <div class="skeleton" style="height:14px;width:40%;margin-bottom:24px;"></div>
      <div class="skeleton" style="height:100px;border-radius:20px;margin-bottom:12px;"></div>
      <div class="skeleton" style="height:80px;border-radius:20px;"></div>
    </template>

    <template v-else-if="!pianta">
      <RouterLink to="/piante" class="back-link"><Icon name="back" /> Piante</RouterLink>
      <div style="text-align:center;padding:60px 0;color:var(--ink-faint);">
        <div style="width:56px;height:56px;border-radius:50%;background:var(--olive-tile);display:flex;align-items:center;justify-content:center;margin:0 auto 12px;">
          <Icon name="foglia" style="width:24px;height:24px;" />
        </div>
        <p>Pianta non trovata</p>
      </div>
    </template>

    <template v-else>
      <!-- Header con foto + galleria. Con foto personali si scorre la
           galleria; senza, si usa l'immagine della specie (Wikimedia) come
           unica slide; senza nemmeno quella, header testuale ridotto. -->
      <template v-if="hasPhotos || fotoHero">
      <div class="phead-photo">
        <div class="gtrack" @scroll.passive="onGtrackScroll">
          <figure v-for="(f, i) in slides" :key="f.path ?? 'hero'" class="gslide"
            :tabindex="f.path ? 0 : null" :role="f.path ? 'button' : null"
            :aria-label="f.path ? 'Apri foto a schermo intero' : null"
            @click="apriLuce(f)" @keydown.enter="apriLuce(f)" @keydown.space.prevent="apriLuce(f)">
            <img class="gimg" :src="f.thumbUrl" :alt="altFoto(i)" loading="lazy">
          </figure>
        </div>
        <div class="phead-scrim"></div>
        <span v-if="fotoPianta.length > 1" class="gnote">{{ fotoPianta.length }} foto</span>
        <RouterLink class="pbtn pbtn--back" to="/piante" aria-label="Torna a Piante"><Icon name="back" /></RouterLink>
        <RouterLink class="pbtn pbtn--edit" :to="`/piante/${route.params.id}/modifica`"><Icon name="matita" /> Modifica</RouterLink>
        <div v-if="fotoPianta.length > 1" class="gdots">
          <span v-for="(f, i) in fotoPianta" :key="i" :class="{ on: i === indiceFotoCorrente }"></span>
        </div>
        <div class="phead-cap">
          <span class="phead-cap__chips">
            <span class="chip chip--on-photo"><Icon :name="pianta.sottozona ? store.iconaSottozona(pianta.zona, pianta.sottozona) : store.iconaZona(pianta.zona)" />{{ pianta.zona }}{{ pianta.sottozona ? ' · ' + pianta.sottozona : '' }}</span>
            <span v-if="pianta.coltivato_in" class="chip chip--ic chip--on-photo" :title="labelColtivatoIn(pianta.coltivato_in)" :aria-label="labelColtivatoIn(pianta.coltivato_in)"><Icon :name="iconaColtivatoIn(pianta.coltivato_in)" /></span>
          </span>
          <!-- Con un soprannome (29/11/2026) il titolo è il soprannome; nome scientifico e nome comune scendono di un gradino -->
          <h1 v-if="soprannome" class="pname">{{ soprannome }}</h1>
          <component :is="soprannome ? 'p' : 'h1'" :class="soprannome ? 'nome-comune' : 'pname'"><NomeScientifico v-if="specie?.specie" :nome="specie.specie" /><template v-else>{{ store.nomePianta(pianta) }}</template><span v-if="varietaTitolo" class="varieta">&nbsp;{{ varietaTitolo }}</span></component>
          <p v-if="nomeComune" :class="soprannome ? 'pbino' : 'nome-comune'">{{ nomeComune }}</p>
          <p v-if="nomiAlternativi" class="pbino">Detta anche {{ nomiAlternativi }}</p>
          <p v-if="nomeNoto" class="pbino">Già nota come <NomeScientifico :nome="nomeNoto" /></p>
          <p v-if="specie?.gruppo" class="pbino">Gruppo {{ specie.gruppo }}</p>
          <p v-if="specie?.nome_commerciale" class="pbino">In commercio come {{ specie.nome_commerciale }}</p>
        </div>
      </div>
      <!-- Il credito sta sotto la foto, non sopra: sopra si sovrapponeva al nome della pianta con i titoli lunghi -->
      <p v-if="soloHero && credito" class="phead-credit">
          <a v-if="!credito.autore && credito.pagina" :href="credito.pagina" target="_blank" rel="noopener">Foto</a><template v-else>Foto</template><template v-if="credito.titolo"> «{{ credito.titolo }}»</template>:
          <a v-if="credito.autore" :href="credito.pagina" target="_blank" rel="noopener">{{ credito.autore }}</a><template v-if="credito.autore && credito.licenza">, </template>
          <a v-if="credito.licenza && credito.licenzaUrl" :href="credito.licenzaUrl" target="_blank" rel="noopener">{{ credito.licenza }}</a>
          <template v-else-if="credito.licenza">{{ credito.licenza }}</template>
      </p>
      </template>

      <!-- Header testuale ridotto: nessuna foto disponibile -->
      <div v-else class="phead-text">
        <RouterLink to="/piante" class="back-link"><Icon name="back" /> Piante</RouterLink>
        <div class="phead-text__body">
          <div class="phead-text__id">
            <span class="phead-text__chips">
              <span class="chip"><Icon :name="pianta.sottozona ? store.iconaSottozona(pianta.zona, pianta.sottozona) : store.iconaZona(pianta.zona)" />{{ pianta.zona }}{{ pianta.sottozona ? ' · ' + pianta.sottozona : '' }}</span>
              <span v-if="pianta.coltivato_in" class="chip chip--ic" :title="labelColtivatoIn(pianta.coltivato_in)" :aria-label="labelColtivatoIn(pianta.coltivato_in)"><Icon :name="iconaColtivatoIn(pianta.coltivato_in)" /></span>
            </span>
            <!-- Con un soprannome (29/11/2026) il titolo è il soprannome; nome scientifico e nome comune scendono di un gradino -->
            <h1 v-if="soprannome" class="phead-text__name">{{ soprannome }}</h1>
            <component :is="soprannome ? 'p' : 'h1'" :class="soprannome ? 'nome-comune' : 'phead-text__name'"><NomeScientifico v-if="specie?.specie" :nome="specie.specie" /><template v-else>{{ store.nomePianta(pianta) }}</template><span v-if="varietaTitolo" class="varieta">&nbsp;{{ varietaTitolo }}</span></component>
            <p v-if="nomeComune" :class="soprannome ? 'phead-text__bino' : 'nome-comune'">{{ nomeComune }}</p>
            <p v-if="nomiAlternativi" class="phead-text__bino">Detta anche {{ nomiAlternativi }}</p>
            <p v-if="nomeNoto" class="phead-text__bino">Già nota come <NomeScientifico :nome="nomeNoto" /></p>
            <p v-if="specie?.gruppo" class="phead-text__bino">Gruppo {{ specie.gruppo }}</p>
            <p v-if="specie?.nome_commerciale" class="phead-text__bino">In commercio come {{ specie.nome_commerciale }}</p>
          </div>
          <RouterLink :to="`/piante/${route.params.id}/modifica`" class="phead-text__edit"><Icon name="matita" /> Modifica</RouterLink>
        </div>
        <!-- Senza foto: il disegno della forma della pianta, firmato come un acquerello del taccuino -->
        <figure v-if="disegno" class="pdis">
          <img :src="disegno.url" :alt="disegno.alt">
          <figcaption class="pdis__firma">Zorba in giardino</figcaption>
        </figure>
      </div>

      <!-- Stato cure: le righe urgenti si distinguono per colore (.care-act--rose)
           invece di duplicare il controllo in un alert separato più in alto —
           stesso comando "registra questa cura", un solo posto dove trovarlo. -->
      <div class="slabel">Stato cure</div>
      <p v-if="livelloCure" class="livello">Cure {{ livelloCure }}</p>
      <div class="care">
        <div v-for="tipo in tipiCura" :key="tipo" class="care__row">
          <span class="care__ic" :class="`care__ic--${tipo}`"><Icon :name="iconaCura(tipo)" /></span>
          <span class="care__m">
            <span class="care__n">{{ LABEL_CURA[tipo] ?? tipo }}</span>
            <span class="care__d" :class="{ 'care__d--urgente': tipiUrgenti.has(tipo) }">{{ statoCura(tipo) }}</span>
            <span v-if="tipo === 'concimazione' && ultimoConcime" class="care__d">Ultima volta con {{ ultimoConcime.nome }}</span>
            <span v-if="erroreCura?.tipo === tipo" class="care__d care__d--err">{{ erroreCura.messaggio }}</span>
          </span>
          <button class="care-act" :class="{ 'care-act--rose': tipiUrgenti.has(tipo) }" type="button" @click="registraCura(tipo)" :disabled="salvando === tipo">
            <Spinner v-if="salvando === tipo" /><span v-else>Fatto</span>
          </button>
        </div>
      </div>

      <!-- Concimi consigliati per il fabbisogno attuale -->
      <template v-if="fabbisognoNpk">
        <div class="slabel">Concimi consigliati</div>
        <p class="prose feed-nb">Per il fabbisogno attuale: {{ fabbisognoNpk }}</p>
        <div v-if="classificaConcimiPianta.length" class="feedlist">
          <div v-for="(c, i) in classificaConcimiPianta" :key="c.id" class="feed">
            <span class="feed__rank" :class="{ 'feed__rank--dim': i > 0 }">{{ i + 1 }}</span>
            <div class="feed__m">
              <div class="feed__n">{{ c.nome }}<span v-if="c.disponibile === false" class="feed__tag">terminato</span></div>
            </div>
            <span class="feed__npk">{{ formattaNPK(c.npk) }}</span>
          </div>
        </div>
        <p v-else class="prose">Nessun concime in dispensa per questo fabbisogno.</p>
      </template>

      <!-- La specie -->
      <div v-if="specie && (specie.descrizione || coltivazione)" class="specie">
        <svg class="specie-ghost" viewBox="0 0 512 512" aria-hidden="true"><g transform="translate(0 512) scale(0.1 -0.1)"><path class="sg" d="M3759 4349 c-27 -27 -22 -60 25 -164 55 -122 49 -157 -45 -277 -45 -57 -74 -132 -84 -213 -10 -75 -29 -130 -59 -169 -13 -17 -26 -41 -30 -54 -17 -52 50 -169 115 -202 25 -13 70 -23 120 -27 96 -7 129 -27 129 -76 0 -45 -34 -95 -78 -115 -32 -15 -72 -17 -282 -16 -135 0 -297 6 -360 12 -213 22 -501 26 -660 8 -148 -16 -171 -21 -345 -74 -119 -36 -187 -64 -405 -169 -160 -77 -376 -157 -452 -168 l-38 -6 0 -196 0 -196 68 6 c38 4 114 16 171 28 56 11 104 19 106 17 3 -2 9 -84 15 -182 6 -99 13 -183 16 -187 2 -5 5 -41 6 -82 0 -63 -4 -81 -31 -135 -17 -34 -35 -62 -39 -62 -9 0 -131 -99 -177 -143 -20 -19 -40 -50 -45 -68 -5 -18 -14 -114 -20 -213 -6 -100 -18 -241 -27 -314 -18 -150 -12 -190 34 -237 51 -51 79 -59 211 -63 129 -4 167 3 210 41 16 15 22 31 22 64 0 54 -29 87 -91 103 -24 6 -50 13 -56 15 -21 7 -15 65 17 155 16 47 30 94 30 105 1 11 9 35 18 54 14 29 26 37 67 48 65 16 330 60 419 68 38 4 75 9 83 12 22 8 15 -14 -22 -72 -20 -30 -38 -68 -41 -84 -14 -70 74 -165 281 -302 182 -120 202 -132 275 -162 90 -37 140 -46 251 -47 82 0 102 3 145 25 80 40 95 96 41 150 -36 36 -89 55 -151 55 -38 0 -126 34 -126 49 0 4 -40 42 -90 84 -49 43 -90 83 -90 90 0 18 204 143 315 193 142 64 572 204 649 211 76 7 72 11 122 -142 18 -55 56 -163 84 -240 29 -77 65 -178 81 -225 39 -112 77 -180 116 -206 52 -35 137 -47 300 -42 201 6 263 33 263 115 0 16 -7 39 -16 52 -20 28 -88 60 -126 61 -26 0 -28 3 -28 38 0 21 4 73 9 117 6 44 13 116 16 160 3 44 10 100 15 125 6 25 21 117 35 205 28 171 62 307 126 500 112 334 130 413 155 668 17 183 12 251 -38 502 -91 465 -355 899 -680 1117 -53 36 -104 45 -137 26 -23 -13 -26 -20 -24 -61 2 -26 -1 -47 -6 -47 -5 0 -28 21 -51 47 -64 73 -139 133 -166 133 -13 0 -33 -9 -45 -21z m661 -3244 c0 -17 9 -29 31 -41 31 -16 32 -17 26 -74 -9 -84 -37 -154 -64 -158 -17 -3 -24 3 -29 24 -8 30 2 231 12 257 9 25 24 20 24 -8z"/><path class="sg" d="M124 3636 c-52 -23 -68 -73 -60 -187 26 -406 211 -760 516 -990 108 -82 230 -139 390 -184 66 -19 315 -31 424 -20 l77 7 -3 198 c-2 109 -6 201 -9 204 -3 4 -17 2 -31 -3 -14 -5 -77 -15 -140 -22 -99 -11 -132 -10 -224 2 -60 9 -127 24 -149 34 -161 74 -273 169 -363 308 -86 132 -116 202 -162 377 -48 180 -68 227 -112 260 -38 28 -110 36 -154 16z"/></g></svg>
        <div class="slabel">La specie</div>
        <p v-if="livelloDescrizione" class="livello">Descrizione {{ livelloDescrizione }}</p>
        <p v-if="specie.descrizione" class="prose">{{ specie.descrizione }}</p>
        <!-- Fino a 10 fatti in un'unica griglia diventavano un muro di dati:
             raggruppati per categoria (≤3 per gruppo) invece di un unico
             .kv piatto, così l'occhio si ferma dove serve invece di
             scorrere tutto in blocco ogni volta. -->
        <template v-if="coltivazione">
          <template v-if="coltivazione.famiglia_botanica || coltivazione.resistenza_gelo">
            <span class="field-label">Identità</span>
            <div class="kv">
              <div v-if="coltivazione.famiglia_botanica"><span class="k">Famiglia</span><span class="v">{{ coltivazione.famiglia_botanica }}</span></div>
              <div v-if="coltivazione.resistenza_gelo"><span class="k">Resistenza al gelo</span><span class="v">{{ coltivazione.resistenza_gelo }}</span></div>
            </div>
          </template>
          <template v-if="coltivazione.giorni_germinazione || coltivazione.giorni_trapianto || coltivazione.giorni_raccolta">
            <span class="field-label">Tempistiche</span>
            <div class="kv">
              <div v-if="coltivazione.giorni_germinazione"><span class="k">Germinazione</span><span class="v">{{ coltivazione.giorni_germinazione }} gg</span></div>
              <div v-if="coltivazione.giorni_trapianto"><span class="k">Al trapianto</span><span class="v">{{ coltivazione.giorni_trapianto }} gg dalla semina</span></div>
              <div v-if="coltivazione.giorni_raccolta"><span class="k">Prima raccolta</span><span class="v">{{ coltivazione.giorni_raccolta }} gg dal trapianto</span></div>
            </div>
          </template>
          <template v-if="coltivazione.finestra_semina?.length || coltivazione.finestra_trapianto?.length || coltivazione.spaziatura_cm">
            <span class="field-label">Semina e spaziatura</span>
            <div class="kv">
              <div v-if="coltivazione.finestra_semina?.length"><span class="k">Finestra semina</span><span class="v">{{ coltivazione.finestra_semina.join(', ') }}</span></div>
              <div v-if="coltivazione.finestra_trapianto?.length"><span class="k">Finestra trapianto</span><span class="v">{{ coltivazione.finestra_trapianto.join(', ') }}</span></div>
              <div v-if="coltivazione.spaziatura_cm"><span class="k">Spaziatura</span><span class="v">{{ coltivazione.spaziatura_cm }} cm</span></div>
            </div>
          </template>
          <template v-if="coltivazione.consociazioni_favorevoli?.length || coltivazione.consociazioni_sfavorevoli?.length">
            <span class="field-label">Consociazioni</span>
            <div class="kv">
              <div v-if="coltivazione.consociazioni_favorevoli?.length"><span class="k">Si abbina a</span><span class="v">{{ coltivazione.consociazioni_favorevoli.join(', ') }}</span></div>
              <div v-if="coltivazione.consociazioni_sfavorevoli?.length"><span class="k">Evitare vicino a</span><span class="v">{{ coltivazione.consociazioni_sfavorevoli.join(', ') }}</span></div>
            </div>
          </template>
        </template>
      </div>

      <!-- Esigenze -->
      <template v-if="specie?.esigenze && Object.keys(specie.esigenze).length">
        <div class="slabel">Esigenze</div>
        <div class="kv">
          <div v-for="(val, chiave) in specie.esigenze" :key="chiave">
            <span class="k"><Icon :name="iconaEsigenza(chiave)" />{{ capitalizza(chiave) }}</span>
            <span class="v">{{ val }}</span>
          </div>
        </div>
      </template>

      <!-- Note tecniche della specie -->
      <template v-if="specie?.alert?.length">
        <div class="slabel">Note tecniche</div>
        <ul class="notelist">
          <li v-for="a in specie.alert" :key="a">{{ a }}</li>
        </ul>
      </template>

      <!-- Note personali -->
      <template v-if="pianta.note">
        <div class="slabel">Note</div>
        <p class="prose">{{ pianta.note }}</p>
      </template>

      <!-- Info impianto -->
      <p v-if="pianta.impianto" class="prose feed-nb">Messa a dimora: <strong>{{ formattaData(pianta.impianto) }}</strong></p>
      <p v-else-if="pianta.impianto_circa" class="prose feed-nb">Messa a dimora: <strong>{{ pianta.impianto_circa }}</strong> (data non certa)</p>

      <button class="delete" type="button" @click="daEliminare = true">Elimina pianta</button>
    </template>

    <ModalConferma
      :aperto="daEliminare"
      titolo="Eliminare questa pianta?"
      :messaggio="messaggioEliminaPianta"
      :caricamento="eliminando"
      :errore="erroreEliminazione"
      @conferma="eliminaPianta"
      @annulla="daEliminare = false; erroreEliminazione = null"
    />

    <LightboxFoto
      :foto="luce"
      :titolo="pianta ? store.titoloPianta(pianta) : ''"
      :ha-precedente="indiceLuce > 0"
      :ha-successivo="indiceLuce < fotoPianta.length - 1"
      :indice="indiceLuce"
      :totale="fotoPianta.length"
      @chiudi="luce = null"
      @naviga="dir => { luce = fotoPianta[indiceLuce + dir] }"
      @elimina="daEliminareFoto = luce"
    />

    <ModalConferma
      :aperto="!!daEliminareFoto"
      titolo="Eliminare questa foto?"
      messaggio="Questa azione non può essere annullata."
      :caricamento="eliminandoFoto"
      :errore="erroreEliminazioneFoto"
      @conferma="confermaEliminaFoto"
      @annulla="daEliminareFoto = null; erroreEliminazioneFoto = null"
    />

    <ToastCura ref="toastCura" @errore="e => erroreCura = e" />
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useDatiStore } from '@/stores/dati'
import { usePianteApi } from '@/composables/usePianteApi'
import { useGalleria } from '@/composables/useGalleria'
import { urlMiniatura } from '@/composables/useWikimedia'
import { creditoFoto, etichettaLivello, fotoVoce, varietaNelTitolo } from '@/utils/catalogo'
import { nomeComuneVoce } from '@/utils/nomeScientifico'
import NomeScientifico from '@/components/NomeScientifico.vue'
import { disegnoForma } from '@/utils/forme'
import { valutaCura, cureUrgentiPianta, stagione, tipiCuraPianta } from '@/composables/useCure'
import { classificaConcimiPerFabbisogno, formattaNPK } from '@/composables/useConcimi'
import { LABEL_CURA, iconaCura, iconaEsigenza, capitalizza } from '@/composables/useCureVisual'
import { programmaIrrigazioneEffettivo } from '@/composables/useIrrigazioneAuto'
import ModalConferma from '@/components/ModalConferma.vue'
import LightboxFoto from '@/components/LightboxFoto.vue'
import ToastCura from '@/components/ToastCura.vue'
import Icon from '@/components/Icon.vue'
import Spinner from '@/components/Spinner.vue'

const route  = useRoute()
const router = useRouter()
const store  = useDatiStore()
const pianteApi = usePianteApi()
const galleria = useGalleria()

const salvando   = ref(null)
const erroreCura = ref(null)
const toastCura  = ref(null)
const daEliminare = ref(false)
const eliminando  = ref(false)
const erroreEliminazione = ref(null)

const fotoPianta    = ref([])
const luce          = ref(null)
const daEliminareFoto = ref(null)
const eliminandoFoto  = ref(false)
const erroreEliminazioneFoto = ref(null)
const indiceFotoCorrente = ref(0)

// La galleria in cima alla scheda: le foto personali se ci sono, altrimenti
// come ripiego l'immagine della voce del catalogo (licenze
// CC0/CC BY/CC BY-SA — mai selezionata visivamente una per una, va citata
// l'attribuzione richiesta dalla licenza). Solo header testuale se manca
// anche quella.
const fotoHero = computed(() => {
  const img = fotoVoce(specie.value)
  return img ? { url: img.url, thumbUrl: urlMiniatura(img.url, 800), fallback: true, immagine: img } : null
})
// Attribuzione richiesta dalla licenza (TASL), senza nominare il sito da cui viene la foto
const credito = computed(() => creditoFoto(fotoHero.value?.immagine))
// Senza nessuna foto (né della galleria né del catalogo), il disegno della forma della pianta
const disegno = computed(() => (fotoPianta.value.length ? null : disegnoForma(specie.value)))
const hasPhotos = computed(() => fotoPianta.value.length > 0)
const soloHero  = computed(() => !hasPhotos.value && !!fotoHero.value)
const slides    = computed(() => (hasPhotos.value ? fotoPianta.value : (fotoHero.value ? [fotoHero.value] : [])))

// Prima tutte le foto condividevano lo stesso alt (solo il nome specie):
// uno screen reader sentiva testo identico per ogni slide. Con più di una
// foto si numera; con una sola il nome basta.
function altFoto(i) {
  const nome = pianta.value ? store.titoloPianta(pianta.value) : ''
  return slides.value.length > 1 ? `${nome} — foto ${i + 1}` : nome
}

// Pallini della galleria in sincrono con lo scorrimento (porta della logica
// del mockup, adattata a un ref Vue).
function onGtrackScroll(e) {
  const el = e.target
  const n = slides.value.length
  if (!n) return
  const i = Math.round(el.scrollLeft / (el.scrollWidth / n))
  indiceFotoCorrente.value = Math.min(i, n - 1)
}

// Solo una foto vera (path presente) apre il lightbox; l'immagine di ripiego
// della specie non è una foto della galleria.
function apriLuce(f) {
  if (f?.path) luce.value = f
}

const LABEL_COLTIVATO_IN = { vaso: 'in vaso', terra: 'in terra', acqua: 'in acqua' }
function labelColtivatoIn(coltivatoIn) { return LABEL_COLTIVATO_IN[coltivatoIn] ?? 'in terra' }
function iconaColtivatoIn(coltivatoIn) { return coltivatoIn in LABEL_COLTIVATO_IN ? coltivatoIn : 'terra' }

const indiceLuce = computed(() => luce.value ? fotoPianta.value.findIndex(f => f.path === luce.value.path) : -1)

// Solo per la visualizzazione: pianta.impianto resta "yyyy-mm-dd" ovunque
// altrove (è anche il formato richiesto da <input type="date"> nel form di
// modifica). Niente new Date(): eviterebbe il fuso orario invece di
// aggirarlo, dato che una stringa "yyyy-mm-dd" viene interpretata come
// UTC mentre toLocaleDateString formatta nel fuso locale.
const MESI = ['gennaio', 'febbraio', 'marzo', 'aprile', 'maggio', 'giugno', 'luglio', 'agosto', 'settembre', 'ottobre', 'novembre', 'dicembre']
function formattaData(iso) {
  if (!iso) return ''
  const [anno, mese, giorno] = iso.split('-').map(Number)
  if (!anno || !mese || !giorno) return iso
  return `${giorno} ${MESI[mese - 1]} ${anno}`
}

const messaggioEliminaPianta = computed(() => {
  const n = fotoPianta.value.length
  if (!n) return 'Questa azione non può essere annullata.'
  return n === 1
    ? 'Questa azione non può essere annullata. Verrà eliminata anche la foto associata.'
    : `Questa azione non può essere annullata. Verranno eliminate anche le ${n} foto associate.`
})

async function caricaFotoPianta(id) {
  if (!id) { fotoPianta.value = []; return }
  try {
    fotoPianta.value = await galleria.listaFoto(id)
  } catch {
    fotoPianta.value = []
  } finally {
    indiceFotoCorrente.value = 0
  }
}

onMounted(() => caricaFotoPianta(route.params.id))
watch(() => route.params.id, (id) => caricaFotoPianta(id))

async function confermaEliminaFoto() {
  if (!daEliminareFoto.value) return
  eliminandoFoto.value = true
  erroreEliminazioneFoto.value = null
  try {
    await galleria.elimina(daEliminareFoto.value)
    fotoPianta.value = fotoPianta.value.filter(f => f.path !== daEliminareFoto.value.path)
    if (luce.value?.path === daEliminareFoto.value.path) luce.value = null
    daEliminareFoto.value = null
  } catch {
    erroreEliminazioneFoto.value = 'Non sono riuscito a eliminare la foto. Riprova.'
  } finally {
    eliminandoFoto.value = false
  }
}

const pianta = computed(() => {
  if (!store.piante) return null
  const p = store.piante[route.params.id]
  return p ? { id: route.params.id, ...p } : null
})

const specie = computed(() =>
  pianta.value ? store.vocePianta(pianta.value) : null
)

// Titolo: il nome scientifico; sotto, il nome comune italiano quando c'è (per una cultivar senza l'epiteto, già nel titolo)
const nomeComune = computed(() => nomeComuneVoce(specie.value))

// Sinonimi e altri nomi comuni (specie.nomi_alternativi, separati da " | "),
// limitati ai primi tre per non allungare il titolo
const nomiAlternativi = computed(() => {
  const alt = specie.value?.nomi_alternativi
  return Array.isArray(alt) ? alt.slice(0, 3).join(', ') : ''
})

// Il nome con cui la pianta era conosciuta, quando è collegata a un sinonimo: la pagina mostra il nome accettato
const nomeNoto = computed(() => specie.value?.nome_noto ?? '')
const soprannome = computed(() => pianta.value?.soprannome || null)
const varietaTitolo = computed(() => varietaNelTitolo(specie.value, pianta.value?.varieta))
// Da quale livello vengono descrizione e cure, quando non sono della voce stessa («del genere Hedera»)
const livelloDescrizione = computed(() => etichettaLivello(specie.value?.livelli?.descrizione))
const livelloCure = computed(() => etichettaLivello(specie.value?.livelli?.manutenzione))

// Presente solo per le specie annuali/biennali curate dalla tab
// Coltivazione del form specie (vedi SelettoreSpecie.vue) — assente per le
// perenni, dove semina/trapianto non si applicano.
const coltivazione = computed(() => specie.value?.coltivazione ?? null)

const contestoCura = computed(() => ({
  ...store.contestoMeteoPianta(pianta.value),
  programmaAutomatico: programmaIrrigazioneEffettivo(route.params.id, pianta.value?.zona, pianta.value?.sottozona, store.programmiIrrigazione)?.ogniGiorni ?? null,
}))

// La potatura non è mai valutata per urgenza (vedi tipiCuraPianta): resta
// però in coda come riga registrabile ("ultima: N giorni fa", bottone "Fatto").
const tipiCura = computed(() => [...tipiCuraPianta(pianta.value, specie.value), 'potatura'])

const giorniDaPotatura = computed(() => {
  const s = pianta.value?.ultima_cura?.potatura
  if (!s) return null
  return Math.floor((Date.now() - new Date(s).getTime()) / 86400000)
})

// Il concime usato nell'ultima concimazione, se registrato (cure per zona).
const ultimoConcime = computed(() => store.concimi?.[pianta.value?.ultimo_concime_id] ?? null)

function statoCura(tipo) {
  if (tipo === 'potatura') {
    return giorniDaPotatura.value == null
      ? 'mai registrata'
      : `ultima: ${giorniDaPotatura.value} giorni fa`
  }
  return valutaCura(pianta.value, specie.value, tipo, contestoCura.value).label ?? 'non configurata'
}

const cureUrgenti = computed(() =>
  pianta.value ? cureUrgentiPianta(pianta.value, specie.value, contestoCura.value) : []
)
// Per colorare in rosa la riga urgente direttamente in "Stato cure" invece
// di un alert separato che duplica lo stesso identico comando "registra".
const tipiUrgenti = computed(() => new Set(cureUrgenti.value.map(c => c.tipo)))

const fabbisognoNpk = computed(() => specie.value?.manutenzione?.npk?.[stagione()] ?? null)
// Solo i primi 3: la dispensa può avere una decina di concimi, l'intera
// classifica affollerebbe la sezione senza aggiungere utilità oltre i
// migliori candidati.
const classificaConcimiPianta = computed(() =>
  fabbisognoNpk.value ? classificaConcimiPerFabbisogno(fabbisognoNpk.value, store.concimi).slice(0, 3) : []
)

async function registraCura(tipo) {
  if (!pianta.value || salvando.value) return
  salvando.value = tipo
  erroreCura.value = null
  const id = pianta.value.id
  const valorePrecedente = pianta.value.ultima_cura?.[tipo] ?? null
  const concimePrecedente = pianta.value.ultimo_concime_id ?? null
  try {
    await pianteApi.registraCura(id, tipo)
    toastCura.value?.apri(id, tipo, valorePrecedente, concimePrecedente)
  } catch {
    erroreCura.value = { tipo, messaggio: 'Non sono riuscito a registrare la cura. Riprova.' }
  } finally {
    salvando.value = null
  }
}

async function eliminaPianta() {
  if (!pianta.value) return
  eliminando.value = true
  erroreEliminazione.value = null
  const id = pianta.value.id
  try {
    await galleria.eliminaCartella(id)
    await pianteApi.eliminaPianta(id)
    router.push('/piante')
  } catch {
    erroreEliminazione.value = 'Non sono riuscito a eliminare la pianta. Riprova.'
  } finally {
    eliminando.value = false
  }
}
</script>

<style scoped>
/* Header foto a tutta larghezza, a filo del bordo superiore del contenuto. */
.phead-photo { margin: -28px -16px 0; }
.phead-credit {
  margin: 6px 0 0;
  font: 400 10.5px/1.4 var(--font-sans); color: var(--ink-soft);
  overflow-wrap: anywhere;
}
.phead-credit a { color: inherit; text-decoration: underline; text-decoration-color: color-mix(in srgb, currentColor 40%, transparent); text-underline-offset: 2px; }
.phead-credit a:hover { color: var(--ink); }
.livello { font: 400 12px/1.4 var(--font-sans); color: var(--ink-soft); margin: -4px 0 8px; }

/* Disegno della forma (nessuna foto disponibile): una pagina del taccuino, firmata in basso a destra
   come un acquerello. La firma è in Fraunces, il carattere dei titoli. */
.pdis { position: relative; margin: 14px 0 0; max-width: 420px; }
.pdis img { display: block; width: 100%; aspect-ratio: 4 / 3; border-radius: 16px; }
.pdis__firma {
  position: absolute; right: 12px; bottom: 9px;
  font: italic 500 11px/1 var(--font-display); letter-spacing: .02em;
  /* Sulla carta del disegno, crema in entrambi i temi: inchiostro fisso, non il token che in scuro si schiarisce */
  color: #5a4e3e; opacity: .6; pointer-events: none;
}

/* Header testuale ridotto (nessuna foto disponibile). */
.phead-text { margin: -8px 0 4px; }
.phead-text__body { display: flex; align-items: flex-start; justify-content: space-between; gap: 12px; }
.phead-text__name {
  font: 700 24px/1.12 var(--font-display); color: var(--ink);
  letter-spacing: -0.01em; margin: 8px 0 2px; text-wrap: balance;
}
.phead-text__name .varieta { font-weight: 400; }
.phead-text .nome-comune {
  font: 500 15px/1.3 var(--font-display); color: var(--ink-mid); margin: 0 0 4px;
}
.phead-text__bino {
  font: 400 12.5px/1.4 var(--font-display);
  color: var(--ink-soft); margin: 0;
}
.phead-text__chips { display: flex; gap: 6px; flex-wrap: wrap; }
.phead-text__edit {
  flex: none; display: inline-flex; align-items: center; gap: 6px;
  font: 600 11px/1 var(--font-sans); color: var(--ink-mid);
  background: var(--cream-dark); border-radius: 999px; padding: 8px 12px;
  text-decoration: none;
}
.phead-text__edit svg { width: 12px; height: 12px; }

/* Stato cure: .care* / .care-act* / .feed-nb / .notelist ora globali in main.css.
   Le due varianti sotto sono specifiche di questa vista: una riga urgente
   (stesso colore del bottone .care-act--rose) e un errore di salvataggio. */
.care__d--urgente { color: var(--rose-ink); }
.care__d--err { color: var(--rose-ink); }

/* "La specie": più .kv consecutivi (uno per sotto-gruppo, vedi template)
   invece di un'unica griglia — serve solo lo spazio tra un gruppo e il
   successivo, il primo resta attaccato al testo della descrizione. */
.kv + .field-label { margin-top: 16px; }
</style>
