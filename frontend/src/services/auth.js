const SESSION_KEY = 'rentaruedas.session'

export function getCurrentSession() {
  try {
    const session = JSON.parse(localStorage.getItem(SESSION_KEY) || 'null')
    return session?.accessToken && session?.user ? session : null
  } catch {
    return null
  }
}

export function saveSession(session) {
  localStorage.setItem(
    SESSION_KEY,
    JSON.stringify({
      accessToken: session.access_token || session.accessToken,
      user: session.user,
    }),
  )
}

export function clearSession() {
  localStorage.removeItem(SESSION_KEY)
}
