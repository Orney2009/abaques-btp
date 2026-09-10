<script setup lang="ts">
import { RouterLink } from 'vue-router'
import type { Abaque } from '@/stores/catalogue'

defineProps<{ abaque: Abaque }>()
</script>

<template>
  <li>
    <RouterLink :to="{ name: 'abaque-detail', params: { slug: abaque.slug } }">
      {{ abaque.nom }}
    </RouterLink>
    <p>{{ abaque.categorie_nom }}</p>
    <p v-if="abaque.reference_normative">{{ abaque.reference_normative }}</p>
  </li>
</template>
