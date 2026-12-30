<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import { useCatalogueStore } from '@/stores/catalogue'
import { getCategoryStyle } from '@/lib/categoryStyle'
import Icon from '@/components/common/Icon.vue'

const catalogue = useCatalogueStore()
const router = useRouter()
const recherche = ref('')

onMounted(() => {
  catalogue.chargerCategories()
})

function lancerRecherche() {
  router.push({ name: 'abaques', query: recherche.value ? { q: recherche.value } : {} })
}
</script>

<template>
  <main class="accueil">
    <section class="hero container">
      <div class="hero__kicker">Fait pour les étudiants en génie civil d'Afrique de l'Ouest</div>
      <h1 class="hero__title">Tes abaques, enfin faciles à lire.</h1>
      <p class="hero__subtitle">
        Plus besoin de zoomer sur un PDF flou et d'interpoler à l'œil. Cherche ton abaque, entre ta valeur, obtiens
        ton résultat direct.
      </p>

      <form class="search-bar hero__search" @submit.prevent="lancerRecherche">
        <Icon name="search" :size="18" class="search-bar__icon" />
        <input v-model="recherche" type="search" placeholder="ex : classe de béton, flambement, profilé IPE…" />
        <button type="submit" class="btn btn-primary">Chercher</button>
      </form>
    </section>

    <section class="container categories">
      <h2 class="categories__title">Choisis ta catégorie</h2>

      <p v-if="catalogue.chargementCategories" class="skeleton-text">Chargement…</p>
      <p v-else-if="catalogue.erreurCategories" role="alert" class="alert">{{ catalogue.erreurCategories }}</p>
      <div v-else class="categories__grid">
        <RouterLink
          v-for="categorie in catalogue.categories"
          :key="categorie.id"
          :to="{ name: 'abaques', query: { categorie: categorie.slug } }"
          class="category-card"
          :style="{ background: getCategoryStyle(categorie.slug).tileBg }"
        >
          <span class="category-card__icon">
            <Icon
              :name="getCategoryStyle(categorie.slug).icon"
              :size="22"
              :style="{ color: getCategoryStyle(categorie.slug).iconColor }"
              :stroke-width="1.8"
            />
          </span>
          <span class="category-card__name">{{ categorie.nom }}</span>
        </RouterLink>
      </div>
    </section>
  </main>
</template>

<style scoped>
.accueil {
  display: flex;
  flex-direction: column;
}

.hero {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  gap: 18px;
  padding-top: 64px;
  padding-bottom: 52px;
}

.hero__kicker {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 6px 14px;
  background: var(--color-primary-tint);
  border-radius: var(--radius-pill);
  font-size: 13px;
  font-weight: 600;
  color: var(--color-primary-soft-text);
}

.hero__title {
  font-size: 42px;
  max-width: 680px;
}

.hero__subtitle {
  font-size: 16.5px;
  color: var(--color-text-muted-2);
  max-width: 540px;
  line-height: 1.65;
}

.hero__search {
  margin-top: 14px;
  width: 100%;
  max-width: 600px;
  box-shadow: var(--shadow-hero-input);
}

.categories {
  display: flex;
  flex-direction: column;
  gap: 18px;
  padding-bottom: 60px;
}

.categories__title {
  font-size: 16px;
}

.categories__grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 18px;
}

@media (max-width: 900px) {
  .categories__grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 560px) {
  .hero {
    padding-top: 40px;
  }

  .hero__title {
    font-size: 30px;
  }

  .hero__subtitle {
    font-size: 15px;
  }

  .hero__search {
    flex-wrap: wrap;
    border-radius: var(--radius-lg);
  }

  .hero__search .btn {
    width: 100%;
  }
}

.category-card {
  border-radius: var(--radius-lg);
  padding: 26px 22px;
  display: flex;
  flex-direction: column;
  gap: 14px;
  color: var(--color-text-strong);
}

.category-card:hover {
  color: var(--color-text-strong);
  filter: brightness(0.97);
}

.category-card__icon {
  width: 44px;
  height: 44px;
  border-radius: 12px;
  background: white;
  display: flex;
  align-items: center;
  justify-content: center;
}

.category-card__name {
  font-family: var(--font-heading);
  font-weight: 700;
  font-size: 16px;
}
</style>
