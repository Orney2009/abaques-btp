// @vitest-environment jsdom
import type { InternalAxiosRequestConfig } from 'axios'
import { createPinia } from 'pinia'
import { createMemoryHistory, createRouter } from 'vue-router'
import { cleanup, fireEvent, render, screen } from '@testing-library/vue'
import { afterEach, beforeEach, describe, expect, it } from 'vitest'
import { api } from '@/services/api'
import HistoriqueView from '../HistoriqueView.vue'

const adapterOrigine = api.defaults.adapter

function pageHistorique(numero: number) {
  return {
    count: 25,
    next: numero < 3 ? `/historique/?page=${numero + 1}` : null,
    previous: numero > 1 ? `/historique/?page=${numero - 1}` : null,
    results: [
      {
        id: `entree-${numero}`,
        abaque: { nom: `Abaque de la page ${numero}`, slug: `abaque-${numero}` },
        consulte_le: '2026-12-01T10:00:00Z',
      },
    ],
  }
}

function rendreHistorique() {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/', component: HistoriqueView },
      { path: '/abaques/:slug', name: 'abaque-detail', component: HistoriqueView },
    ],
  })
  return render(HistoriqueView, { global: { plugins: [createPinia(), router] } })
}

describe('HistoriqueView', () => {
  beforeEach(() => {
    localStorage.clear()
    api.defaults.adapter = async (config: InternalAxiosRequestConfig) => ({
      data: pageHistorique(Number(config.params?.page ?? 1)),
      status: 200,
      statusText: 'OK',
      headers: {},
      config,
    })
  })

  afterEach(() => {
    cleanup()
    api.defaults.adapter = adapterOrigine
  })

  it('nomme les boutons de pagination pour les lecteurs d’écran', async () => {
    rendreHistorique()
    await screen.findByText('Abaque de la page 1')

    await fireEvent.click(screen.getByRole('button', { name: 'Page suivante' }))
    await screen.findByText('Abaque de la page 2')

    await fireEvent.click(screen.getByRole('button', { name: 'Page précédente' }))
    expect(await screen.findByText('Abaque de la page 1')).toBeTruthy()
  })

  it('garde le focus sur la pagination pendant le changement de page', async () => {
    rendreHistorique()
    await screen.findByText('Abaque de la page 1')

    const suivante = screen.getByRole('button', { name: 'Page suivante' })
    suivante.focus()
    await fireEvent.click(suivante)
    await screen.findByText('Abaque de la page 2')

    expect(document.activeElement).toBe(screen.getByRole('button', { name: 'Page suivante' }))
  })

  it('signale la page active', async () => {
    const { container } = rendreHistorique()
    await screen.findByText('Abaque de la page 1')

    const pageActive = container.querySelector('[aria-current="page"]')
    expect(pageActive?.textContent?.trim()).toBe('1')
  })
})
