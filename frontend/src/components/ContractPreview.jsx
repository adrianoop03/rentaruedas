import { useState } from 'react'
import BrandLogo from './BrandLogo.jsx'
import { formatCurrency, formatDateTime } from '../services/format.js'

export default function ContractPreview({ reservation, userName, onAccept, onClose }) {
  const [accepted, setAccepted] = useState(false)
  const [busy, setBusy] = useState(false)

  async function accept(event) {
    event.preventDefault()
    setBusy(true)
    try {
      await onAccept(userName)
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="modal-backdrop">
      <section
        aria-labelledby="contract-preview-title"
        aria-modal="true"
        className="modal-panel contract-preview-panel"
        role="dialog"
      >
        <div className="modal-heading contract-preview-controls">
          <div>
            <p className="eyebrow">Reserva confirmada</p>
            <h2 id="contract-preview-title">Borrador del contrato</h2>
          </div>
          <button aria-label="Cerrar" className="icon-button" onClick={onClose} type="button">×</button>
        </div>
        <article className="contract-document" id="contract-document">
          <header className="document-brand">
            <BrandLogo className="brand-logo-document" />
          </header>
          <p className="eyebrow">Documento de reserva · #{reservation.id}</p>
          <h1>Acuerdo de alquiler de vehículo</h1>
          <p className="document-draft-note">
            {onAccept
              ? 'Revisa los datos y confirma la aceptación junto con el personal al retirar el vehículo.'
              : 'Borrador para revisión. La aceptación del contrato se registra junto con el cliente al retirar el vehículo.'}
          </p>
          <dl className="contract-document-details">
            <div><dt>Cliente</dt><dd>{reservation.customer_name}</dd></div>
            <div><dt>Vehículo</dt><dd>{reservation.vehicle}</dd></div>
            <div><dt>Retiro</dt><dd>{formatDateTime(reservation.pickup_at)}</dd></div>
            <div><dt>Devolución</dt><dd>{formatDateTime(reservation.return_at)}</dd></div>
            <div><dt>Días de alquiler</dt><dd>{reservation.rental_days}</dd></div>
            <div><dt>Tarifa diaria</dt><dd>{formatCurrency(reservation.daily_rate_ars)}</dd></div>
            <div className="document-total"><dt>Total estimado</dt><dd>{formatCurrency(reservation.estimated_total_ars)}</dd></div>
          </dl>
          <p className="document-disclaimer">
            Este resumen no reemplaza el contrato final. El importe definitivo y las condiciones se revisan al retirar el vehículo.
          </p>
        </article>
        {onAccept && (
          <form className="contract-acceptance" onSubmit={accept}>
            <label>
              Nombre del cliente
              <input readOnly value={userName} />
            </label>
            <label className="checkbox-label contract-acceptance-check">
              <input
                checked={accepted}
                onChange={(event) => setAccepted(event.target.checked)}
                required
                type="checkbox"
              />
              Confirmo que revisé y acepto este contrato al retirar el vehículo.
            </label>
            <p className="form-footnote">Se guardará la fecha y hora de aceptación. Es un registro simple de conformidad, no una firma electrónica certificada.</p>
            <div className="modal-actions contract-preview-controls">
              <button className="button button-outline" disabled={busy} onClick={onClose} type="button">Volver</button>
              <button className="button button-primary" disabled={busy || !accepted}>
                {busy ? 'Guardando...' : 'Aceptar contrato'}
              </button>
            </div>
          </form>
        )}
        <div className="modal-actions contract-preview-controls">
          {!onAccept && <button className="button button-outline" onClick={onClose} type="button">Cerrar</button>}
          <button className="button button-primary" onClick={() => window.print()} type="button">
            Imprimir / Guardar como PDF
          </button>
        </div>
      </section>
    </div>
  )
}
