// @vitest-environment jsdom
import { AxiosError, type InternalAxiosRequestConfig } from 'axios'
import { createPinia } from 'pinia'
import { createMemoryHistory, createRouter } from 'vue-router'
import { cleanup, render, screen } from '@testing-library/vue'
import { afterEach, beforeEach, describe, expect, it } from 'vitest'
import { api } from '@/services/api'
import AccueilView from '../AccueilView.vue'

const adapterOrigine = api.defaults.adapter

function rendreAccueil() {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/', name: 'accueil', component: AccueilView },
      { path: '/abaques', name: 'abaques', component: AccueilView },
    ],
  })
  return render(AccueilView, { global: { plugins: [createPinia(), router] } })
}

describe('AccueilView', () => {
  beforeEach(() => localStorage.clear())
  afterEach(() => {
    cleanup()
    api.defaults.adapter = adapterOrigine
  })

  it('affiche les catégories renvoyées par l’API', async () => {
    api.defaults.adapter = async (config: InternalAxiosRequestConfig) => ({
      data: [{ id: '1', nom: 'Béton armé', slug: 'beton-arme', ordre_affichage: 1 }],
      status: 200,
      statusText: 'OK',
      headers: {},
      config,
    })

    rendreAccueil()

    expect(await screen.findByText('Béton armé')).toBeTruthy()
  })

  it('affiche un message quand l’API est injoignable', async () => {
    api.defaults.adapter = async (config: InternalAxiosRequestConfig) => {
      throw new AxiosError('Network Error', AxiosError.ERR_NETWORK, config)
    }

    rendreAccueil()

    const alerte = await screen.findByRole('alert')
    expect(alerte.textContent).toBe('Impossible de charger les catégories pour le moment.')
  })
})
