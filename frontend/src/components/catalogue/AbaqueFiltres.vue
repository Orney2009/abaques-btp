<script setup lang="ts">
import type { Categorie } from '@/stores/catalogue'
import Icon from '@/components/common/Icon.vue'

defineProps<{ categories: Categorie[] }>()
const q = defineModel<string>('q', { default: '' })
const categorie = defineModel<string>('categorie', { default: '' })
</script>

<template>
  <div class="filtres">
    <form class="search-bar" @submit.prevent>
      <Icon name="search" :size="18" class="search-bar__icon" />
      <label class="sr-only" for="q">Rechercher un abaque</label>
      <input
        id="q"
        v-model="q"
        type="search"
        placeholder="Rechercher par nom, norme, profilé…"
      />
      <button type="submit" class="btn btn-primary">Chercher</button>
    </form>

    <div class="filtres__chips">
      <button type="button" class="chip" :class="{ 'is-active': categorie === '' }" @click="categorie = ''">
        Toutes
      </button>
      <button
        v-for="cat in categories"
        :key="cat.id"
        type="button"
        class="chip"
        :class="{ 'is-active': categorie === cat.slug }"
        @click="categorie = categorie === cat.slug ? '' : cat.slug"
      >
        {{ cat.nom }}
      </button>
    </div>
  </div>
</template>

<style scoped>
.filtres {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.filtres__chips {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}
</style>
