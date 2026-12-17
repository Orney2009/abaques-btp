// @vitest-environment jsdom
import { createPinia } from 'pinia'
import { createMemoryHistory, createRouter } from 'vue-router'
import { cleanup, render, screen } from '@testing-library/vue'
import { afterEach, beforeEach, describe, expect, it } from 'vitest'
import { erreurReseau, simulerApi } from '@/services/__tests__/simulerApi'
import AccueilView from '../AccueilView.vue'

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
  afterEach(cleanup)

  it('affiche les catégories renvoyées par l’API', async () => {
    simulerApi(() => [{ id: '1', nom: 'Béton armé', slug: 'beton-arme', ordre_affichage: 1 }])

    rendreAccueil()

    expect(await screen.findByText('Béton armé')).toBeTruthy()
  })

  it('affiche un message quand l’API est injoignable', async () => {
    simulerApi((config) => {
      throw erreurReseau(config)
    })

    rendreAccueil()

    const alerte = await screen.findByRole('alert')
    expect(alerte.textContent).toBe('Impossible de charger les catégories pour le moment.')
  })
})
