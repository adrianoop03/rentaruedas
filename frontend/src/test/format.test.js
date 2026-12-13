import assert from 'node:assert/strict'
import test from 'node:test'

import {
  formatCurrency,
  formatDateTime,
  fromDateTimeLocal,
  getDefaultRentalTimes,
} from '../services/format.js'

test('converts an Argentina wall-clock time to UTC for the API', () => {
  assert.equal(
    fromDateTimeLocal('2026-12-15T10:00'),
    '2026-12-15T13:00:00.000Z',
  )
})

test('formats reservation dates in Argentina local time', () => {
  assert.match(formatDateTime('2026-12-15T13:00:00.000Z'), /10:00/)
})

test('formats rent prices as Argentine pesos', () => {
  assert.match(formatCurrency(55000), /55\.000/)
})

test('provides default pickup and return windows', () => {
  const { pickup, returned } = getDefaultRentalTimes()

  assert.match(pickup, /^\d{4}-\d{2}-\d{2}T10:00$/)
  assert.match(returned, /^\d{4}-\d{2}-\d{2}T10:00$/)
  assert.notEqual(pickup, returned)
})
