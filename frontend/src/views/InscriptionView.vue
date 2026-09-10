<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { isAxiosError } from 'axios'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()

const email = ref('')
const password = ref('')
const erreurs = ref<string[]>([])
const enCours = ref(false)

function extraireErreurs(donnees: unknown): string[] {
  if (!donnees || typeof donnees !== 'object') return ['Une erreur est survenue.']
  return Object.values(donnees as Record<string, string[]>).flat()
}

async function soumettre() {
  erreurs.value = []
  enCours.value = true
  try {
    await auth.inscription(email.value, password.value)
    router.push('/')
  } catch (err) {
    erreurs.value = isAxiosError(err) && err.response
      ? extraireErreurs(err.response.data)
      : ['Une erreur est survenue.']
  } finally {
    enCours.value = false
  }
}
</script>

<template>
  <main>
    <h1>Inscription</h1>
    <form @submit.prevent="soumettre">
      <p>
        <label for="email">Email</label>
        <input id="email" v-model="email" type="email" autocomplete="email" required />
      </p>
      <p>
        <label for="password">Mot de passe</label>
        <input
          id="password"
          v-model="password"
          type="password"
          autocomplete="new-password"
          required
        />
      </p>
      <ul v-if="erreurs.length" role="alert">
        <li v-for="(erreur, i) in erreurs" :key="i">{{ erreur }}</li>
      </ul>
      <button type="submit" :disabled="enCours">Créer mon compte</button>
    </form>
  </main>
</template>
