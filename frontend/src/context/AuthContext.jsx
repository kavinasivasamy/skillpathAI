import { createContext, useCallback, useContext, useEffect, useState } from 'react'
import { apiRequest, getStoredToken, setStoredToken } from '../api/client'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [aiConfigured, setAiConfigured] = useState(false)
  const [loading, setLoading] = useState(true)

  const refreshMe = useCallback(async () => {
    const token = getStoredToken()
    if (!token) {
      setUser(null)
      setLoading(false)
      return
    }
    try {
      const data = await apiRequest('/auth/me')
      setUser(data.user)
      setAiConfigured(Boolean(data.ai_configured))
    } catch {
      setStoredToken(null)
      setUser(null)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    refreshMe()
  }, [refreshMe])

  const login = async (email, password) => {
    const data = await apiRequest('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    })
    setStoredToken(data.access_token)
    setUser(data.user)
    setAiConfigured(Boolean(data.ai_configured))
    return data.user
  }

  const register = async (payload) => {
    const data = await apiRequest('/auth/register', {
      method: 'POST',
      body: JSON.stringify(payload),
    })
    setStoredToken(data.access_token)
    setUser(data.user)
    setAiConfigured(Boolean(data.ai_configured))
    return data.user
  }

  const logout = async () => {
    try {
      await apiRequest('/auth/logout', { method: 'POST' })
    } catch {
      // Ignore network errors during logout
    }
    setStoredToken(null)
    setUser(null)
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        aiConfigured,
        loading,
        login,
        register,
        logout,
        refreshMe,
        setUser,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider')
  return ctx
}
