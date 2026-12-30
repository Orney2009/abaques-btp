<script setup lang="ts">
import { computed, ref } from 'vue'
import { Line } from '@/lib/chartjs'
import { useCalculStore } from '@/stores/calcul'
import { useErreurChamp } from '@/composables/useErreurChamp'
import BoutonCopierResultat from './BoutonCopierResultat.vue'

const props = defineProps<{ slug: string }>()
const calcul = useCalculStore()

// v-model rend un nombre sur un input type="number", '' quand le champ est vide.
const phi = ref<number | ''>('')
const { erreur: erreurPhi, signaler: signalerPhi } = useErreurChamp(phi, 'champPhi')

function messagePhi() {
  if (phi.value === '') return "Renseigne l'angle de frottement interne φ'."
  // Même borne et même message que backend/calcul/formules.py::terzaghi : à changer ensemble.
  if (phi.value < 0 || phi.value >= 90) return "φ' doit être compris entre 0° et 90° (exclu)."
  return ''
}

async function soumettre() {
  const message = messagePhi()
  if (message) {
    // L'erreur de l'API vient de la saisie précédente : la laisser contredirait le message du champ.
    calcul.erreurCalcul = ''
    signalerPhi(message)
    return
  }
  await calcul.calculer(props.slug, { phi: phi.value })
}

const courbe = computed(
  () => calcul.resultat?.courbe as Array<{ phi: number; nq: number; nc: number; n_gamma: number }> | null,
)
const resultat = computed(() => calcul.resultat?.resultat as { nq: number; nc: number; n_gamma: number } | undefined)
// Les repères décrivent le dernier calcul, pas la saisie en cours : sans
// recalcul, la saisie n'a pas encore de facteurs correspondants.
const phiCalcule = computed(() => (calcul.resultat?.parametres as { phi: number } | undefined)?.phi)

const parametresCopies = computed(() =>
  phiCalcule.value !== undefined
    ? [{ libelle: "Angle de frottement interne φ'", valeur: phiCalcule.value, unite: '°' }]
    : [],
)
const resultatsFormates = computed(() =>
  resultat.value
    ? [
        { libelle: 'Nq', valeur: resultat.value.nq.toFixed(2) },
        { libelle: 'Nc', valeur: resultat.value.nc.toFixed(2) },
        { libelle: 'Nγ', valeur: resultat.value.n_gamma.toFixed(2) },
      ]
    : [],
)

const chartData = computed(() => {
  if (!courbe.value) return null
  return {
    datasets: [
      {
        label: 'Nq',
        data: courbe.value.map((p) => ({ x: p.phi, y: p.nq })),
        borderColor: '#c2540b',
        pointRadius: 0,
        borderWidth: 2.5,
      },
      {
        label: 'Nc',
        data: courbe.value.map((p) => ({ x: p.phi, y: p.nc })),
        borderColor: '#3457a6',
        pointRadius: 0,
        borderWidth: 2.5,
      },
      {
        label: 'Nγ',
        data: courbe.value.map((p) => ({ x: p.phi, y: p.n_gamma })),
        borderColor: '#a64534',
        pointRadius: 0,
        borderWidth: 2.5,
      },
    ],
  }
})

const chartOptions = computed(() => ({
  responsive: true,
  maintainAspectRatio: false,
  scales: {
    x: { type: 'linear' as const, title: { display: true, text: "φ' (degrés)" } },
    y: { title: { display: true, text: 'Facteur de portance' } },
  },
  plugins: {
    legend: { position: 'top' as const },
    annotation: {
      annotations: resultat.value && phiCalcule.value !== undefined
        ? {
            nq: {
              type: 'point' as const,
              xValue: phiCalcule.value,
              yValue: resultat.value.nq,
              backgroundColor: '#c2540b',
              borderColor: 'white',
              borderWidth: 2,
              radius: 5,
            },
            nc: {
              type: 'point' as const,
              xValue: phiCalcule.value,
              yValue: resultat.value.nc,
              backgroundColor: '#3457a6',
              borderColor: 'white',
              borderWidth: 2,
              radius: 5,
            },
            n_gamma: {
              type: 'point' as const,
              xValue: phiCalcule.value,
              yValue: resultat.value.n_gamma,
              backgroundColor: '#a64534',
              borderColor: 'white',
              borderWidth: 2,
              radius: 5,
            },
          }
        : {},
    },
  },
}))
</script>

<template>
  <div class="calc-grid">
    <div class="card chart-card">
      <span class="chart-card__title">Facteurs de portance Nq, Nc, Nγ</span>

      <p v-if="calcul.chargementCalcul" class="skeleton-text">Calcul en cours…</p>
      <p v-else-if="calcul.erreurCalcul" role="alert" class="alert">{{ calcul.erreurCalcul }}</p>
      <div v-else-if="chartData" class="chart-card__canvas">
        <Line :data="chartData" :options="chartOptions" />
      </div>
      <p v-else class="skeleton-text">Renseigne un angle de frottement interne pour afficher les courbes.</p>

      <p class="chart-card__hint">
        Les repères se placent sur les courbes à chaque calcul, à partir de la valeur φ' saisie ci-contre.
      </p>
    </div>

    <div class="form-column">
      <form class="card form-card" novalidate @submit.prevent="soumettre">
        <span class="form-card__title">Calculer Nq, Nc, Nγ</span>

        <div class="field">
          <label class="field-label" for="phi">Angle de frottement interne φ' (degrés)</label>
          <input
            id="phi"
            ref="champPhi"
            v-model="phi"
            class="input input-mono"
            type="number"
            step="any"
            required
            :aria-invalid="erreurPhi ? 'true' : undefined"
            :aria-describedby="erreurPhi ? 'phi-erreur' : undefined"
          />
          <p v-if="erreurPhi" id="phi-erreur" role="alert" class="field-error">{{ erreurPhi }}</p>
        </div>

        <button type="submit" class="btn btn-primary btn-block" :disabled="calcul.chargementCalcul">Calculer</button>
      </form>

      <div v-if="resultat" class="card-soft result-card">
        <span class="result-card__label">Résultat</span>
        <div class="result-card__grid">
          <div v-for="grandeur in resultatsFormates" :key="grandeur.libelle" class="result-card__tile">
            <span class="result-card__tile-label">{{ grandeur.libelle }}</span>
            <span class="result-card__tile-value">{{ grandeur.valeur }}</span>
          </div>
        </div>
        <BoutonCopierResultat :parametres="parametresCopies" :resultats="resultatsFormates" />
      </div>
    </div>
  </div>
</template>

<style scoped>
.calc-grid {
  display: grid;
  grid-template-columns: 1.35fr 1fr;
  gap: 22px;
}

@media (max-width: 900px) {
  .calc-grid {
    grid-template-columns: 1fr;
  }
}

.chart-card {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.chart-card__title {
  font-family: var(--font-heading);
  font-weight: 700;
  font-size: 15.5px;
}

.chart-card__canvas {
  /* Chart.js mesure ce parent quand maintainAspectRatio est désactivé : il
     doit être positionné et n'avoir que le canvas pour enfant. */
  position: relative;
  height: 320px;
}

@media (max-width: 600px) {
  .chart-card__canvas {
    height: 280px;
  }
}

.chart-card__hint {
  font-size: 12.5px;
  color: var(--color-text-muted);
  line-height: 1.5;
}

.form-column {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.form-card {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.form-card__title {
  font-family: var(--font-heading);
  font-weight: 700;
  font-size: 15.5px;
}

.result-card {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.result-card__label {
  font-size: 13px;
  font-weight: 600;
  color: var(--color-primary-soft-text);
}

.result-card__grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
}

.result-card__tile {
  background: white;
  border-radius: 12px;
  padding: 12px 14px;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.result-card__tile-label {
  font-size: 11.5px;
  color: var(--color-text-muted);
}

.result-card__tile-value {
  font-family: var(--font-mono);
  font-weight: 600;
  font-size: 17px;
}

</style>
