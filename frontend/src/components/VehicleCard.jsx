import { formatCurrency } from '../services/format.js'

export default function VehicleCard({ vehicle, explanation, onReserve }) {
  return (
    <article className="vehicle-card">
      <div className={`vehicle-visual vehicle-${vehicle.category}`}>
        <span className="vehicle-category">{vehicle.category}</span>
        <span className="vehicle-emoji" aria-hidden="true">
          {vehicle.category === 'utilitario' ? '🚐' : vehicle.category === 'camioneta' ? '🛻' : '🚘'}
        </span>
        {vehicle.is_demo && <span className="demo-badge">Datos demo</span>}
      </div>
      <div className="vehicle-content">
        <div className="vehicle-heading">
          <div>
            <p className="eyebrow">{vehicle.brand} · {vehicle.year}</p>
            <h3>{vehicle.model}</h3>
          </div>
          <span className="capacity-pill">{vehicle.passengers} pasajeros</span>
        </div>
        <p className="vehicle-explanation">{explanation}</p>
        <div className="vehicle-footer">
          <div>
            <strong>{formatCurrency(vehicle.daily_rate_ars)}</strong>
            <span className="muted"> / día</span>
          </div>
          <button className="button button-primary button-small" onClick={onReserve}>
            Reservar
          </button>
        </div>
      </div>
    </article>
  )
}
