<script setup lang="ts">
import { computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useCatalogueStore } from '@/stores/catalogue'
import AbaqueFiltres from '@/components/catalogue/AbaqueFiltres.vue'
import AbaqueCarte from '@/components/catalogue/AbaqueCarte.vue'
import SignalementForm from '@/components/signalements/SignalementForm.vue'

const catalogue = useCatalogueStore()
const route = useRoute()
const router = useRouter()

// L'URL est la source de vérité des filtres (DTS section 7.1 —
// /abaques?categorie=&q=) : partageable/bookmarkable, survit à un retour arrière.
const q = computed({
  get: () => (route.query.q as string) ?? '',
  set: (valeur) => router.replace({ query: { ...route.query, q: valeur || undefined } }),
})
const categorie = computed({
  get: () => (route.query.categorie as string) ?? '',
  set: (valeur) => router.replace({ query: { ...route.query, categorie: valeur || undefined } }),
})

function rechercher() {
  catalogue.rechercherAbaques({ q: q.value || undefined, categorie: categorie.value || undefined })
}

onMounted(() => {
  catalogue.chargerCategories()
})

watch(() => route.query, rechercher, { immediate: true })
</script>

<template>
  <main>
    <h1>Abaques</h1>

    <AbaqueFiltres v-model:q="q" v-model:categorie="categorie" :categories="catalogue.categories" />

    <p v-if="catalogue.chargementAbaques">Chargement…</p>
    <p v-else-if="catalogue.erreur" role="alert">{{ catalogue.erreur }}</p>
    <p v-else-if="catalogue.abaques.length === 0">Aucun abaque ne correspond à cette recherche.</p>
    <ul v-else>
      <AbaqueCarte v-for="abaque in catalogue.abaques" :key="abaque.id" :abaque="abaque" />
    </ul>

    <SignalementForm />
  </main>
</template>
