// @vitest-environment jsdom
import { afterEach, describe, expect, it, vi } from 'vitest'
import { createPinia } from 'pinia'
import { cleanup, fireEvent, render, screen } from '@testing-library/vue'
import { api } from '@/services/api'
import FlambementEc3Calcul from '../FlambementEc3Calcul.vue'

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

function reponseCalcul(lambdaBarre: number, courbe: string, chi: number) {
  return {
    data: {
      parametres: { lambda_barre: lambdaBarre, courbe },
      resultat: { chi, alpha: 0.34 },
      courbe: [
        { lambda_barre: 0.2, chi: 1 },
        { lambda_barre: 2, chi: 0.2 },
      ],
    },
  }
}

function afficher() {
  return render(FlambementEc3Calcul, {
    props: { slug: 'flambement-ec3' },
    global: { plugins: [createPinia()] },
  })
}

async function calculer(lambdaBarre: string) {
  await fireEvent.update(screen.getByLabelText('Élancement réduit λ̄'), lambdaBarre)
  await fireEvent.click(screen.getByRole('button', { name: 'Calculer' }))
}

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
})

describe('FlambementEc3Calcul', () => {
  it('garde le repère sur le point calculé quand λ̄ est modifié sans recalcul', async () => {
    vi.spyOn(api, 'post').mockResolvedValue(reponseCalcul(1.2, 'b', 0.478))
    afficher()
    await calculer('1.2')

    await fireEvent.update(screen.getByLabelText('Élancement réduit λ̄'), '0.5')

    const repere = graphique().options.plugins.annotation.annotations.point
    expect(repere.xValue).toBe(1.2)
    expect(repere.yValue).toBe(0.478)
    expect(screen.getByText(/pour λ̄ = 1.2 et la courbe b/)).toBeTruthy()
  })

  it("ne propose le choix de courbe qu'une fois, sous forme de boutons", async () => {
    afficher()

    for (const courbe of ['a0', 'a', 'b', 'c', 'd']) {
      expect(screen.getAllByText(courbe)).toHaveLength(1)
      expect(screen.getByRole('button', { name: courbe })).toBeTruthy()
    }
  })
  it('laisse la hauteur du graphique au conteneur plutôt qu\'au ratio largeur/hauteur', async () => {
    vi.spyOn(api, 'post').mockResolvedValue(reponseCalcul(1.2, 'b', 0.478))
    afficher()
    await calculer('1.2')

    expect(graphique().options).toMatchObject({ responsive: true, maintainAspectRatio: false })
  })
})
