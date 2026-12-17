export interface Grandeur {
  libelle: string
  valeur: number | string
  unite?: string
}

export interface ResultatACopier {
  abaque: string
  norme?: string
  parametres: Grandeur[]
  resultats: Grandeur[]
}

/** Résumé en texte brut d'un calcul, prêt à coller dans une note de calcul. */
export function texteResultat({ abaque, norme, parametres, resultats }: ResultatACopier): string {
  const ligne = ({ libelle, valeur, unite }: Grandeur) => `- ${libelle} : ${valeur}${unite ? ` ${unite}` : ''}`
  const entete = [abaque, norme].filter(Boolean).join(' — ')
  return [
    ...(entete ? [entete, ''] : []),
    'Paramètres',
    ...parametres.map(ligne),
    '',
    'Résultats',
    ...resultats.map(ligne),
  ].join('\n')
}
