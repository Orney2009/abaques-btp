<script setup lang="ts">
import { computed, ref } from 'vue'
import type { AbaqueDonnee } from '@/stores/calcul'

const props = defineProps<{ donnees: AbaqueDonnee[] }>()

const recherche = ref('')
const triColonne = ref('cle')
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

const lignes = computed(() => {
  const terme = recherche.value.trim().toLowerCase()
  let resultat = props.donnees.filter((donnee) => {
    if (!terme) return true
    const texte = `${donnee.cle} ${Object.values(donnee.valeurs).join(' ')}`.toLowerCase()
    return texte.includes(terme)
  })

  resultat = [...resultat].sort((a, b) => {
    const va = valeurPour(a, triColonne.value)
    const vb = valeurPour(b, triColonne.value)
    if (va === vb) return 0
    return (va! > vb! ? 1 : -1) * (triDescendant.value ? -1 : 1)
  })

  return resultat
})

function trierPar(colonne: string) {
  if (triColonne.value === colonne) {
    triDescendant.value = !triDescendant.value
  } else {
    triColonne.value = colonne
    triDescendant.value = false
  }
}
</script>

<template>
  <div>
    <input v-model="recherche" type="search" placeholder="Filtrer…" />

    <table v-if="lignes.length">
      <thead>
        <tr>
          <th>
            <button type="button" @click="trierPar('cle')">Clé</button>
          </th>
          <th v-for="colonne in colonnes" :key="colonne">
            <button type="button" @click="trierPar(colonne)">{{ colonne }}</button>
          </th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="ligne in lignes" :key="ligne.id">
          <td>{{ ligne.cle }}</td>
          <td v-for="colonne in colonnes" :key="colonne">{{ ligne.valeurs[colonne] }}</td>
        </tr>
      </tbody>
    </table>
    <p v-else>Aucun résultat.</p>
  </div>
</template>
