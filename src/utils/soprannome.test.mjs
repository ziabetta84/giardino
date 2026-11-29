import { test } from 'node:test'
import assert from 'node:assert/strict'
import { normalizzaSoprannome } from './soprannome.js'

test('vuoto, solo spazi o assente: nessun soprannome', () => {
  for (const v of ['', '   ', '\n\t', null, undefined]) assert.equal(normalizzaSoprannome(v), null)
})

test('spazi ai lati tolti e ripetuti ridotti a uno', () => {
  assert.equal(normalizzaSoprannome('  La rosa   della\tnonna '), 'La rosa della nonna')
})

test('al più 60 caratteri, senza spazio finale dopo il taglio', () => {
  const lungo = 'a'.repeat(59) + ' bcd'
  const r = normalizzaSoprannome(lungo)
  assert.equal(r, 'a'.repeat(59))
  assert.ok(normalizzaSoprannome('x'.repeat(80)).length === 60)
})
