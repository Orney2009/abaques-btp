<script setup lang="ts">
import { ref } from 'vue'
import { useSignalementsStore } from '@/stores/signalements'

const signalements = useSignalementsStore()
const ouvert = ref(false)
const message = ref('')

async function soumettre() {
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
  <section>
    <button v-if="!ouvert" type="button" @click="ouvert = true">Vous ne trouvez pas votre abaque ?</button>

    <template v-else>
      <p v-if="signalements.envoye">
        Merci, votre signalement a été transmis.
        <button type="button" @click="reouvrir">Signaler autre chose</button>
      </p>
      <form v-else @submit.prevent="soumettre">
        <label for="signalement-message">Quel abaque manque-t-il ?</label>
        <textarea id="signalement-message" v-model="message" required rows="3"></textarea>
        <p v-if="signalements.erreur" role="alert">{{ signalements.erreur }}</p>
        <button type="submit" :disabled="signalements.envoi">Envoyer</button>
      </form>
    </template>
  </section>
</template>
