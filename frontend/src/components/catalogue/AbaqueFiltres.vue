<script setup lang="ts">
import type { Categorie } from '@/stores/catalogue'

defineProps<{ categories: Categorie[] }>()
const q = defineModel<string>('q', { default: '' })
const categorie = defineModel<string>('categorie', { default: '' })
</script>

<template>
  <form @submit.prevent>
    <p>
      <label for="q">Recherche</label>
      <input id="q" v-model="q" type="search" placeholder="Nom de l'abaque" />
    </p>
    <p>
      <label for="categorie">Catégorie</label>
      <select id="categorie" v-model="categorie">
        <option value="">Toutes les catégories</option>
        <option v-for="cat in categories" :key="cat.id" :value="cat.slug">{{ cat.nom }}</option>
      </select>
    </p>
  </form>
</template>
