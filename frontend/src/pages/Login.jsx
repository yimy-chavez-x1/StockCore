import { useState } from 'react'
import { Navigate } from 'react-router-dom'
import Alerta from '../components/Alerta'
import { useSesion } from '../sesion'
import Titulo from '../Titulo'

// solo se muestra en la version publicada (VITE_DEMO esta en render.yaml)
const esDemo = import.meta.env.VITE_DEMO === 'true'

function Login() {
  const { usuario, entrar } = useSesion()
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [enviando, setEnviando] = useState(false)

  if (usuario) return <Navigate to="/" replace />

  async function enviar(e) {
    e.preventDefault()
    setEnviando(true)
    setError('')
    try {
      await entrar(username, password)
    } catch (err) {
      setError(err.message)
      setEnviando(false)
    }
  }

  return (
    <main className="container py-5" style={{ maxWidth: 420 }}>
      <div className="text-center mb-3">
        <span className="icono mx-auto mb-2"><i className="bi bi-shop" aria-hidden="true" /></span>
        <Titulo />
        <p className="text-secondary mb-0">Punto de venta e inventario</p>
      </div>
      {esDemo && (
        <Alerta tipo="info">
          Para probar: usuario <strong>demo</strong>, contraseña <strong>stockcore-demo</strong>.
          Si nadie ha entrado hace un rato, la primera vez puede tardar cerca de un minuto.
        </Alerta>
      )}
      <Alerta>{error}</Alerta>
      <form className="card card-body p-4" onSubmit={enviar}>
        <label className="form-label" htmlFor="username">Usuario</label>
        <input id="username" className="form-control mb-3" value={username} required
          autoComplete="username" onChange={(e) => setUsername(e.target.value)} />
        <label className="form-label" htmlFor="password">Contraseña</label>
        <input id="password" type="password" className="form-control mb-3" value={password} required
          autoComplete="current-password" onChange={(e) => setPassword(e.target.value)} />
        <button className="btn btn-primary w-100" disabled={enviando}>
          {enviando ? 'Entrando…' : 'Entrar'}
        </button>
      </form>
    </main>
  )
}

export default Login
