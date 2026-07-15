import { Navigate, Route, Routes } from 'react-router-dom'
import Dashboard from './pages/dashboard'
import Landing from './pages/landing'
import Login from './pages/login'
import Signup from './pages/signup'

function App() {
  return (
    <Routes>
      <Route path="/" element={<Landing />} />
      <Route path="/login" element={<Login />} />
      <Route path="/signup" element={<Signup />} />
      <Route path="/dashboard" element={<Dashboard />} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}

export default App
