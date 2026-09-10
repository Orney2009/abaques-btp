<script setup lang="ts">
import { ref } from 'vue'
import { useCalculStore } from '@/stores/calcul'
import type { AbaqueDonnee } from '@/stores/calcul'

const props = defineProps<{ slug: string; donnees: AbaqueDonnee[] }>()
const calcul = useCalculStore()

const cleChoisie = ref('')
const copie = ref(false)

async function obtenir() {
  copie.value = false
  await calcul.calculer(props.slug, { cle: cleChoisie.value })
}

async function copier() {
  if (!calcul.resultat?.resultat) return
  await navigator.clipboard.writeText(JSON.stringify(calcul.resultat.resultat, null, 2))
  copie.value = true
}
</script>

<template>
  <div>
    <form @submit.prevent="obtenir">
      <label for="cle">Sélection</label>
      <select id="cle" v-model="cleChoisie" required>
        <option value="" disabled>Choisir…</option>
        <option v-for="donnee in donnees" :key="donnee.id" :value="donnee.cle">{{ donnee.cle }}</option>
      </select>
      <button type="submit" :disabled="calcul.chargementCalcul">Obtenir</button>
    </form>

    <p v-if="calcul.chargementCalcul">Calcul en cours…</p>
    <p v-else-if="calcul.erreurCalcul" role="alert">{{ calcul.erreurCalcul }}</p>
    <template v-else-if="calcul.resultat?.resultat">
      <dl>
        <template v-for="(valeur, cle) in calcul.resultat.resultat" :key="cle">
          <dt>{{ cle }}</dt>
          <dd>{{ valeur }}</dd>
        </template>
      </dl>
      <button type="button" @click="copier">{{ copie ? 'Copié !' : 'Copier le résultat' }}</button>
    </template>
  </div>
</template>
