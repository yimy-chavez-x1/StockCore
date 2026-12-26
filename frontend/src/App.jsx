// que pantalla se muestra en cada ruta

import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import Marco from './components/Marco'
import SesionProvider from './components/SesionProvider'
import SoloAdmin from './components/SoloAdmin'
import Dashboard from './pages/Dashboard'
import Inventario from './pages/Inventario'
import Login from './pages/Login'
import Registro from './pages/Registro'
import Usuarios from './pages/Usuarios'
import Vender from './pages/Vender'
import Ventas from './pages/Ventas'

function App() {
  return (
    <SesionProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route element={<Marco />}>
            <Route path="/vender" element={<Vender />} />
            <Route path="/inventario" element={<Inventario />} />
            <Route path="/ventas" element={<Ventas />} />
            <Route element={<SoloAdmin />}>
              <Route path="/dashboard" element={<Dashboard />} />
              <Route path="/usuarios" element={<Usuarios />} />
              <Route path="/registro" element={<Registro />} />
            </Route>
            {/* si la ruta no existe, admin al dashboard y trabajador a vender */}
            <Route path="*" element={<Navigate to="/dashboard" replace />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </SesionProvider>
  )
}

export default App
