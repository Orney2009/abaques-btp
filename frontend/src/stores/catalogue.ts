import { defineStore } from 'pinia'
import { ref } from 'vue'
import { api } from '@/services/api'

export interface Categorie {
  id: string
  nom: string
  slug: string
  ordre_affichage: number
}

export interface Abaque {
  id: string
  categorie: string
  categorie_nom: string
  nom: string
  slug: string
  description: string
  type_interaction: 'interpolation' | 'valeur_derivee' | 'optimiseur' | 'consultation'
  reference_normative: string
  slug_calcul: string | null
}

interface RechercheAbaques {
  q?: string
  categorie?: string
}

// Store catalogue (DTS section 6.2 — Categorie/Abaque) — catégories et
// résultats de recherche partagés entre Accueil et Liste abaques.
export const useCatalogueStore = defineStore('catalogue', () => {
  const categories = ref<Categorie[]>([])
  const abaques = ref<Abaque[]>([])
  const chargementCategories = ref(false)
  const chargementAbaques = ref(false)
  const erreur = ref('')

  async function chargerCategories() {
    chargementCategories.value = true
    try {
      const { data } = await api.get<Categorie[]>('/categories/')
      categories.value = data
    } finally {
      chargementCategories.value = false
    }
  }

  async function rechercherAbaques(params: RechercheAbaques = {}) {
    chargementAbaques.value = true
    erreur.value = ''
    try {
      const { data } = await api.get<Abaque[]>('/abaques/', { params })
      abaques.value = data
    } catch {
      erreur.value = 'Impossible de charger les abaques pour le moment.'
    } finally {
      chargementAbaques.value = false
    }
  }

  return {
    categories,
    abaques,
    chargementCategories,
    chargementAbaques,
    erreur,
    chargerCategories,
    rechercherAbaques,
  }
})
