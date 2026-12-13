const photos = {
  'fiat cronos': {
    src: '/images/vehicles/fiat-cronos.jpg',
    credit: 'Arthur RPereira',
    license: 'CC0',
    source: 'https://commons.wikimedia.org/wiki/File:Fiat_Cronos_2025_front_end_with_headlights_off.jpg',
    licenseUrl: 'https://creativecommons.org/publicdomain/zero/1.0/',
  },
  'toyota yaris': {
    src: '/images/vehicles/toyota-yaris.jpg',
    credit: 'Alexander-93',
    license: 'CC BY-SA 4.0',
    source: 'https://commons.wikimedia.org/wiki/File:2024_Toyota_Yaris_Hybrid_130_(XP210)_IMG_9425.jpg',
    licenseUrl: 'https://creativecommons.org/licenses/by-sa/4.0/',
  },
  'peugeot 208': {
    src: '/images/vehicles/peugeot-208.jpg',
    credit: 'Alexander-93',
    license: 'CC BY-SA 4.0',
    source: 'https://commons.wikimedia.org/wiki/File:Peugeot_208_B_facelift_Automesse_Ludwigsburg_2024_IMG_1534.jpg',
    licenseUrl: 'https://creativecommons.org/licenses/by-sa/4.0/',
  },
  'chevrolet tracker': {
    src: '/images/vehicles/chevrolet-tracker.jpg',
    credit: 'Just a Man',
    license: 'CC BY 4.0',
    source: 'https://commons.wikimedia.org/wiki/File:2024_Chevrolet_Tracker_1.2_Turbo_AT.jpg',
    licenseUrl: 'https://creativecommons.org/licenses/by/4.0/',
  },
  'ford ranger': {
    src: '/images/vehicles/ford-ranger.jpg',
    credit: 'Just a Man',
    license: 'CC BY 4.0',
    source: 'https://commons.wikimedia.org/wiki/File:2024_Ford_Ranger_V6_Limited_(Argentina),_front_side.jpg',
    licenseUrl: 'https://creativecommons.org/licenses/by/4.0/',
  },
  'nissan frontier': {
    src: '/images/vehicles/nissan-frontier.jpg',
    credit: 'Bull-Doser',
    license: 'Dominio público',
    source: 'https://commons.wikimedia.org/wiki/File:2024_Nissan_Frontier_au_SIAM_2024.jpg',
    licenseUrl: 'https://commons.wikimedia.org/wiki/Commons:Licensing',
  },
  'fiat fiorino': {
    src: '/images/vehicles/fiat-fiorino.jpg',
    credit: 'Maxi-Napo-99',
    license: 'CC BY 4.0',
    source: 'https://commons.wikimedia.org/wiki/File:2023_Fiat_Fiorino_Endurance_1.4_Fire_Evo_(facelift).jpg',
    licenseUrl: 'https://creativecommons.org/licenses/by/4.0/',
  },
}

export function getVehiclePhoto(vehicle) {
  const key = `${vehicle.brand} ${vehicle.model}`.trim().toLowerCase()
  return photos[key] ?? null
}
