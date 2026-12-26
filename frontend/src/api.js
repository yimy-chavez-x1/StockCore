// todas las llamadas a django pasan por aca

const CLAVE = 'stockcore_tokens'

export const leerTokens = () => JSON.parse(localStorage.getItem(CLAVE))
export const guardarTokens = (tokens) => localStorage.setItem(CLAVE, JSON.stringify(tokens))
export const borrarTokens = () => localStorage.removeItem(CLAVE)


function textoDeError(datos, campo = '') {
  if (typeof datos === 'string') return campo ? `${campo}: ${datos}` : datos
  if (Array.isArray(datos)) return datos.map((d) => textoDeError(d, campo)).filter(Boolean).join(' ')
  if (datos && typeof datos === 'object') {
    return Object.entries(datos)
      .map(([clave, valor]) =>
        textoDeError(valor, ['detail', 'non_field_errors'].includes(clave) ? '' : clave))
      .filter(Boolean)
      .join(' ')
  }
  return ''
}

async function enviar(ruta, { metodo = 'GET', cuerpo } = {}, conToken = true) {
  const headers = {}
  if (cuerpo) headers['Content-Type'] = 'application/json'
  const tokens = leerTokens()
  if (conToken && tokens) headers.Authorization = `Bearer ${tokens.access}`

  try {
    return await fetch(`/api${ruta}`, {
      method: metodo,
      headers,
      body: cuerpo && JSON.stringify(cuerpo),
    })
  } catch {
    const error = new Error('No se pudo conectar con el servidor.')
    error.sinConexion = true
    throw error
  }
}

async function leerRespuesta(respuesta) {
  if (respuesta.status === 204) return null 
  const datos = await respuesta.json().catch(() => null)
  if (respuesta.ok) return datos
  const error = new Error(textoDeError(datos) || 'El servidor tuvo un problema. Intenta de nuevo.')
  error.sinConexion = respuesta.status >= 500
  throw error
}

// si a varias les da 401 al mismo tiempo se renueva una sola vez
let renovacion = null

function renovarToken() {
  renovacion ??= (async () => {
    const tokens = leerTokens()
    if (!tokens) return false
    const respuesta = await enviar(
      '/auth/refresh/', { metodo: 'POST', cuerpo: { refresh: tokens.refresh } }, false,
    )
    if (respuesta.status === 401) return false
    const { access } = await leerRespuesta(respuesta)
    guardarTokens({ ...tokens, access })
    return true
  })().finally(() => { renovacion = null })
  return renovacion
}

// el login va sin token
export const pedirPublico = async (ruta, cuerpo) =>
  leerRespuesta(await enviar(ruta, { metodo: 'POST', cuerpo }, false))

// para todo lo demas, si el token vencio lo renueva y prueba de nuevo
export async function pedir(ruta, opciones) {
  let respuesta = await enviar(ruta, opciones)
  if (respuesta.status === 401) {
    if (await renovarToken()) respuesta = await enviar(ruta, opciones)
    if (respuesta.status === 401) {
      borrarTokens()
      window.dispatchEvent(new Event('sesion-vencida'))
      throw new Error('Tu sesión venció. Vuelve a entrar.')
    }
  }
  return leerRespuesta(respuesta)
}
