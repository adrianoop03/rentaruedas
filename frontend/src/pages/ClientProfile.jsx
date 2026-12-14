import { useRef, useState } from 'react'
import Notice from '../components/Notice.jsx'
import { apiRequest } from '../services/api.js'

export default function ClientProfile({ user, onUserUpdated }) {
  const [file, setFile] = useState(null)
  const [notice, setNotice] = useState(null)
  const [busy, setBusy] = useState(false)
  const formRef = useRef(null)

  async function uploadLicense(event) {
    event.preventDefault()
    if (!file) {
      setNotice({ message: 'Seleccioná una imagen o un PDF de tu licencia.', variant: 'error' })
      return
    }

    const formData = new FormData()
    formData.append('license', file)
    setBusy(true)
    setNotice(null)
    try {
      const result = await apiRequest('/api/me/license', {
        method: 'POST',
        body: formData,
      })
      onUserUpdated(result.user)
      setFile(null)
      formRef.current?.reset()
      setNotice({ message: 'La licencia se cargó correctamente.', variant: 'success' })
    } catch (error) {
      setNotice({ message: error.message, variant: 'error' })
    } finally {
      setBusy(false)
    }
  }

  return (
    <section className="content-section client-profile">
      <div className="section-heading">
        <div>
          <p className="eyebrow">Tu cuenta</p>
          <h1>Mi perfil</h1>
          <p className="muted">Consultá tus datos y cargá la licencia de conducir.</p>
        </div>
      </div>
      {notice && <Notice variant={notice.variant}>{notice.message}</Notice>}
      <div className="profile-grid">
        <section className="panel profile-card" aria-labelledby="profile-details-title">
          <div className="profile-card-heading">
            <span className="profile-avatar" aria-hidden="true">
              {user.full_name.split(/\s+/).slice(0, 2).map((part) => part[0]).join('').toUpperCase()}
            </span>
            <div>
              <p className="eyebrow">Cuenta de cliente</p>
              <h2 id="profile-details-title">{user.full_name}</h2>
            </div>
          </div>
          <dl className="profile-details">
            <div><dt>Nombre completo</dt><dd>{user.full_name}</dd></div>
            <div><dt>Correo electrónico</dt><dd>{user.email}</dd></div>
            <div><dt>Tipo de cuenta</dt><dd>Cliente</dd></div>
          </dl>
        </section>

        <section className="panel profile-card" aria-labelledby="license-title">
          <p className="eyebrow">Documentación</p>
          <h2 id="license-title">Licencia de conducir</h2>
          <p className="profile-description">
            Cargá una foto o un PDF legible. El archivo queda guardado de forma privada en esta aplicación.
          </p>
          <p className={user.has_driver_license ? 'license-status uploaded' : 'license-status'}>
            <span aria-hidden="true">{user.has_driver_license ? '✓' : '•'}</span>
            {user.has_driver_license
              ? `Cargada: ${user.driver_license_filename}`
              : 'Todavía no cargaste tu licencia.'}
          </p>
          <form className="license-upload-form" onSubmit={uploadLicense} ref={formRef}>
            <label htmlFor="driver-license-file">Archivo de licencia</label>
            <input
              accept=".pdf,.jpg,.jpeg,.png,application/pdf,image/jpeg,image/png"
              id="driver-license-file"
              onChange={(event) => setFile(event.target.files?.[0] || null)}
              type="file"
            />
            <small>PDF, JPG o PNG · Máximo 5 MB. Si ya hay una, se reemplazará.</small>
            <button className="button button-primary" disabled={busy || !file} type="submit">
              {busy ? 'Cargando...' : user.has_driver_license ? 'Reemplazar licencia' : 'Cargar licencia'}
            </button>
          </form>
        </section>
      </div>
    </section>
  )
}
