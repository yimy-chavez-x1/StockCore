import { createContext, useContext } from 'react'

export const SesionContext = createContext(null)

// para saber quien esta conectado desde cualquier componente
export const useSesion = () => useContext(SesionContext)
