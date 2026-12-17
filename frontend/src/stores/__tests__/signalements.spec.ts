import { AxiosError, type InternalAxiosRequestConfig } from 'axios'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { api } from '@/services/api'
import { useSignalementsStore } from '../signalements'

const adaptateurParDefaut = api.defaults.adapter

function repondre(status: number, data: unknown) {
  api.defaults.adapter = (config: InternalAxiosRequestConfig) => {
    const response = { status, statusText: '', headers: {}, config, data }
    if (status < 400) return Promise.resolve(response)
    return Promise.reject(new AxiosError('Request failed', 'ERR_BAD_REQUEST', config, null, response))
  }
}

describe('useSignalementsStore().envoyer', () => {
  beforeEach(() => {
    // Environnement Node : le store d'auth, lu par l'intercepteur de l'API, lit localStorage.
    vi.stubGlobal('localStorage', { getItem: () => null, setItem: () => {}, removeItem: () => {} })
    setActivePinia(createPinia())
  })

  afterEach(() => {
    api.defaults.adapter = adaptateurParDefaut
    vi.unstubAllGlobals()
  })

  it("marque le signalement comme envoyé quand l'API l'accepte", async () => {
    repondre(201, { id: 'x', message: 'Abaque manquant' })
    const store = useSignalementsStore()

    await store.envoyer('Abaque manquant')

    expect(store.envoye).toBe(true)
    expect(store.erreur).toBe('')
  })

  it("demande de réessayer plus tard quand le quota d'envois est atteint", async () => {
    repondre(429, {
      error: { code: 'throttled', message: 'Requête ralentie. Réessayez dans 3540 secondes.', details: {} },
    })
    const store = useSignalementsStore()

    await store.envoyer('Abaque manquant')

    expect(store.envoye).toBe(false)
    expect(store.erreur).toBe('Trop de signalements envoyés depuis cet appareil. Réessayez un peu plus tard.')
  })

  it("affiche l'erreur de validation renvoyée par l'API", async () => {
    repondre(400, {
      error: {
        code: 'validation_error',
        message: 'Les données envoyées sont invalides.',
        details: { message: ['Assurez-vous que ce champ comporte au plus 2000 caractères.'] },
      },
    })
    const store = useSignalementsStore()

    await store.envoyer('x'.repeat(2001))

    expect(store.erreur).toBe('Assurez-vous que ce champ comporte au plus 2000 caractères.')
  })

  it("garde un message générique quand l'API ne répond pas avec son enveloppe", async () => {
    repondre(502, '<html>Bad gateway</html>')
    const store = useSignalementsStore()

    await store.envoyer('Abaque manquant')

    expect(store.erreur).toBe("Impossible d'envoyer le signalement pour le moment.")
  })
})
