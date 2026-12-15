<script setup lang="ts">
import { RouterLink } from 'vue-router'
import type { Abaque } from '@/stores/catalogue'
import { getCategoryStyle } from '@/lib/categoryStyle'
import Icon from '@/components/common/Icon.vue'

const props = defineProps<{ abaque: Abaque }>()
const style = getCategoryStyle(props.abaque.categorie)

const TYPE_LABELS: Record<Abaque['type_interaction'], string> = {
  interpolation: 'Graphique interactif',
  valeur_derivee: 'Sélection guidée',
  optimiseur: 'Optimiseur',
  consultation: 'Table de référence',
}
</script>

<template>
  <RouterLink :to="{ name: 'abaque-detail', params: { slug: abaque.slug } }" class="abaque-carte">
    <span class="abaque-carte__icon" :style="{ background: style.tileBg }">
      <Icon :name="style.icon" :size="22" :style="{ color: style.iconColor }" :stroke-width="1.8" />
    </span>

    <span class="abaque-carte__body">
      <span class="abaque-carte__nom">{{ abaque.nom }}</span>
      <span class="abaque-carte__meta">
        {{ abaque.categorie_nom }}<template v-if="abaque.reference_normative"> · {{ abaque.reference_normative }}</template>
      </span>
    </span>

    <span
      class="badge abaque-carte__badge"
      :style="{ background: style.badgeBg, color: style.badgeText }"
    >{{ TYPE_LABELS[abaque.type_interaction] }}</span>

    <Icon name="chevron-right" :size="18" class="abaque-carte__chevron" />
  </RouterLink>
</template>

<style scoped>
.abaque-carte {
  display: flex;
  align-items: center;
  gap: 20px;
  background: var(--color-surface);
  border-radius: var(--radius-lg);
  padding: 20px 24px;
  box-shadow: var(--shadow-card-sm);
  color: var(--color-text);
}

.abaque-carte:hover {
  color: var(--color-text);
  box-shadow: var(--shadow-card);
}

.abaque-carte__icon {
  width: 46px;
  height: 46px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.abaque-carte__body {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.abaque-carte__nom {
  font-family: var(--font-heading);
  font-weight: 700;
  font-size: 16.5px;
  color: var(--color-text-strong);
}

.abaque-carte__meta {
  font-size: 13.5px;
  color: var(--color-text-muted);
}

.abaque-carte__badge {
  flex-shrink: 0;
}

.abaque-carte__chevron {
  flex-shrink: 0;
  color: var(--color-text-muted);
}

@media (max-width: 640px) {
  .abaque-carte__badge {
    display: none;
  }
}
</style>
