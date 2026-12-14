import { useEffect, useRef, useState } from 'react'
import AppHeader from '../components/AppHeader.jsx'
import ContractPreview from '../components/ContractPreview.jsx'
import Notice from '../components/Notice.jsx'
import ReservationModal from '../components/ReservationModal.jsx'
import ReservationRow from '../components/ReservationRow.jsx'
import VehicleCard from '../components/VehicleCard.jsx'
import ClientProfile from './ClientProfile.jsx'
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
  const [activeView, setActiveView] = useState('home')
  const [profileUser, setProfileUser] = useState(user)
  const [rentalTimes] = useState(getDefaultRentalTimes)
  const [bookingTimes, setBookingTimes] = useState(getDefaultRentalTimes)
  const [form, setForm] = useState({
    passengers: '2',
    usage: 'ciudad',
    budget_ars_per_day: '100000',
    pickup_at: rentalTimes.pickup,
    return_at: rentalTimes.returned,
  })
  const [vehicles, setVehicles] = useState([])
  const [recommendations, setRecommendations] = useState([])
  const [reservations, setReservations] = useState([])
  const [bookingVehicle, setBookingVehicle] = useState(null)
  const [draftReservation, setDraftReservation] = useState(null)
  const [acceptanceReservation, setAcceptanceReservation] = useState(null)
  const [notice, setNotice] = useState(null)
  const [busy, setBusy] = useState(false)
  const [busyVehicle, setBusyVehicle] = useState(null)
  const paymentReturnHandled = useRef(false)

  async function loadReservations() {
    try {
      const result = await apiRequest('/api/reservations')
      setReservations(result.reservations)
    } catch (error) {
      setNotice({ message: error.message, variant: 'error' })
    }
  }

  async function loadVehicles() {
    try {
      const result = await apiRequest('/api/vehicles')
      setVehicles(result.vehicles)
    } catch (error) {
      setNotice({ message: error.message, variant: 'error' })
    }
  }

  useEffect(() => {
    let active = true
    Promise.all([
      apiRequest('/api/vehicles'),
      apiRequest('/api/reservations'),
    ])
      .then(([vehicleResult, reservationResult]) => {
        if (!active) return
        setVehicles(vehicleResult.vehicles)
        setReservations(reservationResult.reservations)
      })
      .catch((error) => {
        if (active) setNotice({ message: error.message, variant: 'error' })
      })
    return () => {
      active = false
    }
  }, [])

  useEffect(() => {
    const params = new URLSearchParams(window.location.search)
    const paymentStatus = params.get('mp_status')
    if (!paymentStatus || paymentReturnHandled.current) return
    paymentReturnHandled.current = true
    const paymentId = params.get('payment_id') || params.get('collection_id')
    const externalReference = params.get('external_reference')
    const contractId = params.get('contract_id')
    window.history.replaceState({}, '', window.location.pathname)

    if (!paymentId || !externalReference || !contractId) {
      Promise.resolve().then(() => setNotice({
        message: paymentStatus === 'success'
          ? 'Mercado Pago no devolvió los datos necesarios para verificar el pago. Actualizá tus reservas antes de volver a pagar.'
          : 'El pago no se completó. Podés volver a intentarlo desde tus reservas.',
        variant: paymentStatus === 'success' ? 'error' : 'info',
      }))
      return
    }

    apiRequest(`/api/contracts/${contractId}/mercadopago/verify`, {
      method: 'POST',
      body: { payment_id: paymentId, external_reference: externalReference },
    })
      .then(async (result) => {
        setNotice(result.status === 'approved'
          ? { message: 'Pago aprobado y registrado correctamente.', variant: 'success' }
          : { message: `El pago todavía figura como ${result.status}. Revisá nuevamente en unos minutos.`, variant: 'info' })
        const updated = await apiRequest('/api/reservations')
        setReservations(updated.reservations)
      })
      .catch((error) => setNotice({ message: error.message, variant: 'error' }))
  }, [])

  function updateForm(event) {
    setForm((current) => ({ ...current, [event.target.name]: event.target.value }))
  }

  function openBooking(vehicle) {
    setBookingTimes(getDefaultRentalTimes())
    setBookingVehicle(vehicle)
  }

  function updateBookingTimes(event) {
    setBookingTimes((current) => ({ ...current, [event.target.name]: event.target.value }))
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

  async function reserve(event) {
    event.preventDefault()
    if (!bookingVehicle) return
    setBusyVehicle(bookingVehicle.id)
    setNotice(null)
    try {
      const result = await apiRequest('/api/reservations', {
        method: 'POST',
        body: {
          vehicle_id: bookingVehicle.id,
          pickup_at: fromDateTimeLocal(bookingTimes.pickup),
          return_at: fromDateTimeLocal(bookingTimes.returned),
        },
      })
      setBookingVehicle(null)
      setDraftReservation(result.reservation)
      setRecommendations((current) =>
        current.filter((item) => item.id !== result.reservation.vehicle_id),
      )
      await Promise.all([loadReservations(), loadVehicles()])
    } catch (error) {
      setNotice({ message: error.message, variant: 'error' })
    } finally {
      setBusyVehicle(null)
    }
  }

  async function payWithMercadoPago(reservation) {
    setNotice(null)
    try {
      const result = await apiRequest(
        `/api/contracts/${reservation.contract_id}/mercadopago/preference`,
        { method: 'POST', body: {} },
      )
      window.location.assign(result.checkout_url)
    } catch (error) {
      setNotice({ message: error.message, variant: 'error' })
    }
  }

  async function acceptContract(fullName) {
    if (!acceptanceReservation) return
    try {
      await apiRequest(
        `/api/contracts/${acceptanceReservation.contract_id}/pickup-acknowledgment`,
        {
          method: 'POST',
          body: { accepted: true, full_name: fullName },
        },
      )
      setAcceptanceReservation(null)
      setNotice({ message: 'Aceptación del contrato registrada. Ya podés continuar al pago.', variant: 'success' })
      await loadReservations()
    } catch (error) {
      setNotice({ message: error.message, variant: 'error' })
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
        {notice && <Notice variant={notice.variant}>{notice.message}</Notice>}
        {activeView === 'home' && (
          <>
            <section className="welcome-row">
              <div>
                <p className="eyebrow">Hola, {user.full_name.split(' ')[0]}</p>
                <h1>Encontrá tu próximo vehículo</h1>
                <p className="muted">Explorá la flota disponible y elegí el vehículo para tu viaje.</p>
              </div>
              <button className="button button-outline" onClick={() => setActiveView('recommend')}>
                Recomendador IA
              </button>
            </section>
            <section className="recommendations-section home-catalog">
              <div className="section-heading">
                <div>
                  <p className="eyebrow">Catálogo</p>
                  <h2>Vehículos disponibles</h2>
                </div>
                <span className="result-count">{vehicles.length} vehículos</span>
              </div>
              {vehicles.length ? (
                <div className="vehicle-grid">
                  {vehicles.map((vehicle) => (
                    <VehicleCard
                      key={vehicle.id}
                      onReserve={() => openBooking(vehicle)}
                      vehicle={vehicle}
                    />
                  ))}
                </div>
              ) : (
                <div className="empty-state"><span aria-hidden="true">🚘</span><h2>No hay vehículos disponibles</h2><p>Volvé a consultar más tarde.</p></div>
              )}
            </section>
          </>
        )}

        {activeView === 'recommend' && (
          <>
            <section className="welcome-row">
              <div>
                <p className="eyebrow">Recomendador local</p>
                <h1>¿A dónde vamos hoy?</h1>
                <p className="muted">Encontrá opciones que coincidan con tus necesidades.</p>
              </div>
              <span className="local-tag"><i /> Reglas locales</span>
            </section>
            <section className="search-panel">
              <div className="section-heading">
                <div>
                  <p className="eyebrow">Búsqueda inteligente</p>
                  <h2>Contanos qué necesitás</h2>
                </div>
              </div>
              <form className="search-grid" onSubmit={search}>
                <label>
                  ¿Cuántas personas?
                  <input min="1" max="20" name="passengers" onChange={updateForm} required type="number" value={form.passengers} />
                </label>
                <label>
                  Tipo de uso
                  <select name="usage" onChange={updateForm} value={form.usage}>
                    {useOptions.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
                  </select>
                </label>
                <label>
                  Presupuesto diario
                  <input min="1" name="budget_ars_per_day" onChange={updateForm} required type="number" value={form.budget_ars_per_day} />
                </label>
                <label>
                  Retiro
                  <input name="pickup_at" onChange={updateForm} required type="datetime-local" value={form.pickup_at} />
                </label>
                <label>
                  Devolución
                  <input min={form.pickup_at} name="return_at" onChange={updateForm} required type="datetime-local" value={form.return_at} />
                </label>
                <button className="button button-primary search-button" disabled={busy}>
                  {busy ? 'Buscando...' : 'Buscar recomendaciones'} <span aria-hidden="true">→</span>
                </button>
              </form>
              <p className="form-footnote">Filtra por disponibilidad, capacidad, uso, año modelo y presupuesto.</p>
            </section>
            {recommendations.length > 0 && (
              <section className="recommendations-section">
                <div className="section-heading">
                  <div><p className="eyebrow">Resultados</p><h2>Opciones para tu viaje</h2></div>
                  <span className="result-count">{recommendations.length} opciones</span>
                </div>
                <div className="vehicle-grid">
                  {recommendations.map((vehicle) => (
                    <VehicleCard
                      explanation={vehicle.explanation}
                      key={vehicle.id}
                      onReserve={() => openBooking(vehicle)}
                      vehicle={vehicle}
                    />
                  ))}
                </div>
              </section>
            )}
          </>
        )}

        {activeView === 'reservations' && (
          <section className="content-section">
            <div className="section-heading">
              <div>
                <p className="eyebrow">Tu actividad</p>
                <h1>Mis reservas</h1>
                <p className="muted">El contrato se acepta en el retiro; luego podrás pagar el saldo con Mercado Pago.</p>
              </div>
              <button className="button button-outline" onClick={() => setActiveView('home')}>Explorar vehículos</button>
            </div>
            {reservations.length ? (
              <div className="data-list">
                {reservations.map((reservation) => (
                  <ReservationRow
                    key={reservation.id}
                    onAcceptContract={() => setAcceptanceReservation(reservation)}
                    onCancel={() => cancelReservation(reservation)}
                    onPay={() => payWithMercadoPago(reservation)}
                    reservation={reservation}
                  />
                ))}
              </div>
            ) : (
              <div className="empty-state">
                <span aria-hidden="true">🚘</span>
                <h2>Todavía no tenés reservas</h2>
                <p>Cuando elijas un vehículo, vas a encontrarlo acá.</p>
                <button className="button button-primary" onClick={() => setActiveView('home')}>Explorar vehículos</button>
              </div>
            )}
          </section>
        )}
        {activeView === 'profile' && (
          <ClientProfile onUserUpdated={setProfileUser} user={profileUser} />
        )}
      </main>
      <footer className="app-footer">
        <span>Renta-Ruedas</span><span>Catálogo demostrativo · Programación 2</span>
      </footer>
      {bookingVehicle && (
        <ReservationModal
          busy={busyVehicle === bookingVehicle.id}
          dates={bookingTimes}
          onClose={() => setBookingVehicle(null)}
          onDateChange={updateBookingTimes}
          onSubmit={reserve}
          vehicle={bookingVehicle}
        />
      )}
      {draftReservation && (
        <ContractPreview
          onClose={() => setDraftReservation(null)}
          reservation={draftReservation}
        />
      )}
      {acceptanceReservation && (
        <ContractPreview
          onAccept={acceptContract}
          onClose={() => setAcceptanceReservation(null)}
          reservation={acceptanceReservation}
          userName={user.full_name}
        />
      )}
    </div>
  )
}
