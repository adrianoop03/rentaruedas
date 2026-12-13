import { useEffect, useState } from 'react'
import AuthPage from './pages/AuthPage.jsx'
import AdminDashboard from './pages/AdminDashboard.jsx'
import ClientDashboard from './pages/ClientDashboard.jsx'
import { getCurrentSession, saveSession, clearSession } from './services/auth.js'
import { apiRequest } from './services/api.js'
import './App.css'

function App() {
  const [session, setSession] = useState(getCurrentSession)
  const [loading, setLoading] = useState(() => Boolean(getCurrentSession()))
  const accessToken = session?.accessToken

  useEffect(() => {
    let active = true
    if (!accessToken) return undefined

    apiRequest('/api/me')
      .then(({ user }) => {
        if (active) setSession((storedSession) => ({ ...storedSession, user }))
      })
      .catch(() => {
        clearSession()
        if (active) setSession(null)
      })
      .finally(() => {
        if (active) setLoading(false)
      })

    return () => {
      active = false
    }
  }, [accessToken])

  useEffect(() => {
    const handleExpiredSession = () => {
      clearSession()
      setSession(null)
    }
    window.addEventListener('rentaruedas:unauthorized', handleExpiredSession)
    return () =>
      window.removeEventListener('rentaruedas:unauthorized', handleExpiredSession)
  }, [])

  function handleAuthenticated(nextSession) {
    saveSession(nextSession)
    setSession(nextSession)
  }

  function handleLogout() {
    clearSession()
    setSession(null)
  }

  if (loading) {
    return <main className="loading-screen">Preparando Renta-Ruedas...</main>
  }

  if (!session) return <AuthPage onAuthenticated={handleAuthenticated} />

  return session.user.role === 'admin' ? (
    <AdminDashboard user={session.user} onLogout={handleLogout} />
  ) : (
    <ClientDashboard user={session.user} onLogout={handleLogout} />
  )
}

export default App
