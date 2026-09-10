import axios from 'axios'
import { useAuthStore } from '@/stores/auth'

// Client API — voir DTS section 6.1.
export const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL,
})

api.interceptors.request.use((config) => {
  const auth = useAuthStore()
  if (auth.accessToken) {
    config.headers.Authorization = `Bearer ${auth.accessToken}`
  }
  return config
})

// Sur un 401, tente un rafraîchissement du token une seule fois avant de
// rejouer la requête d'origine ; les routes /auth/ elles-mêmes sont exclues
// pour éviter une boucle si le refresh token est lui-même invalide/expiré.
let rafraichissementEnCours: Promise<string> | null = null

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const requeteOriginale = error.config
    const estRouteAuth = requeteOriginale?.url?.startsWith('/auth/')

    if (error.response?.status !== 401 || !requeteOriginale || requeteOriginale._retry || estRouteAuth) {
      return Promise.reject(error)
    }

    requeteOriginale._retry = true
    const auth = useAuthStore()

    try {
      rafraichissementEnCours ??= auth.rafraichir()
      const nouveauAccessToken = await rafraichissementEnCours
      requeteOriginale.headers.Authorization = `Bearer ${nouveauAccessToken}`
      return api(requeteOriginale)
    } catch (erreurRafraichissement) {
      auth.deconnexion()
      return Promise.reject(erreurRafraichissement)
    } finally {
      rafraichissementEnCours = null
    }
  },
)
