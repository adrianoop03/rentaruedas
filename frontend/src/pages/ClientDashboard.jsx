import { useEffect, useState } from 'react'
import AppHeader from '../components/AppHeader.jsx'
import Notice from '../components/Notice.jsx'
import ReservationRow from '../components/ReservationRow.jsx'
import VehicleCard from '../components/VehicleCard.jsx'
import { apiRequest } from '../services/api.js'
import {
  getDefaultRentalTimes,
  fromDateTimeLocal,
} from '../services/format.js'

const useOptions = [
  ['ciudad', 'Ciudad'],
  ['familiar', 'Viaje familiar'],
  ['trabajo', 'Trabajo'],
  ['carga', 'Carga'],
  ['mixto', 'Uso mixto'],
]

export default function ClientDashboard({ user, onLogout }) {
  const [activeView, setActiveView] = useState('recommend')
  const [rentalTimes] = useState(getDefaultRentalTimes)
  const [form, setForm] = useState({
    passengers: '2',
    usage: 'ciudad',
    budget_ars_per_day: '100000',
    pickup_at: rentalTimes.pickup,
    return_at: rentalTimes.returned,
  })
  const [recommendations, setRecommendations] = useState([])
  const [reservations, setReservations] = useState([])
  const [notice, setNotice] = useState(null)
  const [busy, setBusy] = useState(false)
  const [busyVehicle, setBusyVehicle] = useState(null)

  async function loadReservations() {
    try {
      const result = await apiRequest('/api/reservations')
      setReservations(result.reservations)
    } catch (error) {
      setNotice({ message: error.message, variant: 'error' })
    }
  }

  useEffect(() => {
    let active = true
    apiRequest('/api/reservations')
      .then((result) => {
        if (active) setReservations(result.reservations)
      })
      .catch((error) => {
        if (active) setNotice({ message: error.message, variant: 'error' })
      })
    return () => {
      active = false
    }
  }, [])

  function updateForm(event) {
    setForm((current) => ({ ...current, [event.target.name]: event.target.value }))
  }

  async function search(event) {
    event.preventDefault()
    setBusy(true)
    setNotice(null)
    setRecommendations([])
    try {
      const result = await apiRequest('/api/recommendations', {
        method: 'POST',
        body: {
          passengers: Number(form.passengers),
          usage: form.usage,
          budget_ars_per_day: Number(form.budget_ars_per_day),
          pickup_at: fromDateTimeLocal(form.pickup_at),
          return_at: fromDateTimeLocal(form.return_at),
        },
      })
      setRecommendations(result.recommendations)
      if (result.recommendations.length === 0) {
        setNotice({
          message: 'No encontramos opciones con esos requisitos y fechas. Probá ampliar el presupuesto o cambiar el horario.',
          variant: 'info',
        })
      }
    } catch (error) {
      setNotice({ message: error.message, variant: 'error' })
    } finally {
      setBusy(false)
    }
  }

  async function reserve(vehicle) {
    setBusyVehicle(vehicle.id)
    setNotice(null)
    try {
      const result = await apiRequest('/api/reservations', {
        method: 'POST',
        body: {
          vehicle_id: vehicle.id,
          pickup_at: fromDateTimeLocal(form.pickup_at),
          return_at: fromDateTimeLocal(form.return_at),
        },
      })
      setNotice({
        message: `Reserva confirmada para ${result.reservation.vehicle}. Tenés una ventana aproximada de una hora para retirar y devolver.`,
        variant: 'success',
      })
      setRecommendations((current) =>
        current.filter((item) => item.id !== vehicle.id),
      )
      await loadReservations()
    } catch (error) {
      setNotice({ message: error.message, variant: 'error' })
    } finally {
      setBusyVehicle(null)
    }
  }

  async function cancelReservation(reservation) {
    if (!window.confirm(`¿Cancelar la reserva de ${reservation.vehicle}?`)) return
    try {
      await apiRequest(`/api/reservations/${reservation.id}/cancel`, {
        method: 'POST',
        body: {},
      })
      setNotice({ message: 'La reserva fue cancelada.', variant: 'success' })
      await loadReservations()
    } catch (error) {
      setNotice({ message: error.message, variant: 'error' })
    }
  }

  return (
    <div className="app-shell">
      <AppHeader
        activeView={activeView}
        onLogout={onLogout}
        onNavigate={setActiveView}
        user={user}
      />
      <main className="page-container">
        {activeView === 'recommend' ? (
          <>
            <section className="welcome-row">
              <div>
                <p className="eyebrow">Hola, {user.full_name.split(' ')[0]}</p>
                <h1>¿A dónde vamos hoy?</h1>
                <p className="muted">Contanos qué necesitás y buscamos opciones para tu viaje.</p>
              </div>
              <div className="welcome-stamp" aria-hidden="true">AR<br />24+</div>
            </section>

            <section className="search-panel">
              <div className="section-heading">
                <div>
                  <p className="eyebrow">Recomendador local</p>
                  <h2>Encontrá tu próximo vehículo</h2>
                </div>
                <span className="local-tag"><i /> Motor local · sin servicios externos</span>
              </div>
              <form className="search-grid" onSubmit={search}>
                <label>
                  ¿Cuántas personas?
                  <input
                    min="1"
                    max="20"
                    name="passengers"
                    onChange={updateForm}
                    required
                    type="number"
                    value={form.passengers}
                  />
                </label>
                <label>
                  Tipo de uso
                  <select name="usage" onChange={updateForm} value={form.usage}>
                    {useOptions.map(([value, label]) => (
                      <option key={value} value={value}>{label}</option>
                    ))}
                  </select>
                </label>
                <label>
                  Presupuesto diario
                  <input
                    min="1"
                    name="budget_ars_per_day"
                    onChange={updateForm}
                    required
                    type="number"
                    value={form.budget_ars_per_day}
                  />
                </label>
                <label>
                  Retiro · ventana de 1 hora
                  <input
                    name="pickup_at"
                    onChange={updateForm}
                    required
                    type="datetime-local"
                    value={form.pickup_at}
                  />
                </label>
                <label>
                  Devolución · ventana de 1 hora
                  <input
                    min={form.pickup_at}
                    name="return_at"
                    onChange={updateForm}
                    required
                    type="datetime-local"
                    value={form.return_at}
                  />
                </label>
                <button className="button button-primary search-button" disabled={busy}>
                  {busy ? 'Buscando...' : 'Buscar recomendaciones'}
                  <span aria-hidden="true">→</span>
                </button>
              </form>
              <p className="form-footnote">
                Reglas locales: modelos 2024+, capacidad, uso, presupuesto y disponibilidad para el horario.
              </p>
            </section>

            {notice && <Notice variant={notice.variant}>{notice.message}</Notice>}

            {recommendations.length > 0 && (
              <section className="recommendations-section">
                <div className="section-heading">
                  <div>
                    <p className="eyebrow">Resultados para tu búsqueda</p>
                    <h2>Opciones que te pueden servir</h2>
                  </div>
                  <span className="result-count">{recommendations.length} opciones</span>
                </div>
                <div className="vehicle-grid">
                  {recommendations.map((vehicle) => (
                    <VehicleCard
                      explanation={vehicle.explanation}
                      key={vehicle.id}
                      onReserve={() => reserve(vehicle)}
                      vehicle={vehicle}
                    />
                  ))}
                </div>
                {busyVehicle && <p className="muted">Confirmando reserva...</p>}
              </section>
            )}

            <section className="trust-strip">
              <span className="trust-icon" aria-hidden="true">✦</span>
              <p><strong>Recomendaciones transparentes.</strong> Cada opción explica los datos que coinciden con tu búsqueda.</p>
              <span className="trust-label">MODO LOCAL</span>
            </section>
          </>
        ) : (
          <section className="content-section">
            <div className="section-heading">
              <div>
                <p className="eyebrow">Tu actividad</p>
                <h1>Mis reservas</h1>
                <p className="muted">Podés cancelar una reserva hasta 12 horas antes del retiro.</p>
              </div>
              <button className="button button-outline" onClick={() => setActiveView('recommend')}>
                Buscar vehículos
              </button>
            </div>
            {notice && <Notice variant={notice.variant}>{notice.message}</Notice>}
            {reservations.length ? (
              <div className="data-list">
                {reservations.map((reservation) => (
                  <ReservationRow
                    key={reservation.id}
                    onCancel={() => cancelReservation(reservation)}
                    reservation={reservation}
                  />
                ))}
              </div>
            ) : (
              <div className="empty-state">
                <span aria-hidden="true">🚘</span>
                <h2>Todavía no tenés reservas</h2>
                <p>Cuando elijas un vehículo, vas a encontrarlo acá.</p>
                <button className="button button-primary" onClick={() => setActiveView('recommend')}>
                  Explorar vehículos
                </button>
              </div>
            )}
          </section>
        )}
      </main>
      <footer className="app-footer">
        <span>Renta-Ruedas</span><span>Catálogo demostrativo · Programación 2</span>
      </footer>
    </div>
  )
}
