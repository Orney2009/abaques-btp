// @vitest-environment jsdom
import { createPinia, setActivePinia } from 'pinia'
import { beforeEach, describe, expect, it } from 'vitest'
import { api } from '@/services/api'
import { erreurHttp, simulerApi } from '@/services/__tests__/simulerApi'
import { useAuthStore } from '../auth'

describe('store auth', () => {
  let refreshEnvoyes: string[]
  let accessValide: string | null
  let historiqueServi: string[]

  beforeEach(() => {
    localStorage.clear()
    setActivePinia(createPinia())
    refreshEnvoyes = []
    historiqueServi = []
    accessValide = null
    let rotation = 0
    simulerApi((config) => {
      let data: unknown = {}
      if (config.url === '/auth/token/') {
        accessValide = 'access-0'
        data = { access: 'access-0', refresh: 'refresh-0' }
      }
      if (config.url === '/auth/token/refresh/') {
        refreshEnvoyes.push(JSON.parse(config.data).refresh)
        rotation += 1
        accessValide = `access-${rotation}`
        data = { access: accessValide, refresh: `refresh-${rotation}` }
      }
      if (config.url === '/historique/') {
        const authorization = String(config.headers.Authorization)
        if (authorization !== `Bearer ${accessValide}`) throw erreurHttp(config, 401)
        historiqueServi.push(authorization)
      }
      return data
    })
  })

  it('renouvelle la session avec le refresh token reçu lors de la rotation', async () => {
    const auth = useAuthStore()
    await auth.connexion('etudiant@example.com', 'motdepasse')

    await auth.rafraichir()
    await auth.rafraichir()

    expect(refreshEnvoyes).toEqual(['refresh-0', 'refresh-1'])
  })

  it('conserve le refresh token renouvelé après un rechargement de page', async () => {
    await useAuthStore().connexion('etudiant@example.com', 'motdepasse')
    await useAuthStore().rafraichir()

    setActivePinia(createPinia())
    await useAuthStore().rafraichir()

    expect(refreshEnvoyes).toEqual(['refresh-0', 'refresh-1'])
  })

  it('rejoue une requête refusée après renouvellement, avec le refresh reçu à chaque rotation', async () => {
    await useAuthStore().connexion('etudiant@example.com', 'motdepasse')

    accessValide = 'access-expire-cote-serveur'
    await api.get('/historique/')
    accessValide = 'access-expire-cote-serveur'
    await api.get('/historique/')

    expect(historiqueServi).toEqual(['Bearer access-1', 'Bearer access-2'])
    expect(refreshEnvoyes).toEqual(['refresh-0', 'refresh-1'])
  })

  it('renouvelle avec le refresh qu’un autre onglet vient de recevoir', async () => {
    const auth = useAuthStore()
    await auth.connexion('etudiant@example.com', 'motdepasse')

    localStorage.setItem('abaques_btp_refresh', 'refresh-autre-onglet')
    await auth.rafraichir()

    expect(refreshEnvoyes).toEqual(['refresh-autre-onglet'])
  })
})
