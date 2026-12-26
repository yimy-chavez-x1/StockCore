import { useEffect, useState } from 'react'
import { borrarTokens, guardarTokens, leerTokens, pedir, pedirPublico } from '../api'
import { SesionContext } from '../sesion'

// guarda quien esta conectado para toda la app
function SesionProvider({ children }) {
  const [usuario, setUsuario] = useState(null)
  const [cargando, setCargando] = useState(() => leerTokens() !== null)

  // al recargar los tokens siguen ahi, se pregunta a django quien es
  useEffect(() => {
    const cerrar = () => setUsuario(null)
    window.addEventListener('sesion-vencida', cerrar)
    if (leerTokens()) {
      pedir('/auth/me/').then(setUsuario, () => {}).finally(() => setCargando(false))
    }
    return () => window.removeEventListener('sesion-vencida', cerrar)
  }, [])

  async function entrar(username, password) {
    const { access, refresh, usuario } = await pedirPublico('/auth/login/', { username, password })
    guardarTokens({ access, refresh })
    setUsuario(usuario)
  }

  function salir() {
    borrarTokens()
    setUsuario(null)
  }

  if (cargando) return <p className="p-4">Cargando…</p>

  // esto es solo para mostrar u ocultar cosas, los permisos los revisa django
  const esAdmin = usuario?.rol === 'admin'
  return (
    <SesionContext.Provider value={{ usuario, esAdmin, entrar, salir }}>
      {children}
    </SesionContext.Provider>
  )
}

export default SesionProvider
