<script setup lang="ts">
import { ref } from 'vue'
import { useSignalementsStore } from '@/stores/signalements'
import { useErreurChamp } from '@/composables/useErreurChamp'

const signalements = useSignalementsStore()
const ouvert = ref(false)
const message = ref('')
const { erreur: erreurMessage, signaler: signalerMessage } = useErreurChamp(message, 'champMessage')

async function soumettre() {
  // Un message fait d'espaces passerait `required` mais n'apprend rien à l'admin.
  if (!message.value.trim()) {
    // L'erreur de l'API vient de la saisie précédente : la laisser contredirait le message du champ.
    signalements.erreur = ''
    signalerMessage("Décris l'abaque qui manque.")
    return
  }
  await signalements.envoyer(message.value)
  if (signalements.envoye) {
    message.value = ''
  }
}

function reouvrir() {
  signalements.reinitialiser()
  ouvert.value = true
}
</script>

<template>
  <section class="signalement">
    <button v-if="!ouvert" type="button" class="btn-link signalement__toggle" @click="ouvert = true">
      Vous ne trouvez pas votre abaque ?
    </button>

    <div v-else class="card signalement__card">
      <template v-if="signalements.envoye">
        <p>Merci, votre signalement a été transmis.</p>
        <button type="button" class="btn-link" @click="reouvrir">Signaler autre chose</button>
      </template>
      <form v-else class="signalement__form" novalidate @submit.prevent="soumettre">
        <div class="field">
          <label class="field-label" for="signalement-message">Quel abaque manque-t-il ?</label>
          <!-- maxlength = LONGUEUR_MAX_MESSAGE du serializer backend (AB-003) : à changer ensemble. -->
          <textarea
            id="signalement-message"
            ref="champMessage"
            v-model="message"
            class="input"
            required
            :aria-invalid="erreurMessage ? 'true' : undefined"
            :aria-describedby="erreurMessage ? 'signalement-erreur' : undefined"
            maxlength="2000"
            rows="3"
            placeholder="Décris l'abaque, sa norme, ou d'où tu le connais…"
          ></textarea>
          <p v-if="erreurMessage" id="signalement-erreur" role="alert" class="field-error">{{ erreurMessage }}</p>
        </div>
        <p v-if="signalements.erreur" role="alert" class="alert">{{ signalements.erreur }}</p>
        <button type="submit" class="btn btn-primary" :disabled="signalements.envoi">Envoyer</button>
      </form>
    </div>
  </section>
</template>

<style scoped>
.signalement {
  margin-top: 18px;
}

.signalement__toggle {
  font-size: 13.5px;
}

.signalement__card {
  max-width: 480px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.signalement__form {
  display: flex;
  flex-direction: column;
  gap: 14px;
}
</style>
