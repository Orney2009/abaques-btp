<script setup lang="ts">
import { computed, ref } from 'vue'
import type { AbaqueDonnee } from '@/stores/calcul'
import Icon from '@/components/common/Icon.vue'
import { libelleColonne, libelleValeur } from '@/lib/libelles'

const props = defineProps<{ donnees: AbaqueDonnee[] }>()

const recherche = ref('')
// `null` : ordre de référence de l'abaque (`ordre`), qui suit les tables de la norme.
const triColonne = ref<string | null>(null)
const triDescendant = ref(false)

// Pas de schéma connu à l'avance (`valeurs` est une structure libre par
// abaque, DTS section 5.2) : les colonnes sont dérivées des clés présentes.
const colonnes = computed(() => {
  const cles = new Set<string>()
  for (const donnee of props.donnees) {
    Object.keys(donnee.valeurs).forEach((cle) => cles.add(cle))
  }
  return Array.from(cles)
})

function valeurPour(donnee: AbaqueDonnee, colonne: string) {
  return colonne === 'cle' ? donnee.cle : donnee.valeurs[colonne]
}

// `numeric` : « IPE 80 » avant « IPE 600 », qu'une comparaison de chaînes inverserait.
const collation = new Intl.Collator('fr', { numeric: true, sensitivity: 'base' })

function estVide(valeur: unknown) {
  return valeur === undefined || valeur === null || valeur === ''
}

// Une valeur saisie en texte dans l'admin (« 1.25 ») doit se trier comme un nombre : `numeric` du collator
// lirait la partie décimale comme un entier séparé et placerait « 1.5 » avant « 1.25 ».
function enNombre(valeur: unknown) {
  if (typeof valeur === 'number') return valeur
  if (typeof valeur === 'string' && valeur.trim() !== '' && Number.isFinite(Number(valeur))) return Number(valeur)
  return null
}

function comparer(colonne: string, va: unknown, vb: unknown) {
  const na = enNombre(va)
  const nb = enNombre(vb)
  if (na !== null && nb !== null) return na - nb
  return collation.compare(libelleValeur(colonne, va), libelleValeur(colonne, vb))
}

function sansAccents(texte: string) {
  return texte.normalize('NFD').replace(/\p{Diacritic}/gu, '').toLowerCase()
}

const lignes = computed(() => {
  const terme = sansAccents(recherche.value.trim())
  const resultat = props.donnees.filter((donnee) => {
    if (!terme) return true
    // Comme la recherche du catalogue (AB-005) : « resineux » doit trouver le libellé affiché « Résineux ».
    const valeurs = Object.entries(donnee.valeurs).map(([cle, valeur]) => libelleValeur(cle, valeur))
    return sansAccents(`${donnee.cle} ${valeurs.join(' ')}`).includes(terme)
  })

  const colonne = triColonne.value
  if (colonne === null) return [...resultat].sort((a, b) => a.ordre - b.ordre)

  const sens = triDescendant.value ? -1 : 1
  return [...resultat].sort((a, b) => {
    const va = valeurPour(a, colonne)
    const vb = valeurPour(b, colonne)
    // Hors du sens du tri : une cellule vide n'a pas de rang et ne doit pas passer en tête.
    if (estVide(va) || estVide(vb)) return Number(estVide(va)) - Number(estVide(vb))
    // Texte après les nombres, dans les deux sens : un texte libre (« n.c. ») vaut une valeur absente.
    // Comparer un nombre au texte par le collator rendrait aussi l'ordre circulaire dans une colonne
    // mixte (« 1.25 » < « 1.5 » < « 1.10 x » < « 1.25 »).
    const textes = Number(enNombre(va) === null) - Number(enNombre(vb) === null)
    if (textes !== 0) return textes
    return comparer(colonne, va, vb) * sens
  })
})

function sensDuTri(colonne: string) {
  if (triColonne.value !== colonne) return undefined
  return triDescendant.value ? 'descending' : 'ascending'
}

function trierPar(colonne: string) {
  if (triColonne.value !== colonne) {
    triColonne.value = colonne
    triDescendant.value = false
  } else if (!triDescendant.value) {
    triDescendant.value = true
  } else {
    triColonne.value = null
  }
}
</script>

<template>
  <div class="card table-card">
    <div class="table-card__head">
      <span class="table-card__title">Table de référence complète</span>
      <div class="search-bar table-card__search">
        <Icon name="search" :size="16" class="search-bar__icon" />
        <input v-model="recherche" type="search" placeholder="Filtrer…" />
      </div>
    </div>

    <div v-if="lignes.length" class="table-card__scroll">
      <table class="ref-table">
        <thead>
          <tr>
            <th :aria-sort="sensDuTri('cle')">
              <button type="button" class="ref-table__sort" @click="trierPar('cle')">
                Désignation
                <Icon v-if="triColonne === 'cle'" name="chevron-down" :size="12" :class="{ 'is-desc': triDescendant }" />
              </button>
            </th>
            <th v-for="colonne in colonnes" :key="colonne" :aria-sort="sensDuTri(colonne)">
              <button type="button" class="ref-table__sort" @click="trierPar(colonne)">
                {{ libelleColonne(colonne) }}
                <Icon v-if="triColonne === colonne" name="chevron-down" :size="12" :class="{ 'is-desc': triDescendant }" />
              </button>
            </th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="ligne in lignes" :key="ligne.id">
            <td>{{ ligne.cle }}</td>
            <td v-for="colonne in colonnes" :key="colonne">{{ libelleValeur(colonne, ligne.valeurs[colonne]) }}</td>
          </tr>
        </tbody>
      </table>
    </div>
    <p v-else class="skeleton-text">Aucun résultat.</p>
  </div>
</template>

<style scoped>
.table-card {
  padding: 8px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.table-card__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
  padding: 16px 18px 10px;
}

.table-card__title {
  font-family: var(--font-heading);
  font-weight: 700;
  font-size: 15.5px;
}

.table-card__search {
  width: 220px;
  padding: 2px 2px 2px 12px;
}

.table-card__search input {
  padding: 7px 4px;
  font-size: 13.5px;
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

.ref-table__sort {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  background: none;
  border: none;
  padding: 0;
  font: inherit;
  font-weight: 600;
  color: inherit;
  cursor: pointer;
}

.ref-table__sort :deep(.is-desc) {
  transform: rotate(180deg);
}

.ref-table tbody tr {
  border-bottom: 1px solid var(--color-border-faint);
}

.ref-table tbody tr:hover {
  background: var(--color-bg);
}
</style>
