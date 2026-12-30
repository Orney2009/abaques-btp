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
  <main class="liste">
    <div class="container liste__head">
      <h1 class="liste__title">Catalogue des abaques</h1>
      <AbaqueFiltres v-model:q="q" v-model:categorie="categorie" :categories="catalogue.categories" />
      <p v-if="catalogue.erreurCategories" role="alert" class="alert">{{ catalogue.erreurCategories }}</p>
    </div>

    <div class="container liste__results">
      <p v-if="catalogue.chargementAbaques" class="skeleton-text">Chargement…</p>
      <p v-else-if="catalogue.erreur" role="alert" class="alert">{{ catalogue.erreur }}</p>
      <template v-else>
        <p class="liste__count">
          <template v-if="q">{{ catalogue.abaques.length }} résultat{{ catalogue.abaques.length === 1 ? '' : 's' }} pour « {{ q }} »</template>
          <template v-else>{{ catalogue.abaques.length }} abaque{{ catalogue.abaques.length === 1 ? '' : 's' }} au catalogue</template>
        </p>

        <p v-if="catalogue.abaques.length === 0" class="skeleton-text">Aucun abaque ne correspond à cette recherche.</p>
        <ul v-else class="liste__grid">
          <li v-for="abaque in catalogue.abaques" :key="abaque.id">
            <AbaqueCarte :abaque="abaque" />
          </li>
        </ul>
      </template>

      <SignalementForm />
    </div>
  </main>
</template>

<style scoped>
.liste {
  display: flex;
  flex-direction: column;
}

.liste__head {
  padding-top: 8px;
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.liste__title {
  font-size: 28px;
}

.liste__results {
  padding-top: 24px;
  padding-bottom: 60px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.liste__count {
  font-size: 13.5px;
  color: var(--color-text-muted);
}

.liste__grid {
  list-style: none;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 14px;
}
</style>
