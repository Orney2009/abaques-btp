<script setup lang="ts">
import { computed, ref } from 'vue'
import { Line } from '@/lib/chartjs'
import { useCalculStore } from '@/stores/calcul'
import { useErreurChamp } from '@/composables/useErreurChamp'
import BoutonCopierResultat from './BoutonCopierResultat.vue'

const props = defineProps<{ slug: string }>()
const calcul = useCalculStore()

const COURBES = ['a0', 'a', 'b', 'c', 'd']

// v-model rend un nombre sur un input type="number", '' quand le champ est vide.
const lambdaBarre = ref<number | ''>('')
const courbeChoisie = ref('b')
const { erreur: erreurLambda, signaler: signalerLambda } = useErreurChamp(lambdaBarre, 'champLambda')

function messageLambda() {
  if (lambdaBarre.value === '') return "Renseigne l'élancement réduit λ̄."
  // Même borne que backend/calcul/formules.py::flambement_ec3, qui refuse λ̄ = 0 : à changer ensemble.
  if (lambdaBarre.value <= 0) return 'λ̄ doit être strictement positif.'
  return ''
}

async function soumettre() {
  const message = messageLambda()
  if (message) {
    // L'erreur de l'API vient de la saisie précédente : la laisser contredirait le message du champ.
    calcul.erreurCalcul = ''
    signalerLambda(message)
    return
  }
  await calcul.calculer(props.slug, { lambda_barre: lambdaBarre.value, courbe: courbeChoisie.value })
}

const courbePoints = computed(
  () => calcul.resultat?.courbe as Array<{ lambda_barre: number; chi: number }> | null,
)
const resultat = computed(() => calcul.resultat?.resultat as { chi: number; alpha: number } | undefined)
// Le graphique et le repère décrivent le dernier calcul, pas la saisie en cours :
// sans recalcul, la saisie n'a pas encore de χ correspondant.
const parametresCalcules = computed(
  () => calcul.resultat?.parametres as { lambda_barre: number; courbe: string } | undefined,
)
const courbeAffichee = computed(() => parametresCalcules.value?.courbe ?? courbeChoisie.value)

const parametresCopies = computed(() =>
  parametresCalcules.value
    ? [
        { libelle: 'Élancement réduit λ̄', valeur: parametresCalcules.value.lambda_barre },
        { libelle: 'Courbe de flambement', valeur: parametresCalcules.value.courbe },
      ]
    : [],
)
const chiArrondi = computed(() => resultat.value?.chi.toFixed(3) ?? '')
const resultatsCopies = computed(() =>
  resultat.value
    ? [
        { libelle: 'χ (coefficient de réduction)', valeur: chiArrondi.value },
        { libelle: "α (facteur d'imperfection)", valeur: resultat.value.alpha },
      ]
    : [],
)

const chartData = computed(() => {
  if (!courbePoints.value) return null
  return {
    datasets: [
      {
        label: `Courbe ${courbeAffichee.value}`,
        data: courbePoints.value.map((p) => ({ x: p.lambda_barre, y: p.chi })),
        borderColor: '#c2540b',
        backgroundColor: '#c2540b',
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
    x: { type: 'linear' as const, title: { display: true, text: 'λ̄ (élancement réduit)' } },
    y: { title: { display: true, text: 'χ (coefficient de réduction)' }, min: 0, max: 1.05 },
  },
  plugins: {
    legend: { display: false },
    annotation: {
      annotations: resultat.value && parametresCalcules.value
        ? {
            point: {
              type: 'point' as const,
              xValue: parametresCalcules.value.lambda_barre,
              yValue: resultat.value.chi,
              backgroundColor: '#c2540b',
              borderColor: 'white',
              borderWidth: 2,
              radius: 6,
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
      <span class="chart-card__title">Courbe de flambement — {{ courbeAffichee }}</span>

      <p v-if="calcul.chargementCalcul" class="skeleton-text">Calcul en cours…</p>
      <p v-else-if="calcul.erreurCalcul" role="alert" class="alert">{{ calcul.erreurCalcul }}</p>
      <div v-else-if="chartData" class="chart-card__canvas">
        <Line :data="chartData" :options="chartOptions" />
      </div>
      <p v-else class="skeleton-text">Renseigne un élancement réduit pour afficher la courbe.</p>

      <p class="chart-card__hint">
        Le repère orange se place sur la courbe à chaque calcul, à partir de l'élancement réduit λ̄ saisi dans le formulaire.
      </p>
    </div>

    <div class="form-column">
      <form class="card form-card" novalidate @submit.prevent="soumettre">
        <span class="form-card__title">Calculer χ</span>

        <div class="field">
          <span class="field-label">Courbe de flambement</span>
          <div class="courbe-select">
            <button
              v-for="c in COURBES"
              :key="c"
              type="button"
              class="courbe-select__item"
              :class="{ 'is-active': c === courbeChoisie }"
              @click="courbeChoisie = c"
            >
              {{ c }}
            </button>
          </div>
        </div>

        <div class="field">
          <label class="field-label" for="lambda">Élancement réduit λ̄</label>
          <input
            id="lambda"
            ref="champLambda"
            v-model="lambdaBarre"
            class="input input-mono"
            type="number"
            step="any"
            min="0"
            required
            :aria-invalid="erreurLambda ? 'true' : undefined"
            :aria-describedby="erreurLambda ? 'lambda-erreur' : undefined"
          />
          <p v-if="erreurLambda" id="lambda-erreur" role="alert" class="field-error">{{ erreurLambda }}</p>
        </div>

        <button type="submit" class="btn btn-primary btn-block" :disabled="calcul.chargementCalcul">Calculer</button>
      </form>

      <div v-if="resultat" class="card-soft result-card">
        <span class="result-card__label">Résultat</span>
        <span class="result-card__value">χ = {{ chiArrondi }}</span>
        <span class="result-card__hint">α (facteur d'imperfection) = {{ resultat.alpha }}</span>
        <span v-if="parametresCalcules" class="result-card__hint">
          pour λ̄ = {{ parametresCalcules.lambda_barre }} et la courbe {{ parametresCalcules.courbe }}
        </span>
        <BoutonCopierResultat class="result-card__copy" :parametres="parametresCopies" :resultats="resultatsCopies" />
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

.courbe-select {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.courbe-select__item {
  padding: 9px 16px;
  border-radius: var(--radius-md);
  background: var(--color-surface-soft);
  border: none;
  font-size: 13.5px;
  font-weight: 600;
  color: var(--color-text-muted-2);
  cursor: pointer;
  font-family: var(--font-body);
}

.courbe-select__item.is-active {
  background: var(--color-primary);
  color: white;
  font-weight: 700;
}

.result-card {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.result-card__label {
  font-size: 13px;
  font-weight: 600;
  color: var(--color-primary-soft-text);
}

.result-card__value {
  font-family: var(--font-mono);
  font-weight: 600;
  font-size: 30px;
  color: var(--color-text-strong);
}

.result-card__hint {
  font-size: 12.5px;
  color: var(--color-text-muted-2);
}

.result-card__copy {
  margin-top: 6px;
}
</style>
