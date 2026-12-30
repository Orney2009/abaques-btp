<script setup lang="ts">
import { ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import { messagesErreurApi } from '@/services/erreurs'
import { useAuthStore } from '@/stores/auth'
import { useErreurChamp } from '@/composables/useErreurChamp'
import { messageEmail } from '@/lib/validation'

const auth = useAuthStore()
const router = useRouter()

const email = ref('')
const password = ref('')
const confirmation = ref('')
const erreurs = ref<string[]>([])
const enCours = ref(false)
const { erreur: erreurEmail, signaler: signalerEmail, effacer: effacerEmail } = useErreurChamp(email, 'champEmail')
const {
  erreur: erreurPassword,
  signaler: signalerPassword,
  effacer: effacerPassword,
} = useErreurChamp(password, 'champPassword')
// Le mot de passe compte aussi : le corriger peut lever l'écart avec la confirmation.
const {
  erreur: erreurConfirmation,
  signaler: signalerConfirmation,
  effacer: effacerConfirmation,
} = useErreurChamp(
  [password, confirmation],
  'champConfirmation',
)

function champsValides() {
  effacerEmail()
  effacerPassword()
  effacerConfirmation()
  const message = messageEmail(email.value)
  if (message) {
    signalerEmail(message)
    return false
  }
  if (!password.value) {
    signalerPassword('Choisis un mot de passe.')
    return false
  }
  if (!confirmation.value) {
    signalerConfirmation('Confirme ton mot de passe.')
    return false
  }
  if (password.value !== confirmation.value) {
    signalerConfirmation('Les mots de passe ne correspondent pas.')
    return false
  }
  return true
}

async function soumettre() {
  // Effacées avant la validation : un refus précédent de l'API contredirait le message du champ.
  erreurs.value = []
  if (!champsValides()) return
  enCours.value = true
  try {
    await auth.inscription(email.value, password.value)
    router.push('/')
  } catch (err) {
    erreurs.value = messagesErreurApi(err, 'Une erreur est survenue.')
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
            autocomplete="new-password"
            placeholder="••••••••"
            required
            :aria-invalid="erreurPassword ? 'true' : undefined"
            :aria-describedby="erreurPassword ? 'password-erreur' : undefined"
          />
          <p v-if="erreurPassword" id="password-erreur" role="alert" class="field-error">{{ erreurPassword }}</p>
        </div>
        <div class="field">
          <label class="field-label" for="confirmation">Confirmer le mot de passe</label>
          <input
            id="confirmation"
            ref="champConfirmation"
            v-model="confirmation"
            class="input"
            type="password"
            autocomplete="new-password"
            placeholder="••••••••"
            required
            :aria-invalid="erreurConfirmation ? 'true' : undefined"
            :aria-describedby="erreurConfirmation ? 'confirmation-erreur' : undefined"
          />
          <p v-if="erreurConfirmation" id="confirmation-erreur" role="alert" class="field-error">{{ erreurConfirmation }}</p>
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
  padding: 0;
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
