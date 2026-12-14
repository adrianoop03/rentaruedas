import { formatCurrency, formatDateTime } from '../services/format.js'

const statusLabels = {
  confirmed: 'Confirmada',
  cancelled: 'Cancelada',
  completed: 'Completada',
}

export default function ReservationRow({
  reservation,
  onCancel,
  onCreateContract,
  onPay,
  onAcceptContract,
}) {
  const canCancel = reservation.status === 'confirmed'

  return (
    <article className="data-card">
      <div className="data-card-main">
        <div className="data-icon" aria-hidden="true">↗</div>
        <div>
          <h3>{reservation.vehicle}</h3>
          <p>{formatDateTime(reservation.pickup_at)} — {formatDateTime(reservation.return_at)}</p>
          {reservation.customer_name && <p>Cliente: {reservation.customer_name}</p>}
        </div>
      </div>
      <div className="data-card-side">
        <span className={`status-pill status-${reservation.status}`}>
          {statusLabels[reservation.status] || reservation.status}
        </span>
        <strong>{formatCurrency(reservation.daily_rate_ars)} / día</strong>
        {onCancel && canCancel && (
          <button className="button button-outline button-small" onClick={onCancel}>
            Cancelar
          </button>
        )}
        {onCreateContract && reservation.status === 'confirmed' && !reservation.contract_id && (
          <button className="button button-outline button-small" onClick={onCreateContract}>
            Generar contrato
          </button>
        )}
        {onPay && reservation.contract_id && reservation.contract_acknowledged_at && reservation.contract_balance_ars > 0 && (
          <button className="button button-primary button-small" onClick={onPay}>
            Pagar con Mercado Pago
          </button>
        )}
        {onAcceptContract && reservation.contract_id && !reservation.contract_acknowledged_at && reservation.status === 'confirmed' && (
          <button className="button button-outline button-small" onClick={onAcceptContract}>
            Revisar y aceptar contrato
          </button>
        )}
        {reservation.contract_id && !reservation.contract_acknowledged_at && (
          <span className="muted">Pago disponible al retirar y aceptar el contrato</span>
        )}
      </div>
    </article>
  )
}
