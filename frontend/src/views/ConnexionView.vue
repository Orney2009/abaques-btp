<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()

const email = ref('')
const password = ref('')
const erreur = ref('')
const enCours = ref(false)

async function soumettre() {
  erreur.value = ''
  enCours.value = true
  try {
    await auth.connexion(email.value, password.value)
    router.push('/')
  } catch {
    erreur.value = 'Email ou mot de passe incorrect.'
  } finally {
    enCours.value = false
  }
}
</script>

<template>
  <main>
    <h1>Connexion</h1>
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
          autocomplete="current-password"
          required
        />
      </p>
      <p v-if="erreur" role="alert">{{ erreur }}</p>
      <button type="submit" :disabled="enCours">Se connecter</button>
    </form>
  </main>
</template>
