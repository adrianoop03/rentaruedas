import { formatCurrency } from '../services/format.js'
import { getVehiclePhoto } from '../services/vehiclePhotos.js'

export default function VehicleCard({ vehicle, explanation, onReserve }) {
  const photo = getVehiclePhoto(vehicle)

  return (
    <article className="vehicle-card">
      <div className={`vehicle-visual vehicle-${vehicle.category}`}>
        {photo ? (
          <>
            <img
              alt={`Foto ilustrativa de ${vehicle.brand} ${vehicle.model}`}
              className="vehicle-photo"
              loading="lazy"
              src={photo.src}
            />
            <span className="photo-illustrative">Imagen ilustrativa</span>
            <span className="vehicle-photo-credit">
              <a href={photo.source} rel="noreferrer" target="_blank">{photo.credit}</a>
              <a href={photo.licenseUrl} rel="noreferrer" target="_blank">{photo.license}</a>
            </span>
          </>
        ) : (
          <span className="vehicle-emoji" aria-hidden="true">
            {vehicle.category === 'utilitario' ? '🚐' : vehicle.category === 'camioneta' ? '🛻' : '🚘'}
          </span>
        )}
        <span className="vehicle-category">{vehicle.category}</span>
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
