<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import { useCatalogueStore } from '@/stores/catalogue'

const catalogue = useCatalogueStore()
const router = useRouter()
const recherche = ref('')

onMounted(() => {
  catalogue.chargerCategories()
})

function lancerRecherche() {
  router.push({ name: 'abaques', query: recherche.value ? { q: recherche.value } : {} })
}
</script>

<template>
  <main>
    <h1>Abaques BTP</h1>

    <form @submit.prevent="lancerRecherche">
      <label for="recherche">Rechercher un abaque</label>
      <input id="recherche" v-model="recherche" type="search" placeholder="Ex. flambement, béton..." />
      <button type="submit">Rechercher</button>
    </form>

    <section>
      <h2>Catégories</h2>
      <p v-if="catalogue.chargementCategories">Chargement…</p>
      <ul v-else>
        <li v-for="categorie in catalogue.categories" :key="categorie.id">
          <RouterLink :to="{ name: 'abaques', query: { categorie: categorie.slug } }">
            {{ categorie.nom }}
          </RouterLink>
        </li>
      </ul>
    </section>
  </main>
</template>
