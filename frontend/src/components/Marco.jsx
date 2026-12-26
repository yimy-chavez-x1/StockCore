import { Navigate, NavLink, Outlet } from 'react-router-dom'
import { useSesion } from '../sesion'

// menu de arriba y abajo la pantalla (Outlet), sin sesion manda al login
function Marco() {
  const { usuario, esAdmin, salir } = useSesion()
  if (!usuario) return <Navigate to="/login" replace />

  const enlaces = [
    ...(esAdmin ? [['/dashboard', 'Dashboard']] : []),
    ['/vender', 'Vender'],
    ['/inventario', 'Inventario'],
    ['/ventas', esAdmin ? 'Ventas' : 'Mis ventas'],
    ...(esAdmin ? [['/usuarios', 'Usuarios'], ['/registro', 'Registrar usuario']] : []),
  ]

  return (
    <>
      <nav className="navbar navbar-dark bg-dark navbar-expand mb-4">
        <div className="container flex-wrap">
          <span className="navbar-brand">StockCore</span>
          <div className="navbar-nav flex-wrap me-auto">
            {enlaces.map(([ruta, texto]) => (
              <NavLink key={ruta} to={ruta} className="nav-link">{texto}</NavLink>
            ))}
          </div>
          <span className="text-light me-3">{usuario.username}</span>
          <button className="btn btn-outline-light btn-sm" onClick={salir}>Salir</button>
        </div>
      </nav>
      <main className="container pb-5"><Outlet /></main>
    </>
  )
}

export default Marco
