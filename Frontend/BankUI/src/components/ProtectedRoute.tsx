import { Navigate, Outlet } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

/**
 * Wraps private routes. Redirects unauthenticated visitors to /login and
 * shows a loading state while the session is being silently restored on
 * first page load.
 */
export function ProtectedRoute() {
  const { accessToken, isLoading } = useAuth()

  if (isLoading) {
    return (
      <div
        role="status"
        aria-label="Verifying session"
        style={{ display: 'grid', placeItems: 'center', minHeight: '100vh' }}
      >
        <p>Loading…</p>
      </div>
    )
  }

  if (!accessToken) {
    return <Navigate to="/login" replace />
  }

  return <Outlet />
}
