import { useEffect, useState } from 'react'
import Notice from '../../components/Notice.jsx'
import { apiRequest } from '../../services/api.js'
import { formatCurrency } from '../../services/format.js'
import { getVehiclePhoto } from '../../services/vehiclePhotos.js'

const availableUses = [
  ['ciudad', 'Ciudad'],
  ['familiar', 'Familiar'],
  ['trabajo', 'Trabajo'],
  ['carga', 'Carga'],
  ['mixto', 'Mixto'],
]

const initialForm = {
  brand: '',
  model: '',
  year: '2024',
  category: 'auto',
  fuel_type: 'nafta',
  transmission: 'manual',
  passengers: '5',
  uses: ['ciudad'],
  daily_rate_ars: '',
}

export default function FleetPage() {
  const [vehicles, setVehicles] = useState([])
  const [form, setForm] = useState(initialForm)
  const [notice, setNotice] = useState(null)
  const [busy, setBusy] = useState(false)

  async function loadVehicles() {
    try {
      const result = await apiRequest('/api/admin/vehicles')
      setVehicles(result.vehicles)
    } catch (error) {
      setNotice({ message: error.message, variant: 'error' })
    }
  }

  useEffect(() => {
    let active = true
    apiRequest('/api/admin/vehicles')
      .then((result) => {
        if (active) setVehicles(result.vehicles)
      })
      .catch((error) => {
        if (active) setNotice({ message: error.message, variant: 'error' })
      })
    return () => {
      active = false
    }
  }, [])

  function update(event) {
    setForm((current) => ({ ...current, [event.target.name]: event.target.value }))
  }

  function toggleUse(use) {
    setForm((current) => ({
      ...current,
      uses: current.uses.includes(use)
        ? current.uses.filter((item) => item !== use)
        : [...current.uses, use],
    }))
  }

  async function createVehicle(event) {
    event.preventDefault()
    setBusy(true)
    setNotice(null)
    try {
      await apiRequest('/api/vehicles', {
        method: 'POST',
        body: {
          ...form,
          year: Number(form.year),
          passengers: Number(form.passengers),
          daily_rate_ars: Number(form.daily_rate_ars),
        },
      })
      setForm(initialForm)
      setNotice({ message: 'Vehículo agregado a la flota.', variant: 'success' })
      await loadVehicles()
    } catch (error) {
      setNotice({ message: error.message, variant: 'error' })
    } finally {
      setBusy(false)
    }
  }

  async function updateStatus(vehicle, status) {
    setNotice(null)
    try {
      await apiRequest(`/api/vehicles/${vehicle.id}`, {
        method: 'PATCH',
        body: { status },
      })
      await loadVehicles()
    } catch (error) {
      setNotice({ message: error.message, variant: 'error' })
      await loadVehicles()
    }
  }

  async function deactivate(vehicle) {
    if (!window.confirm(`¿Dar de baja ${vehicle.brand} ${vehicle.model}?`)) return
    try {
      await apiRequest(`/api/vehicles/${vehicle.id}`, { method: 'DELETE' })
      setNotice({ message: 'Vehículo dado de baja.', variant: 'success' })
      await loadVehicles()
    } catch (error) {
      setNotice({ message: error.message, variant: 'error' })
    }
  }

  return (
    <section className="content-section">
      <div className="section-heading">
        <div>
          <p className="eyebrow">Panel de administración</p>
          <h1>Gestión de flota</h1>
          <p className="muted">Actualizá el catálogo y el estado de cada vehículo.</p>
        </div>
        <span className="local-tag"><i /> {vehicles.length} vehículos</span>
      </div>
      {notice && <Notice variant={notice.variant}>{notice.message}</Notice>}
      <div className="admin-layout">
        <form className="panel form-stack vehicle-form" onSubmit={createVehicle}>
          <div>
            <p className="eyebrow">Alta de vehículo</p>
            <h2>Agregar a la flota</h2>
          </div>
          <div className="two-fields">
            <label>Marca<input name="brand" onChange={update} required value={form.brand} /></label>
            <label>Modelo<input name="model" onChange={update} required value={form.model} /></label>
          </div>
          <div className="two-fields">
            <label>Año modelo<input min="2024" name="year" onChange={update} required type="number" value={form.year} /></label>
            <label>Categoría
              <select name="category" onChange={update} value={form.category}>
                <option value="auto">Auto</option>
                <option value="camioneta">Camioneta</option>
                <option value="utilitario">Utilitario</option>
              </select>
            </label>
          </div>
          <label>Combustible
            <select name="fuel_type" onChange={update} value={form.fuel_type}>
              <option value="nafta">Nafta</option>
              <option value="diesel">Diésel</option>
            </select>
          </label>
          <label>Caja
            <select name="transmission" onChange={update} value={form.transmission}>
              <option value="manual">Manual</option>
              <option value="automatic">Automática</option>
            </select>
          </label>
          <div className="two-fields">
            <label>Pasajeros<input min="1" name="passengers" onChange={update} required type="number" value={form.passengers} /></label>
            <label>Tarifa diaria demo (ARS)<input min="1" name="daily_rate_ars" onChange={update} required type="number" value={form.daily_rate_ars} /></label>
          </div>
          <fieldset className="use-fieldset">
            <legend>Usos recomendados</legend>
            <div className="checkbox-row">
              {availableUses.map(([value, label]) => (
                <label className="checkbox-label" key={value}>
                  <input checked={form.uses.includes(value)} onChange={() => toggleUse(value)} type="checkbox" />
                  {label}
                </label>
              ))}
            </div>
          </fieldset>
          <button className="button button-primary" disabled={busy || form.uses.length === 0}>
            {busy ? 'Guardando...' : 'Agregar vehículo'}
          </button>
          <p className="form-footnote">Los importes que ingreses quedan marcados como datos de demostración.</p>
        </form>

        <div className="panel fleet-panel">
          <div className="panel-title-row">
            <div><p className="eyebrow">Catálogo</p><h2>Vehículos registrados</h2></div>
            <span className="demo-badge">Datos demo</span>
          </div>
          <div className="fleet-list">
            {vehicles.map((vehicle) => (
              <article className={`fleet-row ${vehicle.active ? '' : 'fleet-row-inactive'}`} key={vehicle.id}>
                <div className="fleet-car-icon" aria-hidden="true">
                  {getVehiclePhoto(vehicle) ? (
                    <img alt="" className="fleet-car-photo" src={getVehiclePhoto(vehicle).src} />
                  ) : (
                    vehicle.category === 'utilitario' ? '🚐' : vehicle.category === 'camioneta' ? '🛻' : '🚘'
                  )}
                </div>
                <div className="fleet-vehicle-info">
                  <strong>{vehicle.brand} {vehicle.model}</strong>
                  <span>{vehicle.year} · {vehicle.passengers} pasajeros · {vehicle.fuel_type === 'diesel' ? 'Diésel' : 'Nafta'} · {vehicle.transmission === 'automatic' ? 'Automática' : 'Manual'} · {formatCurrency(vehicle.daily_rate_ars)}/día</span>
                </div>
                {vehicle.active ? (
                  <>
                    <select
                      aria-label={`Estado de ${vehicle.brand} ${vehicle.model}`}
                      className="status-select"
                      onChange={(event) => updateStatus(vehicle, event.target.value)}
                      value={vehicle.status}
                    >
                      <option value="available">Disponible</option>
                      <option disabled value="rented">Alquilado</option>
                      <option value="out_of_service">Fuera de servicio</option>
                    </select>
                    <button className="icon-button" onClick={() => deactivate(vehicle)} title="Dar de baja" type="button">×</button>
                  </>
                ) : (
                  <span className="status-pill status-cancelled">Dado de baja</span>
                )}
              </article>
            ))}
            {vehicles.length === 0 && <p className="muted">No hay vehículos registrados.</p>}
          </div>
        </div>
      </div>
    </section>
  )
}
