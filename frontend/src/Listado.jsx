// lista de prueba, ya no se usa

 function Listado() {

 const productos = [
    { id: 1, nombre: "Arroz", stock: 50 },
    { id: 2, nombre: "Aceite", stock: 12 },
    { id: 3, nombre: "Azúcar", stock: 3 },
    { id: 4, nombre: "Harina", stock: 0 },
  ]
 
  return (
    <div>
      <ul>
        {productos.map(producto => (
          <li key={producto.id}>
            {producto.nombre} - Stock: {producto.stock}
          </li>
        ))}
      </ul>
    </div>
  )
}

export default Listado