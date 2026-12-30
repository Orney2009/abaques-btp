import { defineStore } from 'pinia'
import { ref } from 'vue'
import { api } from '@/services/api'
import { messageErreurApi } from '@/services/erreurs'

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
  const abaqueCourant = ref<Abaque | null>(null)
  const chargementCategories = ref(false)
  const chargementAbaques = ref(false)
  const chargementAbaqueCourant = ref(false)
  const erreurCategories = ref('')
  const erreur = ref('')
  const erreurAbaqueCourant = ref('')

  async function chargerCategories() {
    chargementCategories.value = true
    erreurCategories.value = ''
    try {
      const { data } = await api.get<Categorie[]>('/categories/')
      categories.value = data
    } catch (e) {
      erreurCategories.value = messageErreurApi(e, 'Impossible de charger les catégories pour le moment.')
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

  async function recupererAbaque(slug: string) {
    chargementAbaqueCourant.value = true
    erreurAbaqueCourant.value = ''
    abaqueCourant.value = null
    try {
      const { data } = await api.get<Abaque>(`/abaques/${slug}/`)
      abaqueCourant.value = data
    } catch {
      erreurAbaqueCourant.value = "Cet abaque n'existe pas ou n'est plus disponible."
    } finally {
      chargementAbaqueCourant.value = false
    }
  }

  return {
    categories,
    abaques,
    abaqueCourant,
    chargementCategories,
    chargementAbaques,
    chargementAbaqueCourant,
    erreurCategories,
    erreur,
    erreurAbaqueCourant,
    chargerCategories,
    rechercherAbaques,
    recupererAbaque,
  }
})
