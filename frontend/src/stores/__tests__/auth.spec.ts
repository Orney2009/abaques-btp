// @vitest-environment jsdom
import { AxiosError, type InternalAxiosRequestConfig } from 'axios'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it } from 'vitest'
import { api } from '@/services/api'
import { useAuthStore } from '../auth'

const adapterOrigine = api.defaults.adapter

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
    api.defaults.adapter = async (config: InternalAxiosRequestConfig) => {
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
        if (authorization !== `Bearer ${accessValide}`) {
          const reponse = { data: {}, status: 401, statusText: 'Unauthorized', headers: {}, config }
          throw new AxiosError('Unauthorized', AxiosError.ERR_BAD_REQUEST, config, null, reponse)
        }
        historiqueServi.push(authorization)
      }
      return { data, status: 200, statusText: 'OK', headers: {}, config }
    }
  })

  afterEach(() => {
    api.defaults.adapter = adapterOrigine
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
})
