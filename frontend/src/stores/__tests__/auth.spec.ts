// @vitest-environment jsdom
import type { InternalAxiosRequestConfig } from 'axios'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it } from 'vitest'
import { api } from '@/services/api'
import { useAuthStore } from '../auth'

const adapterOrigine = api.defaults.adapter

describe('store auth', () => {
  let refreshEnvoyes: string[]

  beforeEach(() => {
    localStorage.clear()
    setActivePinia(createPinia())
    refreshEnvoyes = []
    let rotation = 0
    api.defaults.adapter = async (config: InternalAxiosRequestConfig) => {
      let data: unknown = {}
      if (config.url === '/auth/token/') data = { access: 'access-0', refresh: 'refresh-0' }
      if (config.url === '/auth/token/refresh/') {
        refreshEnvoyes.push(JSON.parse(config.data).refresh)
        rotation += 1
        data = { access: `access-${rotation}`, refresh: `refresh-${rotation}` }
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
})
