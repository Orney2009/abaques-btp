<script setup lang="ts">
import { computed, onMounted, onUnmounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useCatalogueStore } from '@/stores/catalogue'
import { useCalculStore } from '@/stores/calcul'
import AbaqueTableau from '@/components/calcul/AbaqueTableau.vue'
import AbaqueValeurDerivee from '@/components/calcul/AbaqueValeurDerivee.vue'
import TerzaghiCalcul from '@/components/calcul/TerzaghiCalcul.vue'
import FlambementEc3Calcul from '@/components/calcul/FlambementEc3Calcul.vue'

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
  <main>
    <p v-if="catalogue.chargementAbaqueCourant || calcul.chargementDonnees">Chargement…</p>

    <p v-else-if="catalogue.erreurAbaqueCourant" role="alert">{{ catalogue.erreurAbaqueCourant }}</p>

    <template v-else-if="abaque">
      <h1>{{ abaque.nom }}</h1>
      <p>{{ abaque.categorie_nom }}</p>
      <p v-if="abaque.reference_normative">{{ abaque.reference_normative }}</p>
      <p v-if="abaque.description">{{ abaque.description }}</p>

      <p v-if="estVide">Cet abaque n'a pas encore de données de référence renseignées.</p>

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
