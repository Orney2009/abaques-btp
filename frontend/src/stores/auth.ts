import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import { api } from '@/services/api'

const CLE_ACCESS = 'abaques_btp_access'
const CLE_REFRESH = 'abaques_btp_refresh'

// Store d'authentification (DTS section 4.1/6.3) — connexion/inscription
// optionnelles, tokens JWT persistés en localStorage pour survivre au rechargement.
export const useAuthStore = defineStore('auth', () => {
  const accessToken = ref<string | null>(localStorage.getItem(CLE_ACCESS))

  const estConnecte = computed(() => accessToken.value !== null)

  function definirTokens(access: string, refresh?: string) {
    accessToken.value = access
    localStorage.setItem(CLE_ACCESS, access)
    if (refresh) localStorage.setItem(CLE_REFRESH, refresh)
  }

  function deconnexion() {
    accessToken.value = null
    localStorage.removeItem(CLE_ACCESS)
    localStorage.removeItem(CLE_REFRESH)
  }

  async function connexion(email: string, password: string) {
    const { data } = await api.post('/auth/token/', { email, password })
    definirTokens(data.access, data.refresh)
  }

  async function inscription(email: string, password: string) {
    await api.post('/auth/register/', { email, password })
    await connexion(email, password)
  }

  async function rafraichir(): Promise<string> {
    // Lu dans localStorage, partagé entre onglets : avec la rotation, un autre
    // onglet a pu remplacer le refresh depuis le chargement de celui-ci.
    const refresh = localStorage.getItem(CLE_REFRESH)
    if (!refresh) throw new Error('Aucun refresh token disponible')
    const { data } = await api.post('/auth/token/refresh/', { refresh })
    definirTokens(data.access, data.refresh)
    return data.access
  }

  return { accessToken, estConnecte, connexion, inscription, deconnexion, rafraichir }
})
