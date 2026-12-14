const photoFiles = new Set([
  'chevrolet_onix.png',
  'chevrolet_s10.png',
  'citroen_berlingo.png',
  'citroen_c4_cactus.png',
  'fiat_cronos.png',
  'fiat_strada.png',
  'fiat_titano.png',
  'ford_ranger.png',
  'hyundai_hb20.png',
  'iveco_daily.png',
  'jeep_renegade.png',
  'mercedes_sprinter.png',
  'nissan_frontier.png',
  'nissan_kicks.png',
  'peugeot_208.png',
  'peugeot_landtrek.png',
  'peugeot_partner.png',
  'peugeot_partner_2.png',
  'ram_1500.png',
  'renault_alaskan.png',
  'renault_kangoo.png',
  'renault_sandero.png',
  'toyota_corolla.png',
  'toyota_corolla_cross.png',
  'toyota_hilux.png',
  'toyota_hilux_2.png',
  'volkswagen_amarok.png',
  'volkswagen_amarok_2.png',
  'volkswagen_tcross.png',
  'volkswagen_virtus.png',
])

function slug(value) {
  return value
    .trim()
    .toLowerCase()
    .replace(/-/g, '')
    .replace(/[^a-z0-9]+/g, '_')
    .replace(/^_|_$/g, '')
}

export function getVehiclePhoto(vehicle) {
  const filename = `${slug(vehicle.brand)}_${slug(vehicle.model)}.png`
  return photoFiles.has(filename)
    ? { src: `/images/vehiculos/${filename}` }
    : null
}
