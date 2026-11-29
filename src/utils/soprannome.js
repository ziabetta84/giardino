// Soprannome di una pianta (29/11/2026): spazi ripetuti ridotti a uno, tolti ai lati, al più 60 caratteri, come vuole
// il vincolo piante_soprannome_valido del database. Vuoto o solo spazi = nessun soprannome (null).
export const LUNGHEZZA_SOPRANNOME = 60

export function normalizzaSoprannome(testo) {
  const t = String(testo ?? '').replace(/\s+/g, ' ').trim().slice(0, LUNGHEZZA_SOPRANNOME).trim()
  return t || null
}
