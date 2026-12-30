// @vitest-environment jsdom
import { afterEach, describe, expect, it } from 'vitest'
import { cleanup, fireEvent, render, screen, within } from '@testing-library/vue'
import AbaqueTableau from '../AbaqueTableau.vue'

const PROFILES = [
  {
    id: '1',
    cle: 'IPE 100',
    ordre: 0,
    valeurs: { famille: 'IPE', h_mm: 100, b_mm: 55, tw_mm: 4.1, tf_mm: 5.7, A_cm2: 10.3, G_kg_m: 8.1 },
  },
]

const BOIS = [
  { id: '1', cle: 'C24', ordre: 0, valeurs: { essence: 'resineux', fm_k_mpa: 24, E0_mean_gpa: 11, rho_k_kg_m3: 350 } },
  { id: '2', cle: 'D30', ordre: 1, valeurs: { essence: 'feuillu', fm_k_mpa: 30, E0_mean_gpa: 11, rho_k_kg_m3: 530 } },
]

function entetes() {
  return screen.getAllByRole('columnheader').map((th) => th.textContent?.trim())
}

afterEach(cleanup)

describe('AbaqueTableau', () => {
  it('affiche des en-têtes lisibles avec leur unité pour les profilés acier', () => {
    render(AbaqueTableau, { props: { donnees: PROFILES } })

    expect(entetes()).toEqual(['Désignation', 'Famille', 'h (mm)', 'b (mm)', 'tw (mm)', 'tf (mm)', 'A (cm²)', 'G (kg/m)'])
  })

  it('affiche les en-têtes des classes de bois et le nom des essences en clair', () => {
    render(AbaqueTableau, { props: { donnees: BOIS } })

    expect(entetes()).toEqual(['Désignation', 'Essence', 'fm,k (MPa)', 'E0,mean (GPa)', 'ρk (kg/m³)'])
    expect(screen.getByRole('cell', { name: 'Résineux' })).toBeTruthy()
    expect(screen.queryByRole('cell', { name: 'resineux' })).toBeNull()
  })

  it.each(['résineux', 'resineux', 'RÉSINEUX'])("filtre sans tenir compte des accents ni de la casse (%s)", async (terme) => {
    render(AbaqueTableau, { props: { donnees: BOIS } })

    await fireEvent.update(screen.getByPlaceholderText('Filtrer…'), terme)

    expect(screen.getByRole('cell', { name: 'C24' })).toBeTruthy()
    expect(screen.queryByRole('cell', { name: 'D30' })).toBeNull()
  })

  it("garde la clé technique comme en-tête quand elle n'a pas de libellé connu", () => {
    render(AbaqueTableau, { props: { donnees: [{ id: '1', cle: 'X', ordre: 0, valeurs: { nouvelle_cle: 1 } }] } })

    expect(entetes()).toEqual(['Désignation', 'nouvelle_cle'])
  })

  it('affiche une valeur structurée en JSON plutôt que « [object Object] »', () => {
    const donnees = [{ id: '1', cle: 'X', ordre: 0, valeurs: { plage: { min: 1, max: 2 } as unknown as number } }]
    render(AbaqueTableau, { props: { donnees } })

    expect(screen.getByRole('cell', { name: '{"min":1,"max":2}' })).toBeTruthy()
  })
})

describe('AbaqueTableau : tri des profilés', () => {
  const IPE = [
    { id: 'c', cle: 'IPE 600', ordre: 2, valeurs: { h_mm: 600 } },
    { id: 'a', cle: 'IPE 80', ordre: 0, valeurs: { h_mm: 80 } },
    { id: 'b', cle: 'IPE 100', ordre: 1, valeurs: { h_mm: 100 } },
  ]

  function designations() {
    return screen.getAllByRole('row').slice(1).map((ligne) => within(ligne).getAllByRole('cell')[0]?.textContent)
  }

  it("présente les lignes dans l'ordre de référence de l'abaque", () => {
    // `ordre` diffère ici de l'ordre de réception, de l'ordre alphabétique et de l'ordre naturel des désignations.
    const donnees = [
      { id: 'a', cle: 'IPE 80', ordre: 1, valeurs: { h_mm: 80 } },
      { id: 'b', cle: 'IPE 100', ordre: 2, valeurs: { h_mm: 100 } },
      { id: 'c', cle: 'IPE 600', ordre: 0, valeurs: { h_mm: 600 } },
    ]
    render(AbaqueTableau, { props: { donnees } })

    expect(designations()).toEqual(['IPE 600', 'IPE 80', 'IPE 100'])
  })

  it('trie la désignation dans l’ordre naturel des nombres, dans les deux sens', async () => {
    render(AbaqueTableau, { props: { donnees: [...IPE].reverse().map((p, i) => ({ ...p, ordre: i })) } })

    await fireEvent.click(screen.getByRole('button', { name: 'Désignation' }))
    expect(designations()).toEqual(['IPE 80', 'IPE 100', 'IPE 600'])

    await fireEvent.click(screen.getByRole('button', { name: 'Désignation' }))
    expect(designations()).toEqual(['IPE 600', 'IPE 100', 'IPE 80'])
  })

  it('annonce le sens du tri sur l’en-tête de la colonne triée', async () => {
    render(AbaqueTableau, { props: { donnees: IPE } })
    const sensDesTris = () => screen.getAllByRole('columnheader').map((th) => th.getAttribute('aria-sort'))
    expect(sensDesTris()).toEqual([null, null])

    await fireEvent.click(screen.getByRole('button', { name: 'Désignation' }))
    expect(sensDesTris()).toEqual(['ascending', null])

    await fireEvent.click(screen.getByRole('button', { name: 'Désignation' }))
    expect(sensDesTris()).toEqual(['descending', null])
  })

  it("revient à l'ordre de référence au troisième clic sur une colonne", async () => {
    // `ordre` diffère du tri croissant sur h : un troisième clic qui retrierait en croissant serait détecté.
    const donnees = [
      { id: 'a', cle: 'IPE 80', ordre: 1, valeurs: { h_mm: 80 } },
      { id: 'b', cle: 'IPE 100', ordre: 2, valeurs: { h_mm: 100 } },
      { id: 'c', cle: 'IPE 600', ordre: 0, valeurs: { h_mm: 600 } },
    ]
    render(AbaqueTableau, { props: { donnees } })
    const bouton = screen.getByRole('button', { name: 'h (mm)' })

    await fireEvent.click(bouton)
    await fireEvent.click(bouton)
    await fireEvent.click(bouton)

    expect(designations()).toEqual(['IPE 600', 'IPE 80', 'IPE 100'])
    expect(screen.getAllByRole('columnheader').map((th) => th.getAttribute('aria-sort'))).toEqual([null, null])
  })

  describe('comparaison des valeurs', () => {
    const MESURES = [
      { id: 'a', cle: 'A', ordre: 0, valeurs: { e: '1.5' } },
      { id: 'b', cle: 'B', ordre: 1, valeurs: {} },
      { id: 'c', cle: 'C', ordre: 2, valeurs: { e: '10' } },
      { id: 'd', cle: 'D', ordre: 3, valeurs: { e: '1.25' } },
    ]

    async function trierSurE(clics: number) {
      render(AbaqueTableau, { props: { donnees: MESURES } })
      for (let i = 0; i < clics; i++) await fireEvent.click(screen.getByRole('button', { name: 'e' }))
    }

    it('compare par valeur les nombres reçus en texte et place les cellules vides en dernier', async () => {
      await trierSurE(1)
      expect(designations()).toEqual(['D', 'A', 'C', 'B'])
    })

    it('garde les cellules vides en dernier en tri décroissant', async () => {
      await trierSurE(2)
      expect(designations()).toEqual(['C', 'A', 'D', 'B'])
    })

    // « 1.10 x » se range entre « 1.5 » et « 1.25 » pour le collator : sans règle commune, la comparaison
    // bouclerait et le résultat dépendrait de l'ordre de réception.
    const MIXTE = [
      { id: 'a', cle: 'A', valeurs: { e: '1.10 x' } },
      { id: 'b', cle: 'B', valeurs: { e: '1.5' } },
      { id: 'c', cle: 'C', valeurs: { e: '1.25' } },
    ]
    const PERMUTATIONS = [[0, 1, 2], [0, 2, 1], [1, 0, 2], [1, 2, 0], [2, 0, 1], [2, 1, 0]]

    it.each(PERMUTATIONS)(
      'place les nombres avant le texte dans une colonne qui mélange les deux (réception %i, %i, %i)',
      async (...indices) => {
        const donnees = indices.map((i, ordre) => ({ ...MIXTE[i]!, ordre }))
        render(AbaqueTableau, { props: { donnees } })

        await fireEvent.click(screen.getByRole('button', { name: 'e' }))

        expect(designations()).toEqual(['C', 'B', 'A'])
      },
    )

    it('garde le texte après les nombres en tri décroissant, comme les cellules vides', async () => {
      const donnees = MIXTE.map((d, ordre) => ({ ...d, ordre }))
      render(AbaqueTableau, { props: { donnees } })

      await fireEvent.click(screen.getByRole('button', { name: 'e' }))
      await fireEvent.click(screen.getByRole('button', { name: 'e' }))

      expect(designations()).toEqual(['B', 'C', 'A'])
    })

    it('ordonne les valeurs structurées selon leur texte affiché', async () => {
      const donnees = [
        { id: 'a', cle: 'A', ordre: 0, valeurs: { plage: { min: 2 } as unknown as number } },
        { id: 'b', cle: 'B', ordre: 1, valeurs: { plage: { min: 1 } as unknown as number } },
      ]
      render(AbaqueTableau, { props: { donnees } })

      await fireEvent.click(screen.getByRole('button', { name: 'plage' }))

      expect(designations()).toEqual(['B', 'A'])
    })
  })
})
