<script setup lang="ts">
import { ref, watch } from 'vue'
import { useCatalogueStore } from '@/stores/catalogue'
import { texteResultat, type Grandeur } from '@/lib/texteResultat'
import Icon from '@/components/common/Icon.vue'

const props = defineProps<{ parametres: Grandeur[]; resultats: Grandeur[] }>()
const catalogue = useCatalogueStore()

const etat = ref<'attente' | 'copie' | 'echec'>('attente')

watch(
  () => [props.parametres, props.resultats],
  () => (etat.value = 'attente'),
)

async function copier() {
  const texte = texteResultat({
    abaque: catalogue.abaqueCourant?.nom ?? '',
    norme: catalogue.abaqueCourant?.reference_normative,
    parametres: props.parametres,
    resultats: props.resultats,
  })
  // navigator.clipboard est absent hors contexte sécurisé (HTTP hors
  // localhost) et writeText rejette si le navigateur refuse la permission.
  try {
    await navigator.clipboard.writeText(texte)
    etat.value = 'copie'
  } catch {
    etat.value = 'echec'
  }
}
</script>

<template>
  <div class="copie">
    <button type="button" class="btn btn-ghost copie__bouton" @click="copier">
      <Icon name="copy" :size="14" />
      {{ etat === 'copie' ? 'Copié !' : 'Copier le résultat' }}
    </button>
    <span role="status" class="sr-only">{{ etat === 'copie' ? 'Résultat copié dans le presse-papiers.' : '' }}</span>
    <p v-if="etat === 'echec'" role="alert" class="alert">
      Copie impossible : le navigateur a refusé l'accès au presse-papiers. Sélectionne le résultat pour le copier à la
      main.
    </p>
  </div>
</template>

<style scoped>
.copie {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.copie__bouton {
  width: fit-content;
  color: var(--color-primary);
}
</style>
