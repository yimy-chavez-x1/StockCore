// resumen de ventas, solo lo ve el admin

import Alerta from '../components/Alerta'
import { diaCorto, dinero } from '../formato'
import { useDatos } from '../useDatos'

function Tarjeta({ icono, titulo, valor, detalle }) {
  return (
    <div className="col-6 col-lg-3">
      <div className="card card-body h-100 flex-row gap-3">
        <span className="icono d-none d-sm-flex"><i className={`bi bi-${icono}`} aria-hidden="true" /></span>
        <div>
          <div className="text-secondary">{titulo}</div>
          <div className="fs-3 fw-bold lh-sm">{valor}</div>
          <small className="text-secondary">{detalle}</small>
        </div>
      </div>
    </div>
  )
}

function Dashboard() {
  const { datos, error } = useDatos('/dashboard/')
  if (!datos) return error ? <Alerta>{error}</Alerta> : <p>Cargando…</p>

  const { hoy, mes, ultimos_7_dias: dias, mas_vendidos: masVendidos, stock_bajo: stockBajo } = datos
  const mayor = Math.max(...dias.map((d) => d.total), 1) // para el largo de las barras
  const promedio = mes.cantidad ? Math.round(mes.total / mes.cantidad) : 0

  return (
    <>
      <h1 className="h3 mb-3">Dashboard</h1>
      <div className="row g-3 mb-4">
        <Tarjeta icono="cash-coin" titulo="Vendido hoy" valor={dinero(hoy.total)} detalle={`Ventas: ${hoy.cantidad}`} />
        <Tarjeta icono="calendar3" titulo="Vendido este mes" valor={dinero(mes.total)} detalle={`Ventas: ${mes.cantidad}`} />
        <Tarjeta icono="graph-up" titulo="Promedio por venta" valor={dinero(promedio)} detalle="Este mes" />
        <Tarjeta icono="exclamation-triangle" titulo="Stock bajo" valor={stockBajo.length} detalle="Productos por reponer" />
      </div>

      <div className="row g-3">
        <section className="col-lg-6">
          <div className="card card-body h-100">
            <h2 className="h5">Últimos 7 días</h2>
            {dias.map((d) => (
              <div key={d.dia} className="d-flex align-items-center gap-2 py-1"
                title={`${diaCorto(d.dia)}: ${dinero(d.total)}`}>
                <span style={{ width: 60 }}>{diaCorto(d.dia)}</span>
                <div className="flex-grow-1">
                  <div className="barra-dia" style={{ width: `${(d.total / mayor) * 100}%` }} />
                </div>
                <span className="text-end" style={{ width: 100 }}>{dinero(d.total)}</span>
              </div>
            ))}
          </div>
        </section>

        <section className="col-lg-3">
          <div className="card card-body h-100">
            <h2 className="h5">Más vendidos del mes</h2>
            {masVendidos.map((p) => (
              <div key={p.producto} className="d-flex justify-content-between py-1">
                <span>{p.nombre}</span><strong>{p.unidades}</strong>
              </div>
            ))}
            {masVendidos.length === 0 && <span className="text-secondary">Sin ventas este mes.</span>}
          </div>
        </section>

        <section className="col-lg-3">
          <div className="card card-body h-100">
            <h2 className="h5">Por reponer</h2>
            {stockBajo.map((p) => (
              <div key={p.id} className="d-flex justify-content-between py-1">
                <span>{p.nombre}</span><strong>{p.stock_actual}</strong>
              </div>
            ))}
            {stockBajo.length === 0 && <span className="text-secondary">Todo con stock suficiente.</span>}
          </div>
        </section>
      </div>
    </>
  )
}

export default Dashboard
