<script setup lang="ts">
import { ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import { isAxiosError } from 'axios'
import { messageErreurApi } from '@/services/erreurs'
import { useAuthStore } from '@/stores/auth'
import { useErreurChamp } from '@/composables/useErreurChamp'
import { messageEmail } from '@/lib/validation'

const auth = useAuthStore()
const router = useRouter()

const email = ref('')
const password = ref('')
const erreur = ref('')
const enCours = ref(false)
const { erreur: erreurEmail, signaler: signalerEmail, effacer: effacerEmail } = useErreurChamp(email, 'champEmail')
const {
  erreur: erreurPassword,
  signaler: signalerPassword,
  effacer: effacerPassword,
} = useErreurChamp(password, 'champPassword')

function champsValides() {
  effacerEmail()
  effacerPassword()
  const message = messageEmail(email.value)
  if (message) {
    signalerEmail(message)
    return false
  }
  if (!password.value) {
    signalerPassword('Renseigne ton mot de passe.')
    return false
  }
  return true
}

async function soumettre() {
  // Effacé avant la validation : un refus précédent de l'API contredirait le message du champ.
  erreur.value = ''
  if (!champsValides()) return
  enCours.value = true
  try {
    await auth.connexion(email.value, password.value)
    router.push('/')
  } catch (err) {
    erreur.value =
      isAxiosError(err) && err.response?.status === 401
        ? 'Email ou mot de passe incorrect.'
        : messageErreurApi(err, 'Connexion impossible pour le moment.')
  } finally {
    enCours.value = false
  }
}
</script>

<template>
  <main class="auth-page">
    <div class="auth-card">
      <div class="auth-card__intro">
        <h1 class="auth-card__title">Content de te revoir</h1>
        <p class="auth-card__subtitle">Connecte-toi pour retrouver ton historique de consultation.</p>
      </div>

      <form class="auth-card__form" novalidate @submit.prevent="soumettre">
        <div class="field">
          <label class="field-label" for="email">Email</label>
          <input
            id="email"
            ref="champEmail"
            v-model="email"
            class="input"
            type="email"
            autocomplete="email"
            placeholder="toi@exemple.com"
            required
            :aria-invalid="erreurEmail ? 'true' : undefined"
            :aria-describedby="erreurEmail ? 'email-erreur' : undefined"
          />
          <p v-if="erreurEmail" id="email-erreur" role="alert" class="field-error">{{ erreurEmail }}</p>
        </div>
        <div class="field">
          <label class="field-label" for="password">Mot de passe</label>
          <input
            id="password"
            ref="champPassword"
            v-model="password"
            class="input"
            type="password"
            autocomplete="current-password"
            placeholder="••••••••"
            required
            :aria-invalid="erreurPassword ? 'true' : undefined"
            :aria-describedby="erreurPassword ? 'password-erreur' : undefined"
          />
          <p v-if="erreurPassword" id="password-erreur" role="alert" class="field-error">{{ erreurPassword }}</p>
        </div>

        <p v-if="erreur" role="alert" class="alert">{{ erreur }}</p>

        <button type="submit" class="btn btn-primary btn-block" :disabled="enCours">Se connecter</button>
      </form>

      <p class="auth-card__switch">
        Pas encore de compte ? <RouterLink to="/inscription">S'inscrire</RouterLink>
      </p>
      <p class="auth-card__note">
        Compte optionnel — la consultation et le calcul restent libres sans compte.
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
