<script setup lang="ts">
import { onMounted } from 'vue'
import { RouterLink } from 'vue-router'
import { useHistoriqueStore } from '@/stores/historique'
import { getCategoryStyle } from '@/lib/categoryStyle'
import Icon from '@/components/common/Icon.vue'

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

function formaterDate(iso: string) {
  const date = new Date(iso)
  const aujourdhui = new Date()
  const hier = new Date(aujourdhui)
  hier.setDate(hier.getDate() - 1)
  const heure = date.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' })

  if (date.toDateString() === aujourdhui.toDateString()) return `Aujourd'hui, ${heure}`
  if (date.toDateString() === hier.toDateString()) return `Hier, ${heure}`
  return `${date.toLocaleDateString('fr-FR', { weekday: 'long' })}, ${heure}`
}
</script>

<template>
  <main class="historique container">
    <div class="historique__head">
      <h1 class="historique__title">Historique</h1>
      <p class="muted">Tes abaques récemment consultés</p>
    </div>

    <p v-if="historique.chargement && historique.entrees.length === 0" class="skeleton-text">Chargement…</p>
    <p v-else-if="historique.erreur" role="alert" class="alert">{{ historique.erreur }}</p>
    <p v-else-if="historique.entrees.length === 0" class="skeleton-text">Aucun abaque consulté récemment.</p>

    <template v-else>
      <ul class="historique__list" :aria-busy="historique.chargement">
        <li v-for="entree in historique.entrees" :key="entree.id" class="historique__item">
          <span class="historique__icon" :style="{ background: getCategoryStyle().tileBg }">
            <Icon :name="getCategoryStyle().icon" :size="20" :style="{ color: getCategoryStyle().iconColor }" :stroke-width="1.8" />
          </span>

          <RouterLink :to="{ name: 'abaque-detail', params: { slug: entree.abaque.slug } }" class="historique__body">
            <span class="historique__nom">{{ entree.abaque.nom }}</span>
          </RouterLink>

          <span class="historique__date">{{ formaterDate(entree.consulte_le) }}</span>

          <button
            type="button"
            class="btn-icon historique__remove"
            title="Retirer de l'historique"
            @click="historique.supprimer(entree.id)"
          >
            <Icon name="close" :size="18" />
          </button>
        </li>
      </ul>

      <nav class="historique__pagination" aria-label="Pagination de l'historique">
        <button
          type="button"
          class="btn-icon"
          aria-label="Page précédente"
          :disabled="!historique.aUnePagePrecedente"
          @click="pagePrecedente"
        >
          <Icon name="chevron-left" :size="15" />
        </button>
        <span class="historique__page-current" aria-current="page"><span class="sr-only">Page </span>{{ historique.page }}</span>
        <button
          type="button"
          class="btn-icon"
          aria-label="Page suivante"
          :disabled="!historique.aUnePageSuivante"
          @click="pageSuivante"
        >
          <Icon name="chevron-right" :size="15" />
        </button>
      </nav>
    </template>
  </main>
</template>

<style scoped>
.historique {
  display: flex;
  flex-direction: column;
  gap: 22px;
  padding-top: 8px;
  padding-bottom: 60px;
}

.historique__head {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.historique__title {
  font-size: 28px;
}

.historique__list {
  list-style: none;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.historique__item {
  display: flex;
  align-items: center;
  gap: 20px;
  background: var(--color-surface);
  border-radius: var(--radius-lg);
  padding: 18px 22px;
  box-shadow: var(--shadow-card-sm);
}

.historique__icon {
  width: 42px;
  height: 42px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.historique__body {
  flex: 1;
  min-width: 0;
  color: var(--color-text-strong);
}

.historique__nom {
  font-family: var(--font-heading);
  font-weight: 700;
  font-size: 15.5px;
}

.historique__date {
  font-size: 13px;
  color: var(--color-text-muted);
  white-space: nowrap;
}

.historique__remove {
  flex-shrink: 0;
}

.historique__pagination {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  margin-top: 14px;
}

.historique__page-current {
  min-width: 34px;
  height: 34px;
  border-radius: 10px;
  background: var(--color-primary);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: 13.5px;
}
</style>
