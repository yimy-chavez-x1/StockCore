// formato de pesos y fechas

const pesos = new Intl.NumberFormat('es-CL', { style: 'currency', currency: 'CLP' })

export const dinero = (monto) => pesos.format(monto)

export const fechaHora = (fecha) =>
  new Date(fecha).toLocaleString('es-CL', { dateStyle: 'short', timeStyle: 'short' })

// sin el T00:00 muestra el dia anterior por la hora utc
export const diaCorto = (dia) =>
  new Date(`${dia}T00:00`).toLocaleDateString('es-CL', { weekday: 'short', day: 'numeric' })

export const contiene = (producto, texto) =>
  `${producto.nombre} ${producto.sku}`.toLowerCase().includes(texto.trim().toLowerCase())
