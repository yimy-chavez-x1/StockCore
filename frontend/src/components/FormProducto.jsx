import { useState } from 'react'
import { pedir } from '../api'
import Alerta from './Alerta'

// sirve para crear y para editar, si trae id es editar
function FormProducto({ producto, categorias, onGuardado, onCancelar }) {
  const editando = Boolean(producto.id)
  const [error, setError] = useState('')
  const [enviando, setEnviando] = useState(false)

  async function guardar(e) {
    e.preventDefault()
    const cuerpo = Object.fromEntries(new FormData(e.target))
    setEnviando(true)
    setError('')
    try {
      await pedir(editando ? `/productos/${producto.id}/` : '/productos/', {
        metodo: editando ? 'PATCH' : 'POST',
        cuerpo,
      })
      onGuardado(`Producto "${cuerpo.nombre}" guardado.`)
    } catch (err) {
      setError(err.message)
      setEnviando(false)
    }
  }

  return (
    <form className="card card-body mb-4" onSubmit={guardar}>
      <h2 className="h5">{editando ? `Editar ${producto.nombre}` : 'Nuevo producto'}</h2>
      <Alerta>{error}</Alerta>
      <div className="row g-3">
        <label className="col-md-6">Nombre
          <input name="nombre" className="form-control" defaultValue={producto.nombre} required maxLength={150} autoFocus />
        </label>
        <label className="col-md-3">Código / SKU
          <input name="sku" className="form-control" defaultValue={producto.sku} required maxLength={50} />
        </label>
        <label className="col-md-3">Categoría
          <select name="categoria" className="form-select" defaultValue={producto.categoria ?? ''} required>
            <option value="" disabled>Elegir…</option>
            {categorias.map((c) => <option key={c.id} value={c.id}>{c.nombre}</option>)}
          </select>
        </label>
        <label className="col-md-4">Precio
          <input name="precio" type="number" min="0" className="form-control" defaultValue={producto.precio} required />
        </label>
        {!editando && (
          <label className="col-md-4">Stock inicial
            <input name="stock_actual" type="number" min="0" className="form-control" defaultValue={0} required />
          </label>
        )}
        <label className="col-md-4">Avisar cuando queden
          <input name="stock_minimo" type="number" min="0" className="form-control" defaultValue={producto.stock_minimo ?? 0} required />
        </label>
        <label className="col-12">Descripción (opcional)
          <textarea name="descripcion" className="form-control" rows="2" defaultValue={producto.descripcion} />
        </label>
      </div>
      <div className="mt-3 d-flex gap-2">
        <button className="btn btn-primary" disabled={enviando}>Guardar</button>
        <button type="button" className="btn btn-outline-secondary" onClick={onCancelar}>Cancelar</button>
      </div>
    </form>
  )
}

export default FormProducto
