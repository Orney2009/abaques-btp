import { defineStore } from 'pinia'
import { ref } from 'vue'
import { api } from '@/services/api'

export interface EntreeHistorique {
  id: string
  abaque: { nom: string; slug: string }
  consulte_le: string
}

interface ReponsePaginee {
  count: number
  next: string | null
  previous: string | null
  results: EntreeHistorique[]
}

// Store historique (DTS section 6.2 — /historique/, seule ressource paginée).
export const useHistoriqueStore = defineStore('historique', () => {
  const entrees = ref<EntreeHistorique[]>([])
  const page = ref(1)
  const aUnePagePrecedente = ref(false)
  const aUnePageSuivante = ref(false)
  const chargement = ref(false)
  const erreur = ref('')

  // La pagination reste cliquable pendant un chargement : seule la réponse de
  // la dernière page demandée doit s'afficher, quel que soit l'ordre d'arrivée.
  let derniereDemande = 0

  async function charger(numeroPage = 1) {
    const demande = ++derniereDemande
    chargement.value = true
    erreur.value = ''
    try {
      const { data } = await api.get<ReponsePaginee>('/historique/', { params: { page: numeroPage } })
      if (demande !== derniereDemande) return
      entrees.value = data.results
      page.value = numeroPage
      aUnePagePrecedente.value = data.previous !== null
      aUnePageSuivante.value = data.next !== null
    } catch {
      if (demande === derniereDemande) erreur.value = "Impossible de charger l'historique pour le moment."
    } finally {
      if (demande === derniereDemande) chargement.value = false
    }
  }

  async function supprimer(id: string) {
    await api.delete(`/historique/${id}/`)
    entrees.value = entrees.value.filter((entree) => entree.id !== id)
  }

  return { entrees, page, aUnePagePrecedente, aUnePageSuivante, chargement, erreur, charger, supprimer }
})
