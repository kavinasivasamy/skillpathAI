const API_BASE = import.meta.env.VITE_API_BASE_URL || '/api'

export function getStoredToken() {
  return localStorage.getItem('skillpath_token')
}

export function setStoredToken(token) {
  if (token) {
    localStorage.setItem('skillpath_token', token)
  } else {
    localStorage.removeItem('skillpath_token')
  }
}

export async function apiRequest(path, options = {}) {
  const token = getStoredToken()
  const headers = { ...(options.headers || {}) }

  if (!(options.body instanceof FormData) && !headers['Content-Type']) {
    headers['Content-Type'] = 'application/json'
  }
  if (token) {
    headers['Authorization'] = `Bearer ${token}`
  }

  let res
  try {
    res = await fetch(`${API_BASE}${path}`, {
      ...options,
      headers,
    })
  } catch {
    throw new Error('Unable to reach the SkillPath AI server. Please make sure the backend is running.')
  }

  const contentType = res.headers.get('content-type') || ''
  const data = contentType.includes('application/json') ? await res.json() : await res.text()

  if (!res.ok) {
    const message =
      (typeof data === 'object' && data && (data.detail || data.message)) ||
      `Request failed (${res.status}). Please try again.`
    const err = new Error(message)
    err.status = res.status
    throw err
  }

  return data
}
