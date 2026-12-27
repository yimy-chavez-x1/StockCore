// historial, el trabajador ve solo sus ventas y el admin las puede anular

import { useState } from 'react'
import { pedir } from '../api'
import Alerta from '../components/Alerta'
import { dinero, fechaHora } from '../formato'
import { useSesion } from '../sesion'
import { useDatos } from '../useDatos'

function Ventas() {
  const { esAdmin } = useSesion()
  const [pagina, setPagina] = useState(1)
  const { datos, error: errorCarga, recargar } = useDatos(`/ventas/?page=${pagina}`)
  const [error, setError] = useState('')
  const [anulando, setAnulando] = useState(null) // id de la venta que se esta anulando

  if (!datos) return errorCarga ? <Alerta>{errorCarga}</Alerta> : <p>Cargando…</p>

  async function anular(venta) {
    const pregunta = `¿Anular la venta N° ${venta.id} por ${dinero(venta.total)}? ` +
      'El stock se devuelve y no se puede deshacer.'
    if (!window.confirm(pregunta)) return
    setError('')
    setAnulando(venta.id)
    try {
      await pedir(`/ventas/${venta.id}/anular/`, { metodo: 'POST' })
    } catch (err) {
      setError(err.message)
    }
    setAnulando(null)
    recargar()
  }

  return (
    <>
      <h1 className="h3 mb-3">{esAdmin ? 'Ventas' : 'Mis ventas'}</h1>
      <Alerta>{error || errorCarga}</Alerta>
      <div className="table-responsive">
        <table className="table">
          <thead>
            <tr>
              <th>N°</th><th>Fecha</th>{esAdmin && <th>Vendedor</th>}<th>Productos</th>
              <th className="text-end">Total</th>{esAdmin && <th></th>}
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
                <td className="text-end">
                  {v.anulada_en ? (
                    <>
                      <s className="text-secondary">{dinero(v.total)}</s>
                      <div><span className="badge text-bg-secondary">Anulada</span></div>
                      <small className="text-secondary">
                        por {v.anulada_por}, {fechaHora(v.anulada_en)}
                      </small>
                    </>
                  ) : <strong>{dinero(v.total)}</strong>}
                </td>
                {esAdmin && (
                  <td className="text-end">
                    {!v.anulada_en && (
                      <button className="btn btn-sm btn-outline-danger" disabled={anulando !== null}
                        aria-label={`Anular venta ${v.id}`} onClick={() => anular(v)}>
                        {anulando === v.id ? 'Anulando…' : 'Anular'}
                      </button>
                    )}
                  </td>
                )}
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
