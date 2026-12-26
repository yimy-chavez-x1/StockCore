// historial, el trabajador ve solo sus ventas

import { useState } from 'react'
import Alerta from '../components/Alerta'
import { dinero, fechaHora } from '../formato'
import { useSesion } from '../sesion'
import { useDatos } from '../useDatos'

function Ventas() {
  const { esAdmin } = useSesion()
  const [pagina, setPagina] = useState(1)
  const { datos, error } = useDatos(`/ventas/?page=${pagina}`)

  if (!datos) return error ? <Alerta>{error}</Alerta> : <p>Cargando…</p>

  return (
    <>
      <h1 className="h3 mb-3">{esAdmin ? 'Ventas' : 'Mis ventas'}</h1>
      <Alerta>{error}</Alerta>
      <div className="table-responsive">
        <table className="table">
          <thead>
            <tr>
              <th>N°</th><th>Fecha</th>{esAdmin && <th>Vendedor</th>}<th>Productos</th>
              <th className="text-end">Total</th>
            </tr>
          </thead>
          <tbody>
            {datos.results.map((v) => (
              <tr key={v.id}>
                <td>{v.id}</td>
                <td>{fechaHora(v.fecha)}</td>
                {esAdmin && <td>{v.vendedor}</td>}
                <td>
                  {v.detalles.map((d) => (
                    <div key={d.id}>
                      {d.cantidad} × {d.producto_nombre}{' '}
                      <small className="text-secondary">({dinero(d.precio_unitario)} c/u)</small>
                    </div>
                  ))}
                </td>
                <td className="text-end"><strong>{dinero(v.total)}</strong></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {datos.count === 0 && <p className="text-secondary">Todavía no hay ventas.</p>}
      {(datos.previous || datos.next) && (
        <div className="d-flex align-items-center gap-3">
          <button className="btn btn-outline-secondary" disabled={!datos.previous}
            onClick={() => setPagina(pagina - 1)}>Anterior</button>
          <span>Página {pagina}</span>
          <button className="btn btn-outline-secondary" disabled={!datos.next}
            onClick={() => setPagina(pagina + 1)}>Siguiente</button>
        </div>
      )}
    </>
  )
}

export default Ventas
