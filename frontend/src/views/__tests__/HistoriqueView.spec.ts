// @vitest-environment jsdom
import { createPinia } from 'pinia'
import { createMemoryHistory, createRouter } from 'vue-router'
import { cleanup, fireEvent, render, screen, within } from '@testing-library/vue'
import { afterEach, beforeEach, describe, expect, it } from 'vitest'
import { simulerApi } from '@/services/__tests__/simulerApi'
import HistoriqueView from '../HistoriqueView.vue'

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

// Le numéro visible et le mot « Page », réservé aux lecteurs d'écran, sont
// dans deux nœuds : on compare le texte complet de l'élément.
function pageAnnoncee(texte: string) {
  const pagination = screen.getByRole('navigation', { name: "Pagination de l'historique" })
  return within(pagination).getByText((_, element) => element !== pagination && element?.textContent === texte)
}

describe('HistoriqueView', () => {
  beforeEach(() => {
    localStorage.clear()
    simulerApi((config) => pageHistorique(Number(config.params?.page ?? 1)))
  })

  afterEach(cleanup)

  it('navigue entre les pages avec des boutons nommés', async () => {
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

  it('annonce la page active avec son contexte', async () => {
    rendreHistorique()
    await screen.findByText('Abaque de la page 1')

    expect(pageAnnoncee('Page 1').getAttribute('aria-current')).toBe('page')

    await fireEvent.click(screen.getByRole('button', { name: 'Page suivante' }))
    await screen.findByText('Abaque de la page 2')

    expect(pageAnnoncee('Page 2').getAttribute('aria-current')).toBe('page')
  })

  it('ignore la réponse d’une page quittée avant son arrivée', async () => {
    let livrerPage3 = () => {}
    simulerApi((config) => {
      const numero = Number(config.params?.page ?? 1)
      if (numero !== 3) return pageHistorique(numero)
      return new Promise((resoudre) => {
        livrerPage3 = () => resoudre(pageHistorique(3))
      })
    })
    rendreHistorique()
    await screen.findByText('Abaque de la page 1')
    await fireEvent.click(screen.getByRole('button', { name: 'Page suivante' }))
    await screen.findByText('Abaque de la page 2')

    await fireEvent.click(screen.getByRole('button', { name: 'Page suivante' }))
    await fireEvent.click(screen.getByRole('button', { name: 'Page précédente' }))
    await screen.findByText('Abaque de la page 1')
    livrerPage3()
    await new Promise((resoudre) => setTimeout(resoudre))

    expect(screen.getByText('Abaque de la page 1')).toBeTruthy()
    expect(pageAnnoncee('Page 1').getAttribute('aria-current')).toBe('page')
  })
})
