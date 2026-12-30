// el admin crea las cuentas, quedan como trabajador

import { useState } from 'react'
import { pedir } from '../api'
import Alerta from '../components/Alerta'

function Registro() {
  const [mensaje, setMensaje] = useState(null)
  const [enviando, setEnviando] = useState(false)

  async function enviar(e) {
    e.preventDefault()
    const formulario = e.target
    // saca los datos por el name de cada input
    const datos = Object.fromEntries(new FormData(formulario))
    setEnviando(true)
    setMensaje(null)
    try {
      await pedir('/auth/register/', { metodo: 'POST', cuerpo: datos })
      formulario.reset()
      setMensaje({ tipo: 'success', texto: `Usuario "${datos.username}" creado.` })
    } catch (err) {
      setMensaje({ tipo: 'danger', texto: err.message })
    } finally {
      setEnviando(false)
    }
  }

  return (
    <div style={{ maxWidth: 420 }}>
      <h1 className="h3">Registrar usuario</h1>
      <p className="text-secondary">La cuenta parte como trabajador. El rol se cambia en Usuarios.</p>
      {mensaje && <Alerta tipo={mensaje.tipo}>{mensaje.texto}</Alerta>}
      <form className="card card-body" onSubmit={enviar}>
        <label className="form-label" htmlFor="username">Usuario</label>
        <input id="username" name="username" className="form-control mb-3" required autoComplete="off" />
        <label className="form-label" htmlFor="email">Correo</label>
        <input id="email" name="email" type="email" className="form-control mb-3" required autoComplete="off" />
        <label className="form-label" htmlFor="password">Contraseña</label>
        <input id="password" name="password" type="password" className="form-control mb-3" required
          minLength={8} autoComplete="new-password" />
        <button className="btn btn-primary w-100" disabled={enviando}>Crear cuenta</button>
      </form>
    </div>
  )
}

export default Registro
