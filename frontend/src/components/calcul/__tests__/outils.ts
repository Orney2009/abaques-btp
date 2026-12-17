import { vi } from 'vitest'
import { screen } from '@testing-library/vue'

/** Props reçues par le graphique, relevées par le remplaçant de Chart.js déclaré dans chaque spec. */
export function graphique() {
  return JSON.parse(screen.getByTestId('graphique').textContent ?? '{}')
}

/** Installe un faux navigator.clipboard ; à défaire par restaurerPressePapiers() dans afterEach. */
export function remplacerPressePapiers(writeText: (texte: string) => Promise<void> = async () => {}) {
  const espion = vi.fn(writeText)
  Object.defineProperty(navigator, 'clipboard', { value: { writeText: espion }, configurable: true })
  return espion
}

// jsdom n'a pas de navigator.clipboard : supprimer la propriété propre
// suffit à revenir à l'état d'origine.
export function restaurerPressePapiers() {
  Reflect.deleteProperty(navigator, 'clipboard')
}
