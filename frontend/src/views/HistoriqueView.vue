<script setup lang="ts">
import { onMounted } from 'vue'
import { RouterLink } from 'vue-router'
import { useHistoriqueStore } from '@/stores/historique'

const historique = useHistoriqueStore()

onMounted(() => {
  historique.charger()
})

function pagePrecedente() {
  historique.charger(historique.page - 1)
}

function pageSuivante() {
  historique.charger(historique.page + 1)
}
</script>

<template>
  <main>
    <h1>Historique</h1>

    <p v-if="historique.chargement">Chargement…</p>
    <p v-else-if="historique.erreur" role="alert">{{ historique.erreur }}</p>
    <p v-else-if="historique.entrees.length === 0">Aucun abaque consulté récemment.</p>

    <template v-else>
      <ul>
        <li v-for="entree in historique.entrees" :key="entree.id">
          <RouterLink :to="{ name: 'abaque-detail', params: { slug: entree.abaque.slug } }">
            {{ entree.abaque.nom }}
          </RouterLink>
          <span>{{ new Date(entree.consulte_le).toLocaleString('fr-FR') }}</span>
          <button type="button" @click="historique.supprimer(entree.id)">Retirer</button>
        </li>
      </ul>

      <p>
        <button type="button" :disabled="!historique.aUnePagePrecedente" @click="pagePrecedente">Précédent</button>
        <button type="button" :disabled="!historique.aUnePageSuivante" @click="pageSuivante">Suivant</button>
      </p>
    </template>
  </main>
</template>
