// resumen de ventas, solo lo ve el admin

import Alerta from '../components/Alerta'
import { diaCorto, dinero } from '../formato'
import { useDatos } from '../useDatos'

function Tarjeta({ titulo, valor, detalle }) {
  return (
    <div className="col-6 col-lg-3">
      <div className="card card-body h-100">
        <span className="text-secondary">{titulo}</span>
        <span className="fs-3 fw-semibold">{valor}</span>
        <small className="text-secondary">{detalle}</small>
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
        <Tarjeta titulo="Vendido hoy" valor={dinero(hoy.total)} detalle={`Ventas: ${hoy.cantidad}`} />
        <Tarjeta titulo="Vendido este mes" valor={dinero(mes.total)} detalle={`Ventas: ${mes.cantidad}`} />
        <Tarjeta titulo="Promedio por venta" valor={dinero(promedio)} detalle="Este mes" />
        <Tarjeta titulo="Stock bajo" valor={stockBajo.length} detalle="Productos por reponer" />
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
                  <div style={{
                    width: `${(d.total / mayor) * 100}%`, height: 14,
                    background: '#2a78d6', borderRadius: '0 4px 4px 0',
                  }} />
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
