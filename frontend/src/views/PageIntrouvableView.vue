<script setup lang="ts">
import { RouterLink } from 'vue-router'
</script>

<template>
  <main class="introuvable container">
    <h1 class="introuvable__title">Page introuvable</h1>
    <p class="muted">Cette adresse ne correspond à aucune page d'Abaques BTP.</p>
    <div class="introuvable__actions">
      <RouterLink :to="{ name: 'accueil' }" class="btn btn-primary">Retour à l'accueil</RouterLink>
      <RouterLink :to="{ name: 'abaques' }" class="btn btn-ghost">Voir le catalogue</RouterLink>
    </div>
  </main>
</template>

<style scoped>
.introuvable {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  gap: 14px;
  padding-top: 64px;
  padding-bottom: 60px;
}

.introuvable__title {
  font-size: 28px;
}

.introuvable__actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 12px;
  margin-top: 8px;
}
</style>
