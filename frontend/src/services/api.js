import { getCurrentSession, clearSession } from './auth.js'

export class ApiError extends Error {
  constructor(message, status) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

export async function apiRequest(path, options = {}) {
  const { body, headers = {}, ...requestOptions } = options
  const session = getCurrentSession()
  const requestHeaders = new Headers(headers)
  const isFormData = body instanceof FormData
  if (body !== undefined && !isFormData) {
    requestHeaders.set('Content-Type', 'application/json')
  }
  if (session?.accessToken) {
    requestHeaders.set('Authorization', `Bearer ${session.accessToken}`)
  }

  let response
  try {
    response = await fetch(`${import.meta.env.VITE_API_URL || ''}${path}`, {
      ...requestOptions,
      headers: requestHeaders,
      body: body === undefined ? undefined : isFormData ? body : JSON.stringify(body),
    })
  } catch {
    throw new ApiError(
      'No se pudo conectar con el servidor. Verifica que Flask este iniciado.',
      0,
    )
  }

  if (response.status === 401 && session?.accessToken) {
    clearSession()
    window.dispatchEvent(new Event('rentaruedas:unauthorized'))
  }
  if (response.status === 204) return null

  const result = await response.json().catch(() => null)
  if (!response.ok) {
    throw new ApiError(
      result?.error || 'Ocurrio un error al procesar la solicitud.',
      response.status,
    )
  }
  return result
}
