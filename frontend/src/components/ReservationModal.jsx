import { getVehiclePhoto } from '../services/vehiclePhotos.js'

export default function ReservationModal({
  vehicle,
  dates,
  busy,
  onClose,
  onDateChange,
  onSubmit,
}) {
  const photo = getVehiclePhoto(vehicle)

  return (
    <div className="modal-backdrop" onMouseDown={(event) => {
      if (event.target === event.currentTarget && !busy) onClose()
    }}>
      <section
        aria-labelledby="reservation-modal-title"
        aria-modal="true"
        className="modal-panel"
        role="dialog"
      >
        <div className="modal-heading">
          <div>
            <p className="eyebrow">Nueva reserva</p>
            <h2 id="reservation-modal-title">{vehicle.brand} {vehicle.model}</h2>
          </div>
          <button aria-label="Cerrar" className="icon-button" disabled={busy} onClick={onClose} type="button">×</button>
        </div>
        <div className="booking-vehicle">
          {photo ? (
            <img alt="" src={photo.src} />
          ) : (
            <span aria-hidden="true">
              {vehicle.category === 'utilitario' ? '🚐' : vehicle.category === 'camioneta' ? '🛻' : '🚘'}
            </span>
          )}
          <div>
            <strong>
              {vehicle.category} · {vehicle.passengers} pasajeros · {vehicle.transmission === 'automatic' ? 'Automático' : 'Manual'}
            </strong>
            <span>Retiro y devolución con ventana de una hora</span>
          </div>
        </div>
        <form className="form-stack booking-form" onSubmit={onSubmit}>
          <label>
            Fecha y hora de retiro
            <input
              min={dates.minimum}
              name="pickup"
              onChange={onDateChange}
              required
              type="datetime-local"
              value={dates.pickup}
            />
          </label>
          <label>
            Fecha y hora de devolución
            <input
              min={dates.pickup}
              name="returned"
              onChange={onDateChange}
              required
              type="datetime-local"
              value={dates.returned}
            />
          </label>
          <p className="form-footnote">
            La reserva queda sujeta a validación de disponibilidad. El contrato se formaliza y acepta en el retiro.
          </p>
          <div className="modal-actions">
            <button className="button button-outline" disabled={busy} onClick={onClose} type="button">Volver</button>
            <button className="button button-primary" disabled={busy}>
              {busy ? 'Confirmando...' : 'Confirmar reserva'}
            </button>
          </div>
        </form>
      </section>
    </div>
  )
}
