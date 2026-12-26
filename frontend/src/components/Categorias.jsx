// crear y borrar categorias, sale abajo en inventario

import { useState } from 'react'
import { pedir } from '../api'
import Alerta from './Alerta'

function Categorias({ categorias, onCambio }) {
  const [nombre, setNombre] = useState('')
  const [error, setError] = useState('')

  async function ejecutar(accion) {
    setError('')
    try {
      await accion()
      onCambio()
    } catch (err) {
      setError(err.message)
    }
  }

  function crear(e) {
    e.preventDefault()
    ejecutar(async () => {
      await pedir('/categorias/', { metodo: 'POST', cuerpo: { nombre } })
      setNombre('')
    })
  }

  function eliminar(categoria) {
    if (!window.confirm(`¿Eliminar la categoría "${categoria.nombre}"?`)) return
    ejecutar(() => pedir(`/categorias/${categoria.id}/`, { metodo: 'DELETE' }))
  }

  return (
    <section className="card card-body mb-4">
      <h2 className="h5">Categorías</h2>
      <Alerta>{error}</Alerta>
      <div className="d-flex flex-wrap gap-2 mb-3">
        {categorias.map((c) => (
          <span key={c.id} className="border rounded px-2 py-1 d-flex align-items-center gap-2">
            {c.nombre}
            <button className="btn-close" style={{ fontSize: 10 }} aria-label={`Eliminar ${c.nombre}`}
              onClick={() => eliminar(c)} />
          </span>
        ))}
        {categorias.length === 0 && <span className="text-secondary">Crea una para poder agregar productos.</span>}
      </div>
      <form className="d-flex gap-2" onSubmit={crear}>
        <input className="form-control" style={{ maxWidth: 260 }} placeholder="Nueva categoría" required
          maxLength={80} aria-label="Nueva categoría" value={nombre} onChange={(e) => setNombre(e.target.value)} />
        <button className="btn btn-outline-primary">Agregar</button>
      </form>
    </section>
  )
}

export default Categorias
