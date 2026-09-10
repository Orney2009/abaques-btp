<script setup lang="ts">
import { RouterLink, RouterView, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()

function deconnexion() {
  auth.deconnexion()
  router.push('/')
}
</script>

<template>
  <header>
    <nav>
      <RouterLink to="/">Accueil</RouterLink>
      <RouterLink to="/abaques">Abaques</RouterLink>
      <RouterLink to="/historique">Historique</RouterLink>
      <template v-if="auth.estConnecte">
        <button type="button" @click="deconnexion">Déconnexion</button>
      </template>
      <template v-else>
        <RouterLink to="/connexion">Connexion</RouterLink>
        <RouterLink to="/inscription">Inscription</RouterLink>
      </template>
    </nav>
  </header>

  <RouterView />
</template>

<style scoped>
nav {
  width: 100%;
  font-size: 14px;
  padding: 1rem;
}

nav a,
nav button {
  display: inline-block;
  padding: 0 1rem;
  border-left: 1px solid var(--color-border);
}

nav button {
  background: none;
  border-top: 0;
  border-right: 0;
  border-bottom: 0;
  font: inherit;
  color: inherit;
  cursor: pointer;
}

nav a:first-of-type {
  border: 0;
}

nav a.router-link-exact-active {
  color: var(--color-text);
  font-weight: bold;
}
</style>
