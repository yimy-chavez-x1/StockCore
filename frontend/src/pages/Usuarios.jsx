// cambiar rol y activar o desactivar, solo admin

import { useState } from 'react'
import { pedir } from '../api'
import Alerta from '../components/Alerta'
import { useSesion } from '../sesion'
import { useDatos } from '../useDatos'

function Usuarios() {
  const { usuario: yo } = useSesion()
  const { datos: usuarios, error: errorCarga, recargar } = useDatos('/usuarios/')
  const [error, setError] = useState('')

  if (!usuarios) return errorCarga ? <Alerta>{errorCarga}</Alerta> : <p>Cargando…</p>

  async function cambiar(id, cuerpo) {
    setError('')
    try {
      await pedir(`/usuarios/${id}/`, { metodo: 'PATCH', cuerpo })
    } catch (err) {
      setError(err.message)
    }
    recargar()
  }

  return (
    <>
      <h1 className="h3">Usuarios</h1>
      <p className="text-secondary">Aquí puedes cambiar el rol o desactivar una cuenta.</p>
      <Alerta>{error || errorCarga}</Alerta>
      <div className="table-responsive">
        <table className="table align-middle">
          <thead><tr><th>Usuario</th><th>Correo</th><th>Rol</th><th>Estado</th><th></th></tr></thead>
          <tbody>
            {usuarios.map((u) => (
              <tr key={u.id}>
                <td>{u.username}{u.id === yo.id && ' (tú)'}</td>
                <td>{u.email}</td>
                <td>
                  <select className="form-select form-select-sm" style={{ width: 140 }} value={u.rol}
                    disabled={u.id === yo.id} aria-label={`Rol de ${u.username}`}
                    onChange={(e) => cambiar(u.id, { rol: e.target.value })}>
                    <option value="trabajador">Trabajador</option>
                    <option value="admin">Administrador</option>
                  </select>
                </td>
                <td>{u.is_active ? 'Activo' : 'Desactivado'}</td>
                <td className="text-end">
                  <button className="btn btn-sm btn-outline-secondary" disabled={u.id === yo.id}
                    onClick={() => cambiar(u.id, { is_active: !u.is_active })}>
                    {u.is_active ? 'Desactivar' : 'Activar'}
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  )
}

export default Usuarios
