import { useEffect, useState } from 'react'
import Notice from '../../components/Notice.jsx'
import ReservationRow from '../../components/ReservationRow.jsx'
import { apiRequest } from '../../services/api.js'

export default function ReservationsPage() {
  const [reservations, setReservations] = useState([])
  const [notice, setNotice] = useState(null)

  async function load() {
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

  async function createContract(reservation) {
    try {
      await apiRequest(`/api/reservations/${reservation.id}/contract`, { method: 'POST' })
      setNotice({ message: 'Contrato generado desde la reserva.', variant: 'success' })
      await load()
    } catch (error) {
      setNotice({ message: error.message, variant: 'error' })
    }
  }

  return (
    <section className="content-section">
      <div className="section-heading">
        <div>
          <p className="eyebrow">Operaciones</p>
          <h1>Reservas de clientes</h1>
          <p className="muted">Revisá los horarios y generá contratos para reservas confirmadas.</p>
        </div>
        <span className="local-tag"><i /> {reservations.length} registros</span>
      </div>
      {notice && <Notice variant={notice.variant}>{notice.message}</Notice>}
      {reservations.length ? (
        <div className="data-list">
          {reservations.map((reservation) => (
            <ReservationRow
              key={reservation.id}
              onCreateContract={() => createContract(reservation)}
              reservation={reservation}
            />
          ))}
        </div>
      ) : (
        <div className="empty-state"><span aria-hidden="true">🗓</span><h2>Sin reservas todavía</h2><p>Las nuevas reservas van a aparecer acá.</p></div>
      )}
    </section>
  )
}
