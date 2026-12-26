// para sumar o restar stock

import { useState } from 'react'
import { pedir } from '../api'
import Alerta from './Alerta'

function FormStock({ producto, onGuardado, onCancelar }) {
  const [cantidad, setCantidad] = useState('')
  const [error, setError] = useState('')
  const [enviando, setEnviando] = useState(false)

  async function guardar(e) {
    e.preventDefault()
    setEnviando(true)
    setError('')
    try {
      const nuevo = await pedir(`/productos/${producto.id}/ajustar-stock/`, {
        metodo: 'POST',
        cuerpo: { cantidad },
      })
      onGuardado(`${nuevo.nombre} quedó con ${nuevo.stock_actual} unidades.`)
    } catch (err) {
      setError(err.message)
      setEnviando(false)
    }
  }

  return (
    <form className="card card-body mb-4" onSubmit={guardar}>
      <h2 className="h5">Ajustar stock de {producto.nombre}</h2>
      <p className="mb-2">Hay {producto.stock_actual}. Escribe cuánto sumar (10) o restar (-3).</p>
      <Alerta>{error}</Alerta>
      <div className="d-flex gap-2">
        <input type="number" className="form-control" style={{ maxWidth: 140 }} value={cantidad} required
          autoFocus aria-label="Cantidad a sumar o restar" onChange={(e) => setCantidad(e.target.value)} />
        <button className="btn btn-primary" disabled={enviando}>Ajustar</button>
        <button type="button" className="btn btn-outline-secondary" onClick={onCancelar}>Cancelar</button>
      </div>
    </form>
  )
}

export default FormStock
