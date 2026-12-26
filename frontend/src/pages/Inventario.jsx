// el trabajador solo mira, los botones son para el admin

import { useState } from 'react'
import { pedir } from '../api'
import Alerta from '../components/Alerta'
import Categorias from '../components/Categorias'
import FormProducto from '../components/FormProducto'
import FormStock from '../components/FormStock'
import { contiene, dinero } from '../formato'
import { useSesion } from '../sesion'
import { useDatos } from '../useDatos'

function Inventario() {
  const { esAdmin } = useSesion()
  const productos = useDatos('/productos/')
  const categorias = useDatos('/categorias/')
  const [busqueda, setBusqueda] = useState('')
  const [panel, setPanel] = useState(null) // { tipo: 'producto' | 'stock', producto }
  const [mensaje, setMensaje] = useState(null)

  const error = productos.error || categorias.error
  if (!productos.datos || !categorias.datos) return error ? <Alerta>{error}</Alerta> : <p>Cargando…</p>

  function abrir(tipo, producto = {}) {
    setMensaje(null)
    setPanel({ tipo, producto })
    window.scrollTo(0, 0)
  }

  function guardado(texto) {
    setPanel(null)
    setMensaje({ tipo: 'success', texto })
    productos.recargar()
  }

  async function eliminar(producto) {
    if (!window.confirm(`¿Eliminar "${producto.nombre}"?`)) return
    try {
      await pedir(`/productos/${producto.id}/`, { metodo: 'DELETE' })
      guardado(`Producto "${producto.nombre}" eliminado.`)
    } catch (err) {
      setMensaje({ tipo: 'danger', texto: err.message })
    }
  }

  const visibles = productos.datos.filter((p) => contiene(p, busqueda))
  // con key el formulario se reinicia al cambiar de producto
  const clavePanel = panel && `${panel.tipo}-${panel.producto.id}`
  const propsPanel = panel && {
    producto: panel.producto,
    onGuardado: guardado,
    onCancelar: () => setPanel(null),
  }

  return (
    <>
      <div className="d-flex justify-content-between mb-3">
        <h1 className="h3">Inventario</h1>
        {esAdmin && (
          <button className="btn btn-primary" disabled={categorias.datos.length === 0}
            onClick={() => abrir('producto')}>Nuevo producto</button>
        )}
      </div>
      <Alerta>{error}</Alerta>
      {mensaje && <Alerta tipo={mensaje.tipo}>{mensaje.texto}</Alerta>}
      {panel?.tipo === 'producto' && (
        <FormProducto {...propsPanel} key={clavePanel} categorias={categorias.datos} />
      )}
      {panel?.tipo === 'stock' && <FormStock {...propsPanel} key={clavePanel} />}

      <input className="form-control mb-3" placeholder="Buscar por nombre o código" aria-label="Buscar producto"
        value={busqueda} onChange={(e) => setBusqueda(e.target.value)} />
      <div className="table-responsive">
        <table className="table align-middle">
          <thead>
            <tr>
              <th>Producto</th><th>Categoría</th><th className="text-end">Precio</th>
              <th className="text-end">Stock</th>{esAdmin && <th></th>}
            </tr>
          </thead>
          <tbody>
            {visibles.map((p) => (
              <tr key={p.id}>
                <td>{p.nombre}<br /><small className="text-secondary">{p.sku}</small></td>
                <td>{p.categoria_nombre}</td>
                <td className="text-end">{dinero(p.precio)}</td>
                <td className="text-end">
                  {p.stock_bajo && <span className="badge text-bg-warning me-2">Stock bajo</span>}
                  {p.stock_actual}
                </td>
                {esAdmin && (
                  <td className="text-end text-nowrap">
                    <button className="btn btn-sm btn-outline-primary me-1" onClick={() => abrir('stock', p)}>Stock</button>
                    <button className="btn btn-sm btn-outline-secondary me-1" onClick={() => abrir('producto', p)}>Editar</button>
                    <button className="btn btn-sm btn-outline-danger" onClick={() => eliminar(p)}>Eliminar</button>
                  </td>
                )}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {visibles.length === 0 && <p className="text-secondary">No hay productos para mostrar.</p>}

      {esAdmin && <Categorias categorias={categorias.datos} onCambio={categorias.recargar} />}
    </>
  )
}

export default Inventario
