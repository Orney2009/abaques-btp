<script setup lang="ts">
import { computed, onMounted, onUnmounted, watch } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import { useCatalogueStore } from '@/stores/catalogue'
import { useCalculStore } from '@/stores/calcul'
import AbaqueTableau from '@/components/calcul/AbaqueTableau.vue'
import AbaqueValeurDerivee from '@/components/calcul/AbaqueValeurDerivee.vue'
import TerzaghiCalcul from '@/components/calcul/TerzaghiCalcul.vue'
import FlambementEc3Calcul from '@/components/calcul/FlambementEc3Calcul.vue'
import { getCategoryStyle } from '@/lib/categoryStyle'

const route = useRoute()
const catalogue = useCatalogueStore()
const calcul = useCalculStore()

const slug = computed(() => route.params.slug as string)

async function charger() {
  calcul.reinitialiser()
  await catalogue.recupererAbaque(slug.value)
  if (catalogue.abaqueCourant) {
    await calcul.chargerDonnees(slug.value)
  }
}

onMounted(charger)
watch(slug, charger)
onUnmounted(() => calcul.reinitialiser())

const abaque = computed(() => catalogue.abaqueCourant)

const estVide = computed(() => {
  if (!abaque.value || calcul.chargementDonnees || calcul.donnees.length > 0) return false
  // Le flambement EC3 est une formule fermée autonome, sans table de
  // référence à saisir (DTS section 5.1) — ne pas le signaler "vide".
  return abaque.value.slug_calcul !== 'flambement_ec3'
})
</script>

<template>
  <main class="detail container">
    <p v-if="catalogue.chargementAbaqueCourant || calcul.chargementDonnees" class="skeleton-text">Chargement…</p>

    <p v-else-if="catalogue.erreurAbaqueCourant" role="alert" class="alert">{{ catalogue.erreurAbaqueCourant }}</p>

    <template v-else-if="abaque">
      <div class="detail__head">
        <p class="detail__breadcrumb">
          <RouterLink to="/">Accueil</RouterLink>
          <span class="detail__breadcrumb-sep">›</span>
          <RouterLink :to="{ name: 'abaques', query: { categorie: abaque.categorie } }">{{ abaque.categorie_nom }}</RouterLink>
          <span class="detail__breadcrumb-sep">›</span>
          {{ abaque.nom }}
        </p>
        <div class="detail__title-row">
          <h1 class="detail__title">{{ abaque.nom }}</h1>
          <span
            v-if="abaque.reference_normative"
            class="badge"
            :style="{ background: getCategoryStyle(abaque.categorie).badgeBg, color: getCategoryStyle(abaque.categorie).badgeText }"
          >{{ abaque.reference_normative }}</span>
        </div>
        <p v-if="abaque.description" class="detail__description">{{ abaque.description }}</p>
      </div>

      <p v-if="estVide" class="skeleton-text">Cet abaque n'a pas encore de données de référence renseignées.</p>

      <template v-else-if="abaque.type_interaction === 'interpolation'">
        <TerzaghiCalcul v-if="abaque.slug_calcul === 'terzaghi'" :slug="abaque.slug" />
        <FlambementEc3Calcul v-else-if="abaque.slug_calcul === 'flambement_ec3'" :slug="abaque.slug" />
      </template>

      <AbaqueValeurDerivee
        v-else-if="abaque.type_interaction === 'valeur_derivee'"
        :slug="abaque.slug"
        :donnees="calcul.donnees"
      />

      <AbaqueTableau v-else :donnees="calcul.donnees" />
    </template>
  </main>
</template>

<style scoped>
.detail {
  display: flex;
  flex-direction: column;
  padding-top: 8px;
  padding-bottom: 60px;
}

.detail__head {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding-bottom: 20px;
}

.detail__breadcrumb {
  font-size: 13px;
  color: var(--color-text-muted);
}

.detail__breadcrumb-sep {
  margin: 0 6px;
}

.detail__title-row {
  display: flex;
  align-items: center;
  gap: 14px;
  flex-wrap: wrap;
}

.detail__title {
  font-size: 27px;
}

.detail__description {
  font-size: 14.5px;
  color: var(--color-text-muted-2);
  max-width: 720px;
  line-height: 1.6;
}
</style>
