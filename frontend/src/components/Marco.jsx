import { Navigate, NavLink, Outlet } from 'react-router-dom'
import { useSesion } from '../sesion'

// menu de arriba y abajo la pantalla (Outlet), sin sesion manda al login
function Marco() {
  const { usuario, esAdmin, salir } = useSesion()
  if (!usuario) return <Navigate to="/login" replace />

  const enlaces = [
    ...(esAdmin ? [['/dashboard', 'Dashboard', 'speedometer2']] : []),
    ['/vender', 'Vender', 'cart3'],
    ['/inventario', 'Inventario', 'box-seam'],
    ['/ventas', esAdmin ? 'Ventas' : 'Mis ventas', 'receipt'],
    ...(esAdmin ? [
      ['/usuarios', 'Usuarios', 'people'],
      ['/registro', 'Registrar usuario', 'person-plus'],
    ] : []),
  ]

  return (
    <>
      <nav className="navbar navbar-dark barra navbar-expand mb-4">
        <div className="container flex-wrap">
          <span className="navbar-brand"><i className="bi bi-shop me-2" aria-hidden="true" />StockCore</span>
          <div className="navbar-nav flex-wrap me-auto">
            {enlaces.map(([ruta, texto, icono]) => (
              <NavLink key={ruta} to={ruta} className="nav-link">
                <i className={`bi bi-${icono} me-1`} aria-hidden="true" />{texto}
              </NavLink>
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
