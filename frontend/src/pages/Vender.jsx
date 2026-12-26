// buscar productos, armar la venta y cobrar

import { useState } from 'react'
import { pedir } from '../api'
import Alerta from '../components/Alerta'
import { contiene, dinero } from '../formato'
import { useDatos } from '../useDatos'

function Vender() {
  const { datos: productos, error: errorCarga, recargar } = useDatos('/productos/')
  const [busqueda, setBusqueda] = useState('')
  const [carrito, setCarrito] = useState({}) // { idProducto: cantidad }
  const [mensaje, setMensaje] = useState(null)
  const [enviando, setEnviando] = useState(false)

  if (!productos) return errorCarga ? <Alerta>{errorCarga}</Alerta> : <p>Cargando…</p>

  const visibles = productos.filter((p) => contiene(p, busqueda))
  const lineas = productos
    .filter((p) => p.id in carrito)
    .map((p) => ({ producto: p, cantidad: carrito[p.id] }))
  const total = lineas.reduce((suma, l) => suma + l.producto.precio * l.cantidad, 0)
  const valida = (l) =>
    Number.isInteger(Number(l.cantidad)) && l.cantidad >= 1 && l.cantidad <= l.producto.stock_actual
  const sePuedeCobrar = lineas.length > 0 && lineas.every(valida) && !enviando

  function agregar(producto) {
    const cantidad = Number(carrito[producto.id] ?? 0) + 1
    if (cantidad > producto.stock_actual) return
    setMensaje(null)
    setCarrito({ ...carrito, [producto.id]: cantidad })
  }

  function quitar(id) {
    const copia = { ...carrito }
    delete copia[id]
    setCarrito(copia)
  }

  // con enter se agrega, sirve para lector de codigos
  function agregarBuscado(e) {
    e.preventDefault()
    const texto = busqueda.trim().toLowerCase()
    if (!texto) return
    const exacto = productos.find((p) => p.sku.toLowerCase() === texto)
    const elegido = exacto ?? (visibles.length === 1 ? visibles[0] : null)
    if (!elegido) return
    agregar(elegido)
    setBusqueda('')
  }

  async function cobrar() {
    setEnviando(true)
    setMensaje(null)
    try {
      const items = lineas.map((l) => ({ producto: l.producto.id, cantidad: Number(l.cantidad) }))
      const venta = await pedir('/ventas/', { metodo: 'POST', cuerpo: { items } })
      setCarrito({})
      setMensaje({ tipo: 'success', texto: `Venta N° ${venta.id} registrada por ${dinero(venta.total)}.` })
    } catch (err) {
      // si se corta la conexion igual se pudo haber guardado
      const aviso = err.sinConexion ? ' Revisa el historial de ventas antes de cobrar de nuevo.' : ''
      setMensaje({ tipo: 'danger', texto: err.message + aviso })
    } finally {
      setEnviando(false)
      recargar() // para actualizar el stock
    }
  }

  return (
    <>
      <h1 className="h3 mb-3">Vender</h1>
      <Alerta>{errorCarga}</Alerta>
      {mensaje && <Alerta tipo={mensaje.tipo}>{mensaje.texto}</Alerta>}
      <div className="row g-4">
        <section className="col-lg-7">
          <form onSubmit={agregarBuscado}>
            <input className="form-control mb-3" placeholder="Buscar por nombre o código"
              aria-label="Buscar producto" value={busqueda} autoFocus
              onChange={(e) => setBusqueda(e.target.value)} />
          </form>
          <div className="list-group">
            {visibles.map((p) => (
              <button key={p.id} type="button" disabled={p.stock_actual === 0 || enviando}
                className="list-group-item list-group-item-action d-flex justify-content-between"
                onClick={() => agregar(p)}>
                <span>
                  {p.nombre} <small className="text-secondary">{p.sku}</small><br />
                  <small>{p.stock_actual === 0 ? 'Sin stock' : `Stock: ${p.stock_actual}`}</small>
                </span>
                <strong>{dinero(p.precio)}</strong>
              </button>
            ))}
          </div>
          {visibles.length === 0 && <p className="text-secondary">No hay productos para mostrar.</p>}
        </section>

        <section className="col-lg-5">
          <div className="card">
            <div className="card-body">
              <h2 className="h5">Venta actual</h2>
              {lineas.length === 0 && <p className="text-secondary">Elige productos de la lista.</p>}
              {lineas.map((l) => (
                <div key={l.producto.id} className="border-bottom py-2">
                  <div className="d-flex justify-content-between">
                    <span>{l.producto.nombre}</span>
                    <span>{dinero(l.producto.precio * l.cantidad)}</span>
                  </div>
                  <div className="d-flex gap-2 mt-1">
                    <input type="number" min="1" max={l.producto.stock_actual} disabled={enviando}
                      className={`form-control form-control-sm ${valida(l) ? '' : 'is-invalid'}`}
                      style={{ width: 90 }} aria-label={`Cantidad de ${l.producto.nombre}`}
                      value={l.cantidad}
                      onChange={(e) => setCarrito({ ...carrito, [l.producto.id]: e.target.value })} />
                    <button className="btn btn-sm btn-outline-secondary" disabled={enviando}
                      onClick={() => quitar(l.producto.id)}>Quitar</button>
                    {!valida(l) && <small className="text-danger">Máximo {l.producto.stock_actual}</small>}
                  </div>
                </div>
              ))}
              <div className="d-flex justify-content-between fs-4 my-3">
                <span>Total</span><strong>{dinero(total)}</strong>
              </div>
              <button className="btn btn-success btn-lg w-100" disabled={!sePuedeCobrar} onClick={cobrar}>
                {enviando ? 'Registrando…' : 'Cobrar'}
              </button>
            </div>
          </div>
        </section>
      </div>
    </>
  )
}

export default Vender
