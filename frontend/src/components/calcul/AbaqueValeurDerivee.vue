<script setup lang="ts">
import { computed, ref } from 'vue'
import { useCalculStore } from '@/stores/calcul'
import type { AbaqueDonnee } from '@/stores/calcul'
import { useErreurChamp } from '@/composables/useErreurChamp'
import { libelleColonne, libelleValeur, versGrandeur } from '@/lib/libelles'
import BoutonCopierResultat from './BoutonCopierResultat.vue'

const props = defineProps<{ slug: string; donnees: AbaqueDonnee[] }>()
const calcul = useCalculStore()

const cleChoisie = ref('')
const { erreur: erreurCle, signaler: signalerCle } = useErreurChamp(cleChoisie, 'champCle')

async function obtenir() {
  if (!cleChoisie.value) {
    // L'erreur de l'API vient de la saisie précédente : la laisser contredirait le message du champ.
    calcul.erreurCalcul = ''
    signalerCle('Choisis une classe de résistance.')
    return
  }
  await calcul.calculer(props.slug, { cle: cleChoisie.value })
}

const parametresCopies = computed(() => {
  const cle = calcul.resultat?.parametres.cle
  return cle === undefined ? [] : [{ libelle: 'Classe de résistance', valeur: cle }]
})
const resultatsCopies = computed(() =>
  Object.entries(calcul.resultat?.resultat ?? {}).map(([cle, valeur]) => versGrandeur(cle, valeur)),
)

// Pas de schéma connu à l'avance (`valeurs` est une structure libre par
// abaque) : les colonnes de la table de référence sont dérivées des clés présentes.
const colonnes = computed(() => {
  const cles = new Set<string>()
  for (const donnee of props.donnees) {
    Object.keys(donnee.valeurs).forEach((cle) => cles.add(cle))
  }
  return Array.from(cles)
})
</script>

<template>
  <div class="calc-grid">
    <div class="form-column">
      <form class="card form-card" novalidate @submit.prevent="obtenir">
        <span class="form-card__title">Choisir une classe</span>

        <div class="field">
          <label class="field-label" for="cle">Classe de résistance</label>
          <select
            id="cle"
            ref="champCle"
            v-model="cleChoisie"
            class="input input-mono classe-select"
            required
            :aria-invalid="erreurCle ? 'true' : undefined"
            :aria-describedby="erreurCle ? 'cle-erreur' : undefined"
          >
            <option value="" disabled>Choisir…</option>
            <option v-for="donnee in donnees" :key="donnee.id" :value="donnee.cle">{{ donnee.cle }}</option>
          </select>
          <p v-if="erreurCle" id="cle-erreur" role="alert" class="field-error">{{ erreurCle }}</p>
        </div>

        <button type="submit" class="btn btn-primary btn-block" :disabled="calcul.chargementCalcul">Calculer</button>
      </form>

      <p v-if="calcul.chargementCalcul" class="skeleton-text">Calcul en cours…</p>
      <p v-else-if="calcul.erreurCalcul" role="alert" class="alert">{{ calcul.erreurCalcul }}</p>

      <div v-else-if="calcul.resultat?.resultat" class="card-soft result-card">
        <span class="result-card__label">Résultat — {{ cleChoisie }}</span>
        <div class="result-card__grid">
          <div v-for="(valeur, cle) in calcul.resultat.resultat" :key="cle" class="result-card__tile">
            <span class="result-card__tile-label">{{ libelleColonne(cle) }}</span>
            <span class="result-card__tile-value">{{ libelleValeur(cle, valeur) }}</span>
          </div>
        </div>
        <BoutonCopierResultat :parametres="parametresCopies" :resultats="resultatsCopies" />
      </div>
    </div>

    <div class="card table-card">
      <div class="table-card__head">
        <span class="table-card__title">Table de référence complète</span>
        <span class="table-card__count">{{ donnees.length }} classe{{ donnees.length === 1 ? '' : 's' }}</span>
      </div>
      <div class="table-card__scroll">
        <table class="ref-table">
          <thead>
            <tr>
              <th>Classe</th>
              <th v-for="colonne in colonnes" :key="colonne">{{ libelleColonne(colonne) }}</th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="donnee in donnees"
              :key="donnee.id"
              :class="{ 'is-selected': donnee.cle === cleChoisie }"
              @click="cleChoisie = donnee.cle"
            >
              <td>{{ donnee.cle }}</td>
              <td v-for="colonne in colonnes" :key="colonne">{{ libelleValeur(colonne, donnee.valeurs[colonne]) }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<style scoped>
.calc-grid {
  display: grid;
  grid-template-columns: 0.85fr 1.4fr;
  gap: 22px;
  align-items: start;
}

@media (max-width: 900px) {
  .calc-grid {
    /* 1fr vaut minmax(auto, 1fr) : le tableau en nowrap imposerait sa largeur
       à la page au lieu de défiler dans .table-card__scroll. */
    grid-template-columns: minmax(0, 1fr);
  }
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

.classe-select {
  border-color: var(--color-primary);
  font-weight: 600;
  font-size: 15px;
  appearance: none;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='16' height='16' viewBox='0 0 24 24' fill='none' stroke='%23807a6e' stroke-width='2'%3E%3Cpath d='M6 9 L12 15 L18 9'/%3E%3C/svg%3E");
  background-repeat: no-repeat;
  background-position: right 14px center;
  padding-right: 40px;
}

/* Pas de doublon avec .input[aria-invalid] de main.css : .classe-select, de même
   spécificité et chargé après, y imposerait la bordure primaire. */
.classe-select[aria-invalid='true'] {
  border-color: var(--color-sols);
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
  grid-template-columns: 1fr 1fr;
  gap: 12px;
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


.table-card {
  padding: 8px;
}

.table-card__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 18px 10px;
}

.table-card__title {
  font-family: var(--font-heading);
  font-weight: 700;
  font-size: 15.5px;
}

.table-card__count {
  font-size: 12.5px;
  color: var(--color-text-muted);
}

.table-card__scroll {
  overflow-x: auto;
}

.ref-table {
  border-collapse: collapse;
  width: 100%;
}

.ref-table th,
.ref-table td {
  text-align: left;
  padding: 11px 14px;
  font-size: 13.5px;
  white-space: nowrap;
}

.ref-table thead tr {
  border-bottom: 1.5px solid var(--color-border-soft);
}

.ref-table th {
  color: var(--color-text-muted-2);
  font-weight: 600;
}

.ref-table tbody tr {
  border-bottom: 1px solid var(--color-border-faint);
  cursor: pointer;
}

.ref-table tbody tr:hover {
  background: var(--color-bg);
}

.ref-table tbody tr.is-selected {
  background: var(--color-primary);
  color: white;
  font-weight: 700;
}

.ref-table tbody tr.is-selected td:first-child {
  border-radius: 10px 0 0 10px;
}

.ref-table tbody tr.is-selected td:last-child {
  border-radius: 0 10px 10px 0;
}
</style>
