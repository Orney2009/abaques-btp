import { defineStore } from 'pinia'
import { ref } from 'vue'
import { api } from '@/services/api'
import { messageErreurApi } from '@/services/erreurs'

export interface AbaqueDonnee {
  id: string
  cle: string
  valeurs: Record<string, number | string>
  ordre: number
}

export interface ResultatCalcul {
  parametres: Record<string, number | string>
  resultat: Record<string, number | string> | null
  courbe: Array<Record<string, number>> | null
}

// Store calcul (DTS section 6.2 — donnees/calculer) — données de référence
// et résultat de calcul pour l'abaque actuellement affiché.
export const useCalculStore = defineStore('calcul', () => {
  const donnees = ref<AbaqueDonnee[]>([])
  const chargementDonnees = ref(false)
  const resultat = ref<ResultatCalcul | null>(null)
  const chargementCalcul = ref(false)
  const erreurCalcul = ref('')

  async function chargerDonnees(slug: string) {
    chargementDonnees.value = true
    try {
      const { data } = await api.get<AbaqueDonnee[]>(`/abaques/${slug}/donnees/`)
      donnees.value = data
    } finally {
      chargementDonnees.value = false
    }
  }

  async function calculer(slug: string, parametres: Record<string, unknown>) {
    chargementCalcul.value = true
    erreurCalcul.value = ''
    resultat.value = null
    try {
      const { data } = await api.post<ResultatCalcul>(`/abaques/${slug}/calculer/`, parametres)
      resultat.value = data
    } catch (erreur) {
      erreurCalcul.value = messageErreurApi(erreur, 'Impossible de calculer le résultat.')
    } finally {
      chargementCalcul.value = false
    }
  }

  function reinitialiser() {
    donnees.value = []
    resultat.value = null
    erreurCalcul.value = ''
  }

  return {
    donnees,
    chargementDonnees,
    resultat,
    chargementCalcul,
    erreurCalcul,
    chargerDonnees,
    calculer,
    reinitialiser,
  }
})
