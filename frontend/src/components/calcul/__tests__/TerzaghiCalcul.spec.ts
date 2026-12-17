// @vitest-environment jsdom
import { afterEach, describe, expect, it, vi } from 'vitest'
import { createPinia } from 'pinia'
import { cleanup, fireEvent, render, screen } from '@testing-library/vue'
import { api } from '@/services/api'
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
  return render(TerzaghiCalcul, {
    props: { slug: 'terzaghi' },
    global: { plugins: [createPinia()] },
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
})
