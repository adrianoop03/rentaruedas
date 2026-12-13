import assert from 'node:assert/strict'
import { existsSync } from 'node:fs'
import test from 'node:test'
import { resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

import { getVehiclePhoto } from '../services/vehiclePhotos.js'

const publicDirectory = fileURLToPath(new URL('../../public/', import.meta.url))
const demoVehicles = [
  ['Fiat', 'Cronos'],
  ['Toyota', 'Yaris'],
  ['Peugeot', '208'],
  ['Chevrolet', 'Tracker'],
  ['Ford', 'Ranger'],
  ['Nissan', 'Frontier'],
  ['Fiat', 'Fiorino'],
]

test('all seeded demo vehicles have local photos and license attribution', () => {
  for (const [brand, model] of demoVehicles) {
    const photo = getVehiclePhoto({ brand, model })

    assert.ok(photo, `Missing photo mapping for ${brand} ${model}`)
    assert.ok(existsSync(resolve(publicDirectory, photo.src.slice(1))), photo.src)
    assert.ok(photo.credit, `Missing photo credit for ${brand} ${model}`)
    assert.ok(photo.licenseUrl, `Missing photo license for ${brand} ${model}`)
    assert.ok(photo.source, `Missing photo source for ${brand} ${model}`)
  }
})

test('unknown vehicles use the existing category illustration fallback', () => {
  assert.equal(getVehiclePhoto({ brand: 'Marca', model: 'Desconocido' }), null)
})
