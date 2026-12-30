// @vitest-environment jsdom
import { afterEach, describe, expect, it, vi } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'
import { cleanup, fireEvent, render, screen } from '@testing-library/vue'
import { AxiosError } from 'axios'
import { api } from '@/services/api'
import { useCatalogueStore, type Abaque } from '@/stores/catalogue'
import { graphique, remplacerPressePapiers, restaurerPressePapiers } from './outils'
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
  const pinia = createPinia()
  setActivePinia(pinia)
  useCatalogueStore().abaqueCourant = {
    nom: 'Flambement EC3',
    reference_normative: 'NF EN 1993-1-1 §6.3.1',
  } as Abaque
  return render(FlambementEc3Calcul, {
    props: { slug: 'flambement-ec3' },
    global: { plugins: [pinia] },
  })
}

async function calculer(lambdaBarre: string) {
  await fireEvent.update(screen.getByLabelText('Élancement réduit λ̄'), lambdaBarre)
  await fireEvent.click(screen.getByRole('button', { name: 'Calculer' }))
}

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
  restaurerPressePapiers()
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

  // Sur mobile le formulaire passe sous le graphique : la note ne peut pas situer le champ.
  it("désigne le champ λ̄ dans la note du graphique sans dépendre de sa position à l'écran", () => {
    afficher()

    const note = screen.getByText(/repère orange/).textContent ?? ''
    expect(note).toContain('λ̄')
    expect(note).not.toMatch(/ci-contre|ci-dessus|ci-dessous|à droite|à gauche/)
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
  it('copie un résumé lisible du calcul : abaque, norme, paramètres et résultats', async () => {
    const writeText = remplacerPressePapiers()
    vi.spyOn(api, 'post').mockResolvedValue(reponseCalcul(1.2, 'b', 0.47823))
    afficher()
    await calculer('1.2')

    await fireEvent.click(screen.getByRole('button', { name: 'Copier le résultat' }))

    expect(writeText).toHaveBeenCalledWith(
      [
        'Flambement EC3 — NF EN 1993-1-1 §6.3.1',
        '',
        'Paramètres',
        '- Élancement réduit λ̄ : 1.2',
        '- Courbe de flambement : b',
        '',
        'Résultats',
        '- χ (coefficient de réduction) : 0.478',
        "- α (facteur d'imperfection) : 0.34",
      ].join('\n'),
    )
    expect(await screen.findByRole('button', { name: 'Copié !' })).toBeTruthy()
    expect(screen.getByRole('status').textContent).toBe('Résultat copié dans le presse-papiers.')
  })

  it('signale une copie refusée par le navigateur', async () => {
    remplacerPressePapiers(async () => {
      throw new DOMException('Refusé', 'NotAllowedError')
    })
    vi.spyOn(api, 'post').mockResolvedValue(reponseCalcul(1.2, 'b', 0.478))
    afficher()
    await calculer('1.2')

    await fireEvent.click(screen.getByRole('button', { name: 'Copier le résultat' }))

    expect((await screen.findByRole('alert')).textContent).toContain('Copie impossible')
  })

  it("demande λ̄ en français, sans appeler l'API, quand le champ est vide", async () => {
    const post = vi.spyOn(api, 'post')
    afficher()

    await fireEvent.click(screen.getByRole('button', { name: 'Calculer' }))

    const champ = screen.getByLabelText('Élancement réduit λ̄')
    expect(screen.getByRole('alert').textContent).toBe("Renseigne l'élancement réduit λ̄.")
    expect(champ.getAttribute('aria-invalid')).toBe('true')
    expect(document.activeElement).toBe(champ)
    expect(post).not.toHaveBeenCalled()
  })

  it.each(['0', '-0.5'])("refuse en français un λ̄ qui n'est pas strictement positif (%s)", async (valeur) => {
    const post = vi.spyOn(api, 'post')
    afficher()

    await calculer(valeur)

    expect(screen.getByRole('alert').textContent).toBe('λ̄ doit être strictement positif.')
    expect(post).not.toHaveBeenCalled()
  })

  it("retire le message dès qu'un élancement est saisi", async () => {
    afficher()
    await fireEvent.click(screen.getByRole('button', { name: 'Calculer' }))

    await fireEvent.update(screen.getByLabelText('Élancement réduit λ̄'), '1.2')

    expect(screen.queryByRole('alert')).toBeNull()
  })

  it("n'affiche que le message du champ quand une erreur de l'API précédait", async () => {
    vi.spyOn(api, 'post').mockRejectedValueOnce(new AxiosError('Bad Request', '400', undefined, null, { status: 400, data: { error: { code: 'validation', message: 'Refusé par l\'API.', details: {} } } } as never))
    afficher()
    await calculer('1.2')
    expect((await screen.findByRole('alert')).textContent).toBe("Refusé par l'API.")

    await calculer('')

    expect(screen.getAllByRole('alert').map((a) => a.textContent)).toEqual(["Renseigne l'élancement réduit λ̄."])
  })
})
