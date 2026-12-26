// si no es admin lo manda a vender

import { Navigate, Outlet } from 'react-router-dom'
import { useSesion } from '../sesion'

function SoloAdmin() {
  const { esAdmin } = useSesion()
  return esAdmin ? <Outlet /> : <Navigate to="/vender" replace />
}

export default SoloAdmin
