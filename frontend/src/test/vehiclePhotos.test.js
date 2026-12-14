import assert from 'node:assert/strict'
import { existsSync } from 'node:fs'
import test from 'node:test'
import { resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

import { getVehiclePhoto } from '../services/vehiclePhotos.js'

const publicDirectory = fileURLToPath(new URL('../../public/', import.meta.url))
const demoVehiclesWithImages = [
  ['Chevrolet', 'Onix'],
  ['Chevrolet', 'S10'],
  ['Citroen', 'Berlingo'],
  ['Citroen', 'C4 Cactus'],
  ['Fiat', 'Cronos'],
  ['Fiat', 'Strada'],
  ['Fiat', 'Titano'],
  ['Peugeot', '208'],
  ['Ford', 'Ranger'],
  ['Hyundai', 'HB20'],
  ['Iveco', 'Daily'],
  ['Jeep', 'Renegade'],
  ['Mercedes', 'Sprinter'],
  ['Nissan', 'Frontier'],
  ['Nissan', 'Kicks'],
  ['Peugeot', 'Landtrek'],
  ['Peugeot', 'Partner'],
  ['Peugeot', 'Partner 2'],
  ['RAM', '1500'],
  ['Renault', 'Alaskan'],
  ['Renault', 'Kangoo'],
  ['Renault', 'Sandero'],
  ['Toyota', 'Corolla'],
  ['Toyota', 'Corolla Cross'],
  ['Toyota', 'Hilux'],
  ['Toyota', 'Hilux 2'],
  ['Volkswagen', 'Amarok'],
  ['Volkswagen', 'Amarok 2'],
  ['Volkswagen', 'T-Cross'],
  ['Volkswagen', 'Virtus'],
]

test('all supplied vehicle images map to local catalog vehicles', () => {
  assert.equal(demoVehiclesWithImages.length, 30)
  for (const [brand, model] of demoVehiclesWithImages) {
    const photo = getVehiclePhoto({ brand, model })

    assert.ok(photo, `Missing photo mapping for ${brand} ${model}`)
    assert.ok(existsSync(resolve(publicDirectory, photo.src.slice(1))), photo.src)
  }
})

test('vehicles without an exact matching supplied image use the category fallback', () => {
  assert.equal(getVehiclePhoto({ brand: 'Toyota', model: 'Yaris' }), null)
})

test('the provided RentaRuedas logo is included in public assets', () => {
  assert.ok(existsSync(resolve(publicDirectory, 'images/brand/rentaruedas-logo.png')))
})
