// @vitest-environment jsdom
import { afterEach, describe, expect, it, vi } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'
import { cleanup, fireEvent, render, screen } from '@testing-library/vue'
import { AxiosError } from 'axios'
import { api } from '@/services/api'
import { useCatalogueStore, type Abaque } from '@/stores/catalogue'
import { remplacerPressePapiers, restaurerPressePapiers } from './outils'
import AbaqueValeurDerivee from '../AbaqueValeurDerivee.vue'

const DONNEES = [
  { id: '1', cle: 'C25/30', ordre: 0, valeurs: { fck_mpa: 25, fctk_mpa: 1.8, Ecm_gpa: 31 } },
  { id: '2', cle: 'C30/37', ordre: 1, valeurs: { fck_mpa: 30, fctk_mpa: 2, Ecm_gpa: 33 } },
]

function afficher() {
  const pinia = createPinia()
  setActivePinia(pinia)
  useCatalogueStore().abaqueCourant = {
    nom: 'Classes de béton EC2',
    reference_normative: 'NF EN 1992-1-1 Table 3.1',
  } as Abaque
  return render(AbaqueValeurDerivee, {
    props: { slug: 'classes-beton-ec2', donnees: DONNEES },
    global: { plugins: [pinia] },
  })
}

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
  restaurerPressePapiers()
})

describe('AbaqueValeurDerivee', () => {
  it('copie un résumé lisible de la classe choisie', async () => {
    const writeText = remplacerPressePapiers()
    vi.spyOn(api, 'post').mockResolvedValue({
      data: { parametres: { cle: 'C30/37' }, resultat: { fck_mpa: 30, fctk_mpa: 2, Ecm_gpa: 33 }, courbe: null },
    })
    afficher()
    await fireEvent.update(screen.getByLabelText('Classe de résistance'), 'C30/37')
    await fireEvent.click(screen.getByRole('button', { name: 'Calculer' }))

    await fireEvent.click(await screen.findByRole('button', { name: 'Copier le résultat' }))

    expect(writeText).toHaveBeenCalledWith(
      [
        'Classes de béton EC2 — NF EN 1992-1-1 Table 3.1',
        '',
        'Paramètres',
        '- Classe de résistance : C30/37',
        '',
        'Résultats',
        '- fck : 30 MPa',
        '- fctk,0.05 : 2 MPa',
        '- Ecm : 33 GPa',
      ].join('\n'),
    )
  })
  it('affiche les en-têtes de la table avec leur unité, sans clé technique', () => {
    afficher()

    const entetes = screen.getAllByRole('columnheader').map((th) => th.textContent?.trim())
    expect(entetes).toEqual(['Classe', 'fck (MPa)', 'fctk,0.05 (MPa)', 'Ecm (GPa)'])
  })

  it('nomme les valeurs du résultat avec leur unité', async () => {
    vi.spyOn(api, 'post').mockResolvedValue({
      data: { parametres: { cle: 'C30/37' }, resultat: { fck_mpa: 30, fctk_mpa: 2, Ecm_gpa: 33 }, courbe: null },
    })
    afficher()
    await fireEvent.update(screen.getByLabelText('Classe de résistance'), 'C30/37')
    await fireEvent.click(screen.getByRole('button', { name: 'Calculer' }))

    expect(await screen.findByText('fctk,0.05 (MPa)', { selector: '.result-card__tile-label' })).toBeTruthy()
    expect(screen.queryByText('fck_mpa')).toBeNull()
  })

  it("demande une classe en français, sans appeler l'API, quand aucune n'est choisie", async () => {
    const post = vi.spyOn(api, 'post')
    afficher()

    await fireEvent.click(screen.getByRole('button', { name: 'Calculer' }))

    const champ = screen.getByLabelText('Classe de résistance')
    expect(screen.getByRole('alert').textContent).toBe('Choisis une classe de résistance.')
    expect(champ.getAttribute('aria-invalid')).toBe('true')
    expect(document.activeElement).toBe(champ)
    expect(post).not.toHaveBeenCalled()
  })

  it('retire le message dès qu\'une classe est choisie', async () => {
    afficher()
    await fireEvent.click(screen.getByRole('button', { name: 'Calculer' }))

    await fireEvent.update(screen.getByLabelText('Classe de résistance'), 'C25/30')

    expect(screen.queryByText('Choisis une classe de résistance.')).toBeNull()
  })

  it("n'affiche que le message du champ quand une erreur de l'API précédait", async () => {
    vi.spyOn(api, 'post').mockRejectedValueOnce(new AxiosError('Bad Request', '400', undefined, null, { status: 400, data: { error: { code: 'validation', message: 'Refusé par l\'API.', details: {} } } } as never))
    afficher()
    await fireEvent.update(screen.getByLabelText('Classe de résistance'), 'C30/37')
    await fireEvent.click(screen.getByRole('button', { name: 'Calculer' }))
    expect((await screen.findByRole('alert')).textContent).toBe("Refusé par l'API.")

    await fireEvent.update(screen.getByLabelText('Classe de résistance'), '')
    await fireEvent.click(screen.getByRole('button', { name: 'Calculer' }))

    expect(screen.getAllByRole('alert').map((a) => a.textContent)).toEqual(['Choisis une classe de résistance.'])
  })
})
