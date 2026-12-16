import {test} from 'node:test'
import assert from 'node:assert/strict'
import {example, validate} from './server/domain.mjs'

test('rechaza dos entradas para un evento con aforo completo', () => {
  const draft = structuredClone(example)
  draft.tickets.push({...draft.tickets[0], id: 't2', code: 'EJEMPLO-02'})
  assert.equal(validate(draft), 'No quedan cupos disponibles.')
})

test('rechaza dos entradas con el mismo código QR', () => {
  const draft = structuredClone(example)
  draft.events[0].capacity = 2
  draft.tickets.push({...draft.tickets[0], id: 't2'})
  assert.equal(validate(draft), 'Hay entradas duplicadas.')
})
