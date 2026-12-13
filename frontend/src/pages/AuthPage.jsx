import { useState } from 'react'
import Notice from '../components/Notice.jsx'
import { apiRequest } from '../services/api.js'

export default function AuthPage({ onAuthenticated }) {
  const [mode, setMode] = useState('login')
  const [values, setValues] = useState({ full_name: '', email: '', password: '' })
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  function update(event) {
    setValues((current) => ({ ...current, [event.target.name]: event.target.value }))
  }

  async function submit(event) {
    event.preventDefault()
    setError('')
    setBusy(true)
    try {
      const path = mode === 'login' ? '/api/login' : '/api/register'
      const result = await apiRequest(path, { method: 'POST', body: values })
      onAuthenticated(result)
    } catch (requestError) {
      setError(requestError.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <main className="auth-layout">
      <section className="auth-story">
        <a className="brand brand-light" href="/">
          <span className="brand-mark" aria-hidden="true">R</span>
          <span>renta<span className="brand-accent">rueda</span></span>
        </a>
        <div className="auth-story-copy">
          <span className="hero-kicker">Tu camino, a tu manera</span>
          <h1>Encontrá el auto ideal para tu próximo viaje.</h1>
          <p>Explorá vehículos, compará opciones y reservá en pocos pasos.</p>
          <div className="story-road" aria-hidden="true">
            <span>🚘</span>
            <i />
          </div>
        </div>
        <span className="story-footnote">RentaRueda · Proyecto Programación 2</span>
      </section>
      <section className="auth-panel">
        <div className="auth-form-wrap">
          <div className="mobile-brand">
            <span className="brand-mark" aria-hidden="true">R</span> rentaruedas
          </div>
          <p className="eyebrow">{mode === 'login' ? 'Qué bueno verte' : 'Empezá tu viaje'}</p>
          <h2>{mode === 'login' ? 'Ingresá a tu cuenta' : 'Crear cuenta de cliente'}</h2>
          <p className="muted auth-subtitle">
            {mode === 'login'
              ? 'Ingresá tus datos para continuar.'
              : 'Registrate para explorar y reservar vehículos.'}
          </p>
          <Notice>{error}</Notice>
          <form className="form-stack" onSubmit={submit}>
            {mode === 'register' && (
              <label>
                Nombre completo
                <input
                  autoComplete="name"
                  name="full_name"
                  onChange={update}
                  required
                  value={values.full_name}
                />
              </label>
            )}
            <label>
              Correo electrónico
              <input
                autoComplete="email"
                name="email"
                onChange={update}
                required
                type="email"
                value={values.email}
              />
            </label>
            <label>
              Contraseña
              <input
                autoComplete={mode === 'login' ? 'current-password' : 'new-password'}
                minLength={8}
                name="password"
                onChange={update}
                required
                type="password"
                value={values.password}
              />
              {mode === 'register' && <small>Usá al menos 8 caracteres.</small>}
            </label>
            <button className="button button-primary button-wide" disabled={busy}>
              {busy ? 'Un momento...' : mode === 'login' ? 'Ingresar' : 'Crear mi cuenta'}
            </button>
          </form>
          <p className="auth-switch">
            {mode === 'login' ? '¿Todavía no tenés cuenta?' : '¿Ya tenés cuenta?'}
            {' '}
            <button
              className="text-button"
              onClick={() => {
                setError('')
                setMode(mode === 'login' ? 'register' : 'login')
              }}
              type="button"
            >
              {mode === 'login' ? 'Registrate' : 'Ingresá'}
            </button>
          </p>
          <p className="demo-note">Catálogo y tarifas de demostración para el proyecto académico.</p>
        </div>
      </section>
    </main>
  )
}
