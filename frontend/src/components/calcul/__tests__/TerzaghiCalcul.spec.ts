// @vitest-environment jsdom
import { afterEach, describe, expect, it, vi } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'
import { cleanup, fireEvent, render, screen } from '@testing-library/vue'
import { api } from '@/services/api'
import { useCatalogueStore, type Abaque } from '@/stores/catalogue'
import TerzaghiCalcul from '../TerzaghiCalcul.vue'

// Chart.js ne peut pas dessiner dans jsdom (pas de contexte canvas) : le
// graphique est remplacé par un relevé des props qu'il reçoit.
vi.mock('@/lib/chartjs', async () => {
  const { defineComponent, h } = await import('vue')
  return {
    Line: defineComponent({
      props: { data: Object, options: Object },
      setup: (props) => () => h('pre', { 'data-testid': 'graphique' }, JSON.stringify(props)),
    }),
  }
})

function graphique() {
  return JSON.parse(screen.getByTestId('graphique').textContent ?? '{}')
}

const REPONSE_PHI_30 = {
  data: {
    parametres: { phi: 30 },
    resultat: { nq: 18.4, nc: 30.14, n_gamma: 15.67 },
    courbe: [
      { phi: 0, nq: 1, nc: 5.14, n_gamma: 0 },
      { phi: 45, nq: 134.87, nc: 133.87, n_gamma: 200 },
    ],
  },
}

function afficher() {
  const pinia = createPinia()
  setActivePinia(pinia)
  useCatalogueStore().abaqueCourant = { nom: 'Capacité portante Terzaghi', reference_normative: 'Terzaghi (1943)' } as Abaque
  return render(TerzaghiCalcul, {
    props: { slug: 'terzaghi' },
    global: { plugins: [pinia] },
  })
}

async function calculer(phi: string) {
  await fireEvent.update(screen.getByLabelText("Angle de frottement interne φ' (degrés)"), phi)
  await fireEvent.click(screen.getByRole('button', { name: 'Calculer' }))
}

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
})

describe('TerzaghiCalcul', () => {
  it("garde les repères sur l'angle calculé quand φ' est modifié sans recalcul", async () => {
    vi.spyOn(api, 'post').mockResolvedValue(REPONSE_PHI_30)
    afficher()
    await calculer('30')

    await fireEvent.update(screen.getByLabelText("Angle de frottement interne φ' (degrés)"), '10')

    const reperes = graphique().options.plugins.annotation.annotations
    expect(reperes.nq).toMatchObject({ xValue: 30, yValue: 18.4 })
    expect(reperes.nc).toMatchObject({ xValue: 30, yValue: 30.14 })
    expect(reperes.n_gamma).toMatchObject({ xValue: 30, yValue: 15.67 })
  })
  it('copie un résumé lisible du calcul', async () => {
    const writeText = vi.fn(async () => {})
    Object.defineProperty(navigator, 'clipboard', { value: { writeText }, configurable: true })
    vi.spyOn(api, 'post').mockResolvedValue(REPONSE_PHI_30)
    afficher()
    await calculer('30')

    await fireEvent.click(screen.getByRole('button', { name: 'Copier le résultat' }))

    expect(writeText).toHaveBeenCalledWith(
      [
        'Capacité portante Terzaghi — Terzaghi (1943)',
        '',
        'Paramètres',
        "- Angle de frottement interne φ' : 30 °",
        '',
        'Résultats',
        '- Nq : 18.40',
        '- Nc : 30.14',
        '- Nγ : 15.67',
      ].join('\n'),
    )
  })
  it("laisse la hauteur du graphique au conteneur plutôt qu'au ratio largeur/hauteur", async () => {
    vi.spyOn(api, 'post').mockResolvedValue(REPONSE_PHI_30)
    afficher()
    await calculer('30')

    expect(graphique().options).toMatchObject({ responsive: true, maintainAspectRatio: false })
  })
})
