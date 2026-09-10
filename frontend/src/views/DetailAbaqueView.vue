<script setup lang="ts">
// Rendu graphique (Chart.js) ou tableau structuré + formulaire de calcul —
// voir DTS section 7.1/7.3. Implémenté en L03.
import { useRoute } from 'vue-router'

const route = useRoute()
</script>

<template>
  <main>
    <h1>Abaque : {{ route.params.slug }}</h1>
    <p>Graphique/tableau + formulaire de calcul (à venir, L03).</p>
  </main>
</template>
