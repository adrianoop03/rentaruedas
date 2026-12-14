import { useEffect, useState } from 'react'
import Notice from '../../components/Notice.jsx'
import { apiRequest } from '../../services/api.js'
import { formatCurrency, formatDateTime } from '../../services/format.js'

export default function ContractsPage() {
  const [contracts, setContracts] = useState([])
  const [payments, setPayments] = useState({})
  const [conditions, setConditions] = useState({})
  const [notice, setNotice] = useState(null)

  async function load() {
    try {
      const result = await apiRequest('/api/contracts')
      setContracts(result.contracts)
    } catch (error) {
      setNotice({ message: error.message, variant: 'error' })
    }
  }

  useEffect(() => {
    let active = true
    apiRequest('/api/contracts')
      .then((result) => {
        if (active) setContracts(result.contracts)
      })
      .catch((error) => {
        if (active) setNotice({ message: error.message, variant: 'error' })
      })
    return () => {
      active = false
    }
  }, [])

  async function addPayment(contract) {
    const payment = payments[contract.id] || {}
    try {
      await apiRequest(`/api/contracts/${contract.id}/payments`, {
        method: 'POST',
        body: {
          amount_ars: Number(payment.amount_ars),
          method: payment.method || '',
        },
      })
      setNotice({ message: 'Pago registrado.', variant: 'success' })
      setPayments((current) => ({ ...current, [contract.id]: {} }))
      await load()
    } catch (error) {
      setNotice({ message: error.message, variant: 'error' })
    }
  }

  async function returnVehicle(contract) {
    try {
      await apiRequest(`/api/contracts/${contract.id}/return`, {
        method: 'POST',
        body: { condition: conditions[contract.id] || '' },
      })
      setNotice({ message: 'Devolución registrada y contrato cerrado.', variant: 'success' })
      await load()
    } catch (error) {
      setNotice({ message: error.message, variant: 'error' })
    }
  }

  function updatePayment(contractId, field, value) {
    setPayments((current) => ({
      ...current,
      [contractId]: { ...current[contractId], [field]: value },
    }))
  }

  return (
    <section className="content-section">
      <div className="section-heading">
        <div>
          <p className="eyebrow">Cierre de alquiler</p>
          <h1>Contratos y pagos</h1>
          <p className="muted">Registrá anticipos, saldos y devoluciones.</p>
        </div>
        <span className="local-tag"><i /> {contracts.length} contratos</span>
      </div>
      {notice && <Notice variant={notice.variant}>{notice.message}</Notice>}
      {contracts.length ? (
        <div className="contract-list">
          {contracts.map((contract) => (
            <article className="panel contract-card" key={contract.id}>
              <div className="contract-heading">
                <div>
                  <p className="eyebrow">Contrato #{contract.id} · Reserva #{contract.reservation_id}</p>
                  <h2>{contract.vehicle}</h2>
                  <p className="muted">{contract.customer_name} · Retiro {formatDateTime(contract.pickup_at)}</p>
                </div>
                <span className={`status-pill status-${contract.status === 'closed' ? 'completed' : 'confirmed'}`}>
                  {contract.status === 'closed' ? 'Cerrado' : 'Abierto'}
                </span>
              </div>
              <div className="contract-totals">
                <div><span>Total</span><strong>{formatCurrency(contract.total_ars)}</strong></div>
                <div><span>Pagado</span><strong>{formatCurrency(contract.paid_ars)}</strong></div>
                <div><span>Saldo</span><strong className={contract.balance_ars ? 'balance-due' : 'balance-paid'}>{formatCurrency(contract.balance_ars)}</strong></div>
              </div>
              <div className={`pickup-acknowledgment ${contract.pickup_acknowledged_at ? 'pickup-acknowledged' : ''}`}>
                {contract.pickup_acknowledged_at ? (
                  <span>
                    Aceptación registrada por {contract.pickup_acknowledged_by} · {formatDateTime(contract.pickup_acknowledged_at)}
                  </span>
                ) : (
                  <span>Pendiente de aceptación del cliente en el retiro del vehículo.</span>
                )}
              </div>
              {contract.payments.length > 0 && (
                <div className="payment-history">
                  {contract.payments.map((payment) => (
                    <span key={payment.id}>{formatCurrency(payment.amount_ars)} · {payment.method}</span>
                  ))}
                </div>
              )}
              {contract.status === 'open' && (
                <div className="contract-actions">
                  {contract.balance_ars > 0 && contract.pickup_acknowledged_at && (
                    <div className="inline-form">
                      <label>
                        Importe
                        <input
                          min="1"
                          max={contract.balance_ars}
                          onChange={(event) => updatePayment(contract.id, 'amount_ars', event.target.value)}
                          placeholder="ARS"
                          type="number"
                          value={payments[contract.id]?.amount_ars || ''}
                        />
                      </label>
                      <label>
                        Medio de pago
                        <input
                          onChange={(event) => updatePayment(contract.id, 'method', event.target.value)}
                          placeholder="Efectivo, transferencia..."
                          value={payments[contract.id]?.method || ''}
                        />
                      </label>
                      <button
                        className="button button-outline button-small"
                        disabled={!payments[contract.id]?.amount_ars || !payments[contract.id]?.method}
                        onClick={() => addPayment(contract)}
                      >
                        Registrar pago
                      </button>
                    </div>
                  )}
                  {contract.balance_ars > 0 && !contract.pickup_acknowledged_at && (
                    <p className="muted">Los pagos quedan habilitados después de registrar la aceptación en el retiro.</p>
                  )}
                  <div className="inline-form return-form">
                    <label>
                      Estado al recibir el vehículo
                      <input
                        onChange={(event) => setConditions((current) => ({ ...current, [contract.id]: event.target.value }))}
                        placeholder="Ej.: sin daños visibles"
                        value={conditions[contract.id] || ''}
                      />
                    </label>
                    <button
                      className="button button-primary button-small"
                      disabled={!conditions[contract.id]?.trim()}
                      onClick={() => returnVehicle(contract)}
                    >
                      Registrar devolución
                    </button>
                  </div>
                </div>
              )}
              {contract.return_at && (
                <p className="return-summary">
                  Devuelto {formatDateTime(contract.return_at)} · {contract.return_condition}
                </p>
              )}
            </article>
          ))}
        </div>
      ) : (
        <div className="empty-state"><span aria-hidden="true">📄</span><h2>Sin contratos</h2><p>Generá un contrato desde una reserva confirmada.</p></div>
      )}
    </section>
  )
}
