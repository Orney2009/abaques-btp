<script setup lang="ts">
import { ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import { isAxiosError } from 'axios'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()

const email = ref('')
const password = ref('')
const confirmation = ref('')
const erreurs = ref<string[]>([])
const enCours = ref(false)

function extraireErreurs(donnees: unknown): string[] {
  if (!donnees || typeof donnees !== 'object') return ['Une erreur est survenue.']
  return Object.values(donnees as Record<string, string[]>).flat()
}

async function soumettre() {
  erreurs.value = []
  if (password.value !== confirmation.value) {
    erreurs.value = ['Les mots de passe ne correspondent pas.']
    return
  }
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
  <main class="auth-page">
    <div class="auth-card">
      <div class="auth-card__intro">
        <h1 class="auth-card__title">Créer un compte</h1>
        <p class="auth-card__subtitle">Optionnel — sert uniquement à retrouver ton historique de consultation.</p>
      </div>

      <form class="auth-card__form" @submit.prevent="soumettre">
        <div class="field">
          <label class="field-label" for="email">Email</label>
          <input
            id="email"
            v-model="email"
            class="input"
            type="email"
            autocomplete="email"
            placeholder="toi@exemple.com"
            required
          />
        </div>
        <div class="field">
          <label class="field-label" for="password">Mot de passe</label>
          <input
            id="password"
            v-model="password"
            class="input"
            type="password"
            autocomplete="new-password"
            placeholder="••••••••"
            required
          />
        </div>
        <div class="field">
          <label class="field-label" for="confirmation">Confirmer le mot de passe</label>
          <input
            id="confirmation"
            v-model="confirmation"
            class="input"
            type="password"
            autocomplete="new-password"
            placeholder="••••••••"
            required
          />
        </div>

        <ul v-if="erreurs.length" role="alert" class="alert auth-card__errors">
          <li v-for="(erreur, i) in erreurs" :key="i">{{ erreur }}</li>
        </ul>

        <button type="submit" class="btn btn-primary btn-block" :disabled="enCours">Créer mon compte</button>
      </form>

      <p class="auth-card__switch">
        Déjà un compte ? <RouterLink to="/connexion">Se connecter</RouterLink>
      </p>
      <p class="auth-card__note">
        Pas de récupération de mot de passe pour l'instant — note-le bien quelque part.
      </p>
    </div>
  </main>
</template>

<style scoped>
.auth-page {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
}

.auth-card {
  width: 420px;
  max-width: 100%;
  display: flex;
  flex-direction: column;
  gap: 22px;
  background: var(--color-surface);
  border-radius: 24px;
  padding: 40px 36px;
  box-shadow: var(--shadow-card-lg);
}

.auth-card__intro {
  display: flex;
  flex-direction: column;
  gap: 8px;
  text-align: center;
}

.auth-card__title {
  font-size: 23px;
}

.auth-card__subtitle {
  font-size: 14px;
  color: var(--color-text-muted);
  line-height: 1.5;
}

.auth-card__form {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.auth-card__errors {
  list-style: none;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.auth-card__switch {
  text-align: center;
  font-size: 13.5px;
  color: var(--color-text-muted);
}

.auth-card__switch a {
  font-weight: 600;
}

.auth-card__note {
  text-align: center;
  font-size: 12.5px;
  color: var(--color-text-faint-2);
  border-top: 1px solid var(--color-border-soft);
  padding-top: 16px;
}
</style>
