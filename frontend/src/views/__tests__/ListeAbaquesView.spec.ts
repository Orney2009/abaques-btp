// @vitest-environment jsdom
import { createPinia } from 'pinia'
import { createMemoryHistory, createRouter } from 'vue-router'
import { cleanup, render, screen } from '@testing-library/vue'
import { afterEach, beforeEach, describe, expect, it } from 'vitest'
import { erreurReseau, simulerApi } from '@/services/__tests__/simulerApi'
import ListeAbaquesView from '../ListeAbaquesView.vue'

describe('ListeAbaquesView', () => {
  beforeEach(() => localStorage.clear())
  afterEach(cleanup)

  it('affiche un message quand les catégories ne se chargent pas', async () => {
    simulerApi((config) => {
      if (config.url === '/categories/') throw erreurReseau(config)
      return []
    })
    const router = createRouter({
      history: createMemoryHistory(),
      routes: [{ path: '/abaques', name: 'abaques', component: ListeAbaquesView }],
    })
    await router.push('/abaques')

    render(ListeAbaquesView, { global: { plugins: [createPinia(), router] } })

    expect(await screen.findByText('Impossible de charger les catégories pour le moment.')).toBeTruthy()
  })
})
