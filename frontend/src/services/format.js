export function formatCurrency(amount) {
  return new Intl.NumberFormat('es-AR', {
    style: 'currency',
    currency: 'ARS',
    maximumFractionDigits: 0,
  }).format(amount)
}

export function formatDateTime(value) {
  return new Intl.DateTimeFormat('es-AR', {
    dateStyle: 'medium',
    timeStyle: 'short',
    timeZone: 'America/Argentina/Buenos_Aires',
  }).format(new Date(value))
}

export function toDateTimeLocal(value) {
  const local = new Date(value.getTime() - value.getTimezoneOffset() * 60_000)
  return local.toISOString().slice(0, 16)
}

export function fromDateTimeLocal(value) {
  const [date, time] = value.split('T')
  const [year, month, day] = date.split('-').map(Number)
  const [hour, minute] = time.split(':').map(Number)
  const localAsUtc = Date.UTC(year, month - 1, day, hour, minute)
  const formatted = new Intl.DateTimeFormat('en-US', {
    timeZone: 'America/Argentina/Buenos_Aires',
    timeZoneName: 'longOffset',
  }).formatToParts(new Date(localAsUtc))
  const offset = formatted.find((part) => part.type === 'timeZoneName')?.value
  const match = offset?.match(/GMT([+-])(\d{2}):(\d{2})/)
  const offsetMinutes = match
    ? (match[1] === '-' ? -1 : 1) * (Number(match[2]) * 60 + Number(match[3]))
    : 0
  return new Date(localAsUtc - offsetMinutes * 60_000).toISOString()
}

export function getDefaultRentalTimes() {
  const dateFormatter = new Intl.DateTimeFormat('en-CA', {
    timeZone: 'America/Argentina/Buenos_Aires',
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
  })
  const pickupDate = new Date(Date.now() + 2 * 24 * 60 * 60 * 1000)
  const parts = dateFormatter.formatToParts(pickupDate)
  const year = Number(parts.find((part) => part.type === 'year')?.value)
  const month = Number(parts.find((part) => part.type === 'month')?.value)
  const day = Number(parts.find((part) => part.type === 'day')?.value)
  const pickup = `${year}-${String(month).padStart(2, '0')}-${String(day).padStart(2, '0')}T10:00`
  const nextDate = new Date(Date.UTC(year, month - 1, day + 1))
  const returned = `${nextDate.toISOString().slice(0, 10)}T10:00`

  return {
    pickup,
    returned,
  }
}
