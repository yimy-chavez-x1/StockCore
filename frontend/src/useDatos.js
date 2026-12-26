// para cargar datos al abrir una pantalla

import { useCallback, useEffect, useState } from 'react'
import { pedir } from './api'

// ej useDatos('/productos/')
export function useDatos(ruta) {
  const [estado, setEstado] = useState({ datos: null, error: '' })
  const [version, setVersion] = useState(0)

  useEffect(() => {
    let vigente = true // por si cambian de pantalla antes de que responda
    pedir(ruta).then(
      (datos) => vigente && setEstado({ datos, error: '' }),
      (error) => vigente && setEstado((previo) => ({ ...previo, error: error.message })),
    )
    return () => { vigente = false }
  }, [ruta, version])

  const recargar = useCallback(() => setVersion((v) => v + 1), [])
  return { ...estado, recargar }
}
