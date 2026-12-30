import { defineStore } from 'pinia'
import { ref } from 'vue'
import { isAxiosError } from 'axios'
import { api } from '@/services/api'
import { messagesErreurApi } from '@/services/erreurs'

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
    } catch (e) {
      // Le message DRF du 429 donne un délai en secondes (jusqu'à 3600,
      // quota horaire AB-003), peu lisible pour l'utilisateur.
      erreur.value =
        isAxiosError(e) && e.response?.status === 429
          ? 'Trop de signalements envoyés depuis cet appareil. Réessayez un peu plus tard.'
          : messagesErreurApi(e, "Impossible d'envoyer le signalement pour le moment.").join(' ')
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
