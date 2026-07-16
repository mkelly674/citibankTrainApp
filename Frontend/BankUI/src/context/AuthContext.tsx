import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'
import type { ReactNode } from 'react'
import { refreshAccessToken, logoutUser } from '../services/bankApi'
import type { LoginUser } from '../services/bankApi'

// ---------------------------------------------------------------------------
// Types
// ---------------------------------------------------------------------------

interface AuthState {
  accessToken: string | null
  user: LoginUser | null
  isLoading: boolean
}

export interface AuthContextValue {
  accessToken: string | null
  user: LoginUser | null
  isLoading: boolean
  /** Call after a successful login to persist tokens and user info. */
  login: (accessToken: string, refreshToken: string, user: LoginUser, remember: boolean) => void
  /** Revokes the refresh token on the server and clears all local state. */
  logout: () => Promise<void>
  /**
   * Returns the current access token, silently refreshing it if it has been
   * cleared from memory (e.g. after a page reload). Returns null when no
   * valid session exists.
   */
  getAccessToken: () => Promise<string | null>
}

// ---------------------------------------------------------------------------
// Storage helpers – access token NEVER touches storage (XSS mitigation)
// ---------------------------------------------------------------------------

const REFRESH_TOKEN_KEY = 'bankui_refresh_token'
const REFRESH_PERSIST_KEY = 'bankui_refresh_persist'

function getStoredRefreshToken(): string | null {
  return localStorage.getItem(REFRESH_TOKEN_KEY) ?? sessionStorage.getItem(REFRESH_TOKEN_KEY)
}

function storeRefreshToken(token: string, persistent: boolean): void {
  localStorage.removeItem(REFRESH_TOKEN_KEY)
  sessionStorage.removeItem(REFRESH_TOKEN_KEY)
  if (persistent) {
    localStorage.setItem(REFRESH_TOKEN_KEY, token)
    localStorage.setItem(REFRESH_PERSIST_KEY, 'true')
  } else {
    sessionStorage.setItem(REFRESH_TOKEN_KEY, token)
    localStorage.removeItem(REFRESH_PERSIST_KEY)
  }
}

function clearStoredTokens(): void {
  localStorage.removeItem(REFRESH_TOKEN_KEY)
  localStorage.removeItem(REFRESH_PERSIST_KEY)
  sessionStorage.removeItem(REFRESH_TOKEN_KEY)
}

function isPersistent(): boolean {
  return localStorage.getItem(REFRESH_PERSIST_KEY) === 'true'
}

/**
 * Decode the non-sensitive public claims from a JWT payload segment.
 * This is NOT signature verification – that is the server's responsibility.
 */
function parseJwtUser(token: string): LoginUser | null {
  try {
    const segment = token.split('.')[1]
    const decoded = JSON.parse(atob(segment.replace(/-/g, '+').replace(/_/g, '/')))
    return {
      email: decoded.sub as string,
      name: decoded.name as string | undefined,
      account_id: decoded.account_id as number | undefined,
    }
  } catch {
    return null
  }
}

// ---------------------------------------------------------------------------
// Context
// ---------------------------------------------------------------------------

const AuthContext = createContext<AuthContextValue | null>(null)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [auth, setAuth] = useState<AuthState>({
    accessToken: null,
    user: null,
    isLoading: true,
  })

  // Holds an in-flight refresh promise so concurrent callers share one request.
  const refreshPromiseRef = useRef<Promise<string | null> | null>(null)

  // On mount: silently restore the session from a stored refresh token.
  useEffect(() => {
    const storedToken = getStoredRefreshToken()
    if (!storedToken) {
      setAuth(prev => ({ ...prev, isLoading: false }))
      return
    }

    refreshAccessToken(storedToken)
      .then(({ access_token, refresh_token }) => {
        storeRefreshToken(refresh_token, isPersistent())
        setAuth({
          accessToken: access_token,
          user: parseJwtUser(access_token),
          isLoading: false,
        })
      })
      .catch(() => {
        clearStoredTokens()
        setAuth({ accessToken: null, user: null, isLoading: false })
      })
  }, [])

  const login = useCallback(
    (accessToken: string, refreshToken: string, user: LoginUser, remember: boolean) => {
      storeRefreshToken(refreshToken, remember)
      setAuth({ accessToken, user, isLoading: false })
    },
    [],
  )

  const logout = useCallback(async () => {
    const storedToken = getStoredRefreshToken()
    clearStoredTokens()
    setAuth({ accessToken: null, user: null, isLoading: false })
    if (storedToken) {
      await logoutUser(storedToken).catch(() => {
        // Best-effort: clear local state regardless of network errors.
      })
    }
  }, [])

  const getAccessToken = useCallback(async (): Promise<string | null> => {
    // Happy path: token is already in memory.
    if (auth.accessToken) return auth.accessToken

    const storedToken = getStoredRefreshToken()
    if (!storedToken) return null

    // Deduplicate concurrent refresh calls.
    if (!refreshPromiseRef.current) {
      refreshPromiseRef.current = refreshAccessToken(storedToken)
        .then(({ access_token, refresh_token }) => {
          storeRefreshToken(refresh_token, isPersistent())
          setAuth(prev => ({
            ...prev,
            accessToken: access_token,
            user: prev.user ?? parseJwtUser(access_token),
          }))
          return access_token
        })
        .catch(() => {
          clearStoredTokens()
          setAuth({ accessToken: null, user: null, isLoading: false })
          return null
        })
        .finally(() => {
          refreshPromiseRef.current = null
        })
    }

    return refreshPromiseRef.current
  }, [auth.accessToken])

  return (
    <AuthContext.Provider value={{ ...auth, login, logout, getAccessToken }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used inside <AuthProvider>')
  return ctx
}
