<script setup lang="ts">
import { computed, ref } from 'vue'
import { Line } from '@/lib/chartjs'
import { useCalculStore } from '@/stores/calcul'

const props = defineProps<{ slug: string }>()
const calcul = useCalculStore()

const phi = ref('')
const copie = ref(false)

async function soumettre() {
  copie.value = false
  await calcul.calculer(props.slug, { phi: phi.value })
}

async function copier() {
  if (!calcul.resultat?.resultat) return
  await navigator.clipboard.writeText(JSON.stringify(calcul.resultat.resultat, null, 2))
  copie.value = true
}

const courbe = computed(
  () => calcul.resultat?.courbe as Array<{ phi: number; nq: number; nc: number; n_gamma: number }> | null,
)
const resultat = computed(() => calcul.resultat?.resultat as { nq: number; nc: number; n_gamma: number } | undefined)

const chartData = computed(() => {
  if (!courbe.value) return null
  return {
    datasets: [
      { label: 'Nq', data: courbe.value.map((p) => ({ x: p.phi, y: p.nq })), borderColor: '#2563eb' },
      { label: 'Nc', data: courbe.value.map((p) => ({ x: p.phi, y: p.nc })), borderColor: '#16a34a' },
      { label: 'Nγ', data: courbe.value.map((p) => ({ x: p.phi, y: p.n_gamma })), borderColor: '#dc2626' },
    ],
  }
})

const chartOptions = computed(() => ({
  responsive: true,
  scales: {
    x: { type: 'linear' as const, title: { display: true, text: "φ' (degrés)" } },
    y: { title: { display: true, text: 'Facteur de portance' } },
  },
  plugins: {
    annotation: {
      annotations: resultat.value
        ? {
            nq: { type: 'point' as const, xValue: Number(phi.value), yValue: resultat.value.nq, backgroundColor: '#2563eb' },
            nc: { type: 'point' as const, xValue: Number(phi.value), yValue: resultat.value.nc, backgroundColor: '#16a34a' },
            n_gamma: {
              type: 'point' as const,
              xValue: Number(phi.value),
              yValue: resultat.value.n_gamma,
              backgroundColor: '#dc2626',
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
      <label for="phi">Angle de frottement interne φ' (degrés)</label>
      <input id="phi" v-model="phi" type="number" step="any" required />
      <button type="submit" :disabled="calcul.chargementCalcul">Calculer</button>
    </form>

    <p v-if="calcul.chargementCalcul">Calcul en cours…</p>
    <p v-else-if="calcul.erreurCalcul" role="alert">{{ calcul.erreurCalcul }}</p>

    <template v-else-if="resultat && chartData">
      <Line :data="chartData" :options="chartOptions" />
      <dl>
        <dt>Nq</dt>
        <dd>{{ resultat.nq.toFixed(2) }}</dd>
        <dt>Nc</dt>
        <dd>{{ resultat.nc.toFixed(2) }}</dd>
        <dt>Nγ</dt>
        <dd>{{ resultat.n_gamma.toFixed(2) }}</dd>
      </dl>
      <button type="button" @click="copier">{{ copie ? 'Copié !' : 'Copier le résultat' }}</button>
    </template>
  </div>
</template>
