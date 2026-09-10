<script setup lang="ts">
import { computed, ref } from 'vue'
import { Line } from '@/lib/chartjs'
import { useCalculStore } from '@/stores/calcul'

const props = defineProps<{ slug: string }>()
const calcul = useCalculStore()

const lambdaBarre = ref('')
const courbeChoisie = ref('b')
const copie = ref(false)

async function soumettre() {
  copie.value = false
  await calcul.calculer(props.slug, { lambda_barre: lambdaBarre.value, courbe: courbeChoisie.value })
}

async function copier() {
  if (!calcul.resultat?.resultat) return
  await navigator.clipboard.writeText(JSON.stringify(calcul.resultat.resultat, null, 2))
  copie.value = true
}

const courbePoints = computed(
  () => calcul.resultat?.courbe as Array<{ lambda_barre: number; chi: number }> | null,
)
const resultat = computed(() => calcul.resultat?.resultat as { chi: number; alpha: number } | undefined)

const chartData = computed(() => {
  if (!courbePoints.value) return null
  return {
    datasets: [
      {
        label: `Courbe ${courbeChoisie.value}`,
        data: courbePoints.value.map((p) => ({ x: p.lambda_barre, y: p.chi })),
        borderColor: '#2563eb',
      },
    ],
  }
})

const chartOptions = computed(() => ({
  responsive: true,
  scales: {
    x: { type: 'linear' as const, title: { display: true, text: 'λ̄ (élancement réduit)' } },
    y: { title: { display: true, text: 'χ (coefficient de réduction)' }, min: 0, max: 1.05 },
  },
  plugins: {
    annotation: {
      annotations: resultat.value
        ? {
            point: {
              type: 'point' as const,
              xValue: Number(lambdaBarre.value),
              yValue: resultat.value.chi,
              backgroundColor: '#dc2626',
              radius: 6,
            },
          }
        : {},
    },
  },
}))
</script>

<template>
  <div>
    <form @submit.prevent="soumettre">
      <label for="lambda">Élancement réduit λ̄</label>
      <input id="lambda" v-model="lambdaBarre" type="number" step="any" min="0" required />

      <label for="courbe">Courbe de flambement</label>
      <select id="courbe" v-model="courbeChoisie">
        <option value="a0">a0</option>
        <option value="a">a</option>
        <option value="b">b</option>
        <option value="c">c</option>
        <option value="d">d</option>
      </select>

      <button type="submit" :disabled="calcul.chargementCalcul">Calculer</button>
    </form>

    <p v-if="calcul.chargementCalcul">Calcul en cours…</p>
    <p v-else-if="calcul.erreurCalcul" role="alert">{{ calcul.erreurCalcul }}</p>

    <template v-else-if="resultat && chartData">
      <Line :data="chartData" :options="chartOptions" />
      <dl>
        <dt>χ</dt>
        <dd>{{ resultat.chi.toFixed(3) }}</dd>
        <dt>α (facteur d'imperfection)</dt>
        <dd>{{ resultat.alpha }}</dd>
      </dl>
      <button type="button" @click="copier">{{ copie ? 'Copié !' : 'Copier le résultat' }}</button>
    </template>
  </div>
</template>
