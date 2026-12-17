import { describe, expect, it } from 'vitest'
import { texteResultat } from '../texteResultat'

describe('texteResultat', () => {
  it("commence directement par les paramètres quand l'abaque est inconnu", () => {
    const texte = texteResultat({
      abaque: '',
      parametres: [{ libelle: 'Classe de résistance', valeur: 'C30/37' }],
      resultats: [{ libelle: 'fck_mpa', valeur: 30 }],
    })

    expect(texte).toBe(['Paramètres', '- Classe de résistance : C30/37', '', 'Résultats', '- fck_mpa : 30'].join('\n'))
  })
})
