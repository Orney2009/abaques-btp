<script setup lang="ts">
import { RouterLink, RouterView, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import Icon from '@/components/common/Icon.vue'

const auth = useAuthStore()
const router = useRouter()

function deconnexion() {
  auth.deconnexion()
  router.push('/')
}
</script>

<template>
  <header class="app-header">
    <div class="container app-header__row">
      <RouterLink to="/" class="app-header__brand">
        <span class="app-header__mark">
          <Icon name="logo" :size="19" color="white" />
        </span>
        <span class="app-header__name">Abaques BTP</span>
      </RouterLink>

      <nav class="app-header__nav">
        <RouterLink to="/abaques" class="app-header__link">Catalogue</RouterLink>
        <RouterLink to="/historique" class="app-header__link">Historique</RouterLink>

        <template v-if="auth.estConnecte">
          <button type="button" class="app-header__avatar" title="Déconnexion" @click="deconnexion">
            <Icon name="user" :size="17" />
          </button>
        </template>
        <template v-else>
          <RouterLink to="/connexion" class="btn btn-primary btn-pill app-header__cta">Connexion</RouterLink>
        </template>
      </nav>
    </div>
  </header>

  <div class="page">
    <RouterView />
  </div>

  <footer class="app-footer">
    <div class="container">Gratuit et communautaire — un projet CivilDev Africa</div>
  </footer>
</template>

<style scoped>
.app-header__row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 22px 48px;
}

@media (max-width: 720px) {
  .app-header__row {
    padding: 18px 20px;
  }
}

@media (max-width: 560px) {
  .app-header__row {
    flex-wrap: wrap;
    justify-content: center;
    row-gap: 12px;
  }

  .app-header__nav {
    gap: 16px;
    font-size: 13.5px;
  }
}

.app-header__brand {
  display: flex;
  align-items: center;
  gap: 10px;
  color: var(--color-text-strong);
}

.app-header__brand:hover {
  color: var(--color-text-strong);
}

.app-header__mark {
  width: 34px;
  height: 34px;
  border-radius: 9px;
  background: var(--color-primary);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.app-header__name {
  font-family: var(--font-heading);
  font-weight: 800;
  font-size: 19px;
  white-space: nowrap;
}

.app-header__nav {
  display: flex;
  align-items: center;
  gap: 28px;
  font-size: 14.5px;
  font-weight: 500;
}

.app-header__link {
  color: var(--color-text);
}

.app-header__link.router-link-active {
  color: var(--color-primary);
  font-weight: 700;
}

.app-header__cta {
  padding: 10px 20px;
  font-size: 14px;
}

.app-header__avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: var(--color-primary-soft);
  color: var(--color-primary-soft-text);
  border: none;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
}

.app-header__avatar:hover {
  filter: brightness(0.95);
}

.app-footer {
  padding: 20px 0 28px;
  font-size: 13px;
  color: var(--color-text-faint);
}
</style>
