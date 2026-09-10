import { defineStore } from 'pinia'
import { ref } from 'vue'
import { api } from '@/services/api'

// Store signalements (DTS section 6.2, US-09) — signaler un abaque manquant.
export const useSignalementsStore = defineStore('signalements', () => {
  const envoi = ref(false)
  const envoye = ref(false)
  const erreur = ref('')

  async function envoyer(message: string) {
    envoi.value = true
    erreur.value = ''
    try {
      await api.post('/signalements/', { message })
      envoye.value = true
    } catch {
      erreur.value = "Impossible d'envoyer le signalement pour le moment."
    } finally {
      envoi.value = false
    }
  }

  function reinitialiser() {
    envoye.value = false
    erreur.value = ''
  }

  return { envoi, envoye, erreur, envoyer, reinitialiser }
})
