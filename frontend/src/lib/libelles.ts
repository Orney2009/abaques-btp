import type { Grandeur } from './texteResultat'

interface DefinitionGrandeur {
  libelle: string
  unite?: string
}

// Clés de AbaqueDonnee.valeurs telles que seedées par les migrations de
// backend/calcul : une clé ajoutée côté admin sans entrée ici reste affichée brute.
const GRANDEURS: Record<string, DefinitionGrandeur> = {
  famille: { libelle: 'Famille' },
  h_mm: { libelle: 'h', unite: 'mm' },
  b_mm: { libelle: 'b', unite: 'mm' },
  tw_mm: { libelle: 'tw', unite: 'mm' },
  tf_mm: { libelle: 'tf', unite: 'mm' },
  A_cm2: { libelle: 'A', unite: 'cm²' },
  G_kg_m: { libelle: 'G', unite: 'kg/m' },

  fck_mpa: { libelle: 'fck', unite: 'MPa' },
  fcm_mpa: { libelle: 'fcm', unite: 'MPa' },
  // EC2 Table 3.1 donne deux fractiles ; la colonne seedée est le fractile 5 %.
  fctk_mpa: { libelle: 'fctk,0.05', unite: 'MPa' },
  fctm_mpa: { libelle: 'fctm', unite: 'MPa' },
  Ecm_gpa: { libelle: 'Ecm', unite: 'GPa' },

  essence: { libelle: 'Essence' },
  fm_k_mpa: { libelle: 'fm,k', unite: 'MPa' },
  ft0_k_mpa: { libelle: 'ft,0,k', unite: 'MPa' },
  fc0_k_mpa: { libelle: 'fc,0,k', unite: 'MPa' },
  E0_mean_gpa: { libelle: 'E0,mean', unite: 'GPa' },
  rho_k_kg_m3: { libelle: 'ρk', unite: 'kg/m³' },
}

const VALEURS: Record<string, Record<string, string>> = {
  essence: { resineux: 'Résineux', feuillu: 'Feuillu' },
}

/** En-tête de colonne d'une clé de `valeurs`, unité entre parenthèses (« fck (MPa) »). */
export function libelleColonne(cle: string): string {
  const definition = GRANDEURS[cle]
  if (!definition) return cle
  return definition.unite ? `${definition.libelle} (${definition.unite})` : definition.libelle
}

/** Valeur telle qu'affichée : les codes connus (« resineux ») sont traduits, le reste est rendu tel quel. */
export function libelleValeur(cle: string, valeur: unknown): string {
  // `valeurs` est en structure libre (DTS § 5.2) : une valeur imbriquée saisie en admin donnerait « [object Object] ».
  const texte = typeof valeur === 'object' && valeur !== null ? JSON.stringify(valeur) : String(valeur ?? '')
  return VALEURS[cle]?.[texte] ?? texte
}

/** Grandeur prête pour le texte copié, l'unité placée après la valeur (« fck : 30 MPa »). */
export function versGrandeur(cle: string, valeur: unknown): Grandeur {
  const definition = GRANDEURS[cle]
  return { libelle: definition?.libelle ?? cle, valeur: libelleValeur(cle, valeur), unite: definition?.unite }
}
